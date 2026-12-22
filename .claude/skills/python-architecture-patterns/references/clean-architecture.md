# Clean and Hexagonal: one worked slice

One feature from entity to wiring, for a package named `shop`. The rules are in `SKILL.md`; this file shows the
shapes. Each `# ---` comment names the module the code below it belongs in.

## Domain: entity, error, port

```python
# --- shop/domain/user.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    id: str
    email: str
    name: str
    created_at: datetime
    is_active: bool = True

    def deactivate(self) -> None:
        self.is_active = False


# --- shop/domain/errors.py
class EmailAlreadyExistsError(Exception): ...


# --- shop/domain/ports.py
from typing import Protocol

from shop.domain.user import User


class UserRepository(Protocol):
    async def find_by_id(self, user_id: str) -> User | None: ...
    async def find_by_email(self, email: str) -> User | None: ...
    async def save(self, user: User) -> None: ...
```

- Behavior that needs only the entity's own state (`deactivate`) belongs on the entity.
- A port lists what the use cases call, not everything the storage can do.

## Use case

```python
# --- shop/use_cases/create_user.py
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from shop.domain.errors import EmailAlreadyExistsError
from shop.domain.ports import UserRepository
from shop.domain.user import User


@dataclass(frozen=True)
class CreateUserRequest:
    email: str
    name: str


class CreateUser:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    async def execute(self, request: CreateUserRequest) -> User:
        if await self._users.find_by_email(request.email) is not None:
            raise EmailAlreadyExistsError(request.email)
        user = User(id=str(uuid.uuid4()), email=request.email, name=request.name, created_at=datetime.now(UTC))
        await self._users.save(user)
        return user
```

- The request is a plain dataclass owned by the use case, not the controller's input model. A controller builds
  it, so HTTP, CLI, and MCP callers share one use case.
- A use case with several driven ports (repository, payment gateway, notifier) has the same shape: call the
  domain to decide, call the ports to act, and stop at the first failure. This is the Hexagonal "application
  service"; controllers are its driving adapters and the ports it calls are driven ports.

## Storage adapter

The project has not chosen a database or driver. `Database` below stands for whichever one is adopted; write the
adapter against the real driver's documented API and keep the shape.

```python
# --- shop/adapters/sql_user_repository.py
from collections.abc import Mapping
from typing import Any, Protocol

from shop.domain.user import User


class Database(Protocol):
    async def fetch_one(self, sql: str, *params: object) -> Mapping[str, Any] | None: ...
    async def execute(self, sql: str, *params: object) -> None: ...


class SqlUserRepository:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def find_by_email(self, email: str) -> User | None:
        row = await self._db.fetch_one("SELECT * FROM users WHERE email = ?", email)
        return self._to_entity(row) if row else None

    async def save(self, user: User) -> None:
        await self._db.execute(
            "INSERT INTO users (id, email, name, created_at, is_active) VALUES (?, ?, ?, ?, ?)",
            user.id, user.email, user.name, user.created_at, user.is_active,
        )

    @staticmethod
    def _to_entity(row: Mapping[str, Any]) -> User:
        return User(
            id=row["id"], email=row["email"], name=row["name"],
            created_at=row["created_at"], is_active=row["is_active"],
        )
```

- `find_by_id` is omitted here; it has the same shape as `find_by_email`.
- Always pass values as parameters. Never format them into the SQL string.
- All row-to-entity mapping goes through `_to_entity`. Rows and ORM models never leave the adapter.
- A unique constraint is the real guard against duplicates. Catch the driver's integrity error in `save` and raise
  the domain error, because the check in the use case can race.

## Vendor adapter

An adapter for an external service (payments, email, another API) follows the same contract.

- The port is named for what the domain needs (`PaymentGateway.charge(amount, customer_id)`), not for the vendor.
- The adapter holds the vendor client, passed in by the composition root. It does not read settings or set
  module-level state such as a global API key.
- Catch the vendor's exceptions in the adapter and return a domain result or raise a domain error. No vendor
  exception type appears in a use case.
- Use the vendor's async client from an `async def` method. Where only a blocking client exists, see
  `python-async` for moving the call off the event loop.
- The test double is a small class with fixed answers (`FakePaymentGateway`), not a mocking library.

## Composition root

```python
# --- shop/infrastructure/container.py
from dataclasses import dataclass

from shop.adapters.sql_user_repository import Database, SqlUserRepository
from shop.use_cases.create_user import CreateUser


@dataclass(frozen=True)
class Container:
    create_user: CreateUser


def build_container(db: Database) -> Container:
    return Container(create_user=CreateUser(SqlUserRepository(db)))
```

- Build the container once at startup, after opening the connection or pool, and close the pool at shutdown.
  Never create a pool inside a per-request provider function: that opens a new pool on every call.
- Controllers receive use cases from the container. With a web framework, expose each as a dependency provider
  that returns the already-built object (`python-fastapi`).
- Tests build their own container, or construct the use case directly, with in-memory adapters. No patching.

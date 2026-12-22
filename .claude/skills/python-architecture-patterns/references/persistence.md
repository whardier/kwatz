# Persistence: models, repositories, and the unit of work

No store is chosen. These shapes hold whatever it turns out to be. `driver` stands for the adopted library, and
`adapters/persistence/` is a placeholder name. The SQLAlchemy form of the unit of work is in `python-fastapi`.

## Three models, never one

| Model | Lives in | Knows about |
| --- | --- | --- |
| Domain object (entity, aggregate, value object) | `domain/` | nothing outside the domain |
| Storage model (table, document, row) | the persistence adapter | the driver or ORM |
| API schema (request, response) | the HTTP adapter | Pydantic |

A domain object is never also a table or a response model. Mapper functions in the persistence adapter are the
only bridge, three for each aggregate:

```python
# --- shop/adapters/persistence/mappers.py
def user_from_row(row: UserRow) -> User:
    return User(
        id=UUID(row.id),
        email=EmailAddress(row.email),  # stored data was validated on the way in: the plain constructor
        name=row.name,
        created_at=ZonedDateTime.parse_iso(row.created_at),
        is_active=row.is_active,
    )


def user_to_new_row(user: User) -> UserRow:
    return UserRow(
        id=str(user.id),
        email=user.email.value,
        name=user.name,
        created_at=user.created_at.format_iso(),
        is_active=user.is_active,
    )


def apply_user_changes(user: User, row: UserRow) -> None:
    row.email = user.email.value
    row.name = user.name
    row.is_active = user.is_active
```

The identifier comes from the domain; the store does not assign one. `apply_user_changes` leaves out what never
changes (`id`, `created_at`).

## The ports

One repository port per aggregate root (`UserRepository`, in `clean-architecture.md`), speaking domain types only,
and one unit of work that exposes them.

```python
# --- shop/domain/ports.py
class UnitOfWork(Protocol):
    @property
    def users(self) -> UserRepository: ...

    async def commit(self) -> None:
        """Make every write since entry permanent.

        Raises:
            EmailAlreadyExistsError: A constraint the store checks only at commit failed.
        """
        ...

    async def rollback(self) -> None: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None: ...
```

- The unit of work is the transaction boundary. It owns `commit` and `rollback` and rolls back when the block
  raises. Nothing is committed implicitly: the use case calls `commit()`, and leaving without it discards the
  writes.
- Use cases reach repositories only as `uow.users`. No repository is injected on its own.
- It is a Protocol, so each implementation writes its own `__aexit__`. An abstract base class that supplies the
  rollback on exit is the alternative. Which one wins is not decided.

## The adapter

```python
# --- shop/adapters/persistence/unit_of_work.py
@contextmanager
def domain_errors() -> Generator[None]:
    try:
        yield
    except driver.IntegrityError as exc:
        if exc.constraint == "users_email_key":
            raise EmailAlreadyExistsError(exc.value) from exc
        raise


class SqlUserRepository:
    def __init__(self, session: driver.Session) -> None:
        self._session = session

    async def save(self, user: User) -> None:
        row = await self._session.get(str(user.id))
        with domain_errors():
            if row is None:
                self._session.add(user_to_new_row(user))
            else:
                apply_user_changes(user, row)
            await self._session.flush()


class SqlUnitOfWork:
    def __init__(self, session: driver.Session) -> None:
        self._session = session  # opened for the request, and closed, by the composition root
        self._users = SqlUserRepository(session)

    @property
    def users(self) -> SqlUserRepository:
        return self._users

    async def commit(self) -> None:
        with domain_errors():
            await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.rollback()  # after a commit there is nothing left to undo
```

- **Driver errors do not cross the boundary.** Translate a constraint violation the adapter recognizes into its
  domain error at every write boundary: adding, flushing, and committing. A store may check a constraint only at
  commit, so wrapping `save` alone misses it. What the adapter does not recognize propagates unchanged.
- The unique constraint is the real guard against duplicates. The check in the use case can race.
- The unit of work does not own the session. It is given one opened for the request.
- Pass values as query parameters. Never format them into a query string.
- To have the type checker compare an adapter with its port before it is wired, declare it beside the class.
  Whether the project does this is not decided:

  ```python
  if TYPE_CHECKING:
      from shop.domain.ports import UnitOfWork

      _conforms: type[UnitOfWork] = SqlUnitOfWork
  ```

## In memory

Every repository and unit of work has an in-memory implementation that passes the same tests as the real one. It
lives with the tests, in `tests/support/`; whether it ships in the package instead is not decided.

```python
# --- tests/support/in_memory.py
class InMemoryUserRepository:
    def __init__(self, rows: dict[UUID, User]) -> None:
        self.rows = rows

    async def find_by_id(self, user_id: UUID) -> User | None:
        return copy.deepcopy(self.rows.get(user_id))

    async def find_by_email(self, email: EmailAddress) -> User | None:
        return copy.deepcopy(next((u for u in self.rows.values() if u.email == email), None))

    async def save(self, user: User) -> None:
        if any(u.email == user.email and u.id != user.id for u in self.rows.values()):
            raise EmailAlreadyExistsError(str(user.email))
        self.rows[user.id] = copy.deepcopy(user)


class InMemoryUnitOfWork:
    def __init__(self) -> None:
        self._committed: dict[UUID, User] = {}
        self._users = InMemoryUserRepository({})

    @property
    def users(self) -> InMemoryUserRepository:
        return self._users

    async def commit(self) -> None:
        self._committed = copy.deepcopy(self._users.rows)

    async def rollback(self) -> None:
        self._users = InMemoryUserRepository(copy.deepcopy(self._committed))

    async def __aenter__(self) -> Self:
        await self.rollback()
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.rollback()
```

- It copies on the way in and on the way out. Without the copies, changing an entity after `save` would change
  the "stored" one, and a test would pass that fails against a real store.
- It enforces what the store's constraints enforce, with the same domain error.
- Write each assertion once, as a function that takes a `UnitOfWork`, in `tests/support/`. The unit test calls it
  with the in-memory one and the integration test with the real one: a commit is kept, an exit without a commit
  and an exit on an exception are discarded, a duplicate raises the domain error, and a fetched entity is a copy.

## Stores without transactions

An object store or a directory of files cannot commit several writes at once. The same shape applies as staged
writes. The port is `stage(name: PurePosixPath, body: bytes)`, `commit()`, and the async context manager methods.

```python
# --- shop/adapters/persistence/staged_outputs.py
class StagedOutputStore:
    """Publishes on commit. A failed commit deletes what it wrote; a delete that also fails is reported."""

    def __init__(self, client: driver.ObjectClient, run_id: UUID) -> None:
        self._client = client
        self._prefix = PurePosixPath("runs") / str(run_id)
        self._staged: dict[PurePosixPath, bytes] = {}

    def stage(self, name: PurePosixPath, body: bytes) -> None:
        self._staged[self._prefix / name] = body

    async def commit(self) -> None:
        staged, self._staged = self._staged, {}
        written: list[PurePosixPath] = []
        for key, body in staged.items():
            try:
                await self._client.put(str(key), body)
            except driver.ClientError as exc:
                raise PublishFailedError(key, await self._remove(written)) from exc
            written.append(key)

    async def _remove(self, keys: list[PurePosixPath]) -> tuple[PurePosixPath, ...]:
        left: list[PurePosixPath] = []
        for key in reversed(keys):
            try:
                await self._client.delete(str(key))
            except driver.ClientError:
                left.append(key)
        return tuple(left)

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self._staged = {}
```

- Staging touches nothing outside the adapter. `commit()` is the one call that publishes, in staging order.
  Leaving without committing discards what was staged.
- A commit that fails part-way cleans up what it created and raises an error that lists what it left in place.
  That narrows the gap and does not close it: the class docstring says what a failed commit can leave behind.
- Outputs are written under the run's identifier, so a run never overwrites an earlier one. Nothing removes old
  runs: no retention rule is decided.
- Keys are `PurePosixPath` values until the client call, where they become strings.

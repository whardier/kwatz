# Ports and adapters: one worked slice

One feature from entity to wiring, for a package named `shop`. The rules are in `SKILL.md`; this file shows the
shapes. Each `# ---` comment names the module the code below it belongs in. The subpackage names under `adapters/`
are placeholders: how it divides is not decided.

## Domain: entity and ports

```python
# --- shop/domain/user.py
@dataclass
class User:
    id: UUID
    email: EmailAddress
    name: str
    created_at: ZonedDateTime
    is_active: bool = True

    @classmethod
    def register(cls, email: EmailAddress, name: str, now: ZonedDateTime) -> User:
        return cls(id=uuid.uuid7(), email=email, name=name, created_at=now)

    def deactivate(self) -> None:
        self.is_active = False


# --- shop/domain/ports.py
type Clock = Callable[[], ZonedDateTime]


class UserRepository(Protocol):
    async def find_by_id(self, user_id: UUID) -> User | None: ...

    async def find_by_email(self, email: EmailAddress) -> User | None: ...

    async def save(self, user: User) -> None:
        """Add the user, or store its changes.

        Raises:
            EmailAlreadyExistsError: Another user holds this email.
        """
        ...
```

- An entity has an identity and changes over time, so it is a plain dataclass. The frozen, slotted form is for
  values, events, and requests.
- Behavior that needs only the entity's own state (`deactivate`) belongs on the entity. The identifier is made in
  the domain, and the time is handed in.
- A port lists what the use cases call, not everything the storage can do. `UnitOfWork`, the port that exposes
  `users`, is in `persistence.md`.

## Use case

```python
# --- shop/use_cases/create_user.py
@dataclass(frozen=True, slots=True)
class CreateUserRequest:
    email: EmailAddress
    name: str

    @classmethod
    def from_raw(cls, *, email: str, name: str) -> Self:
        name = name.strip()
        if not name:
            raise InvalidInputError("name", "must not be empty")
        return cls(email=EmailAddress.from_raw(email), name=name)


class CreateUser:
    def __init__(self, uow: UnitOfWork, clock: Clock) -> None:
        self._uow = uow
        self._clock = clock

    async def execute(self, request: CreateUserRequest) -> User:
        async with self._uow:
            if await self._uow.users.find_by_email(request.email) is not None:
                raise EmailAlreadyExistsError(str(request.email))
            user = User.register(request.email, request.name, self._clock())
            await self._uow.users.save(user)
            await self._uow.commit()
        return user
```

- The request is owned by the use case, not by a controller. HTTP, command-line, and MCP controllers each build it
  with `from_raw`, so they share one use case and one set of validation rules.
- The use case commits. Leaving the block without `commit()` discards the writes.
- A use case with several driven ports (unit of work, payment gateway, notifier) has the same shape: call the
  domain to decide, call the ports to act, and stop at the first failure.

## Controller

```python
# --- shop/adapters/cli/commands.py
async def create_user_command(use_case: CreateUser, email: str, name: str) -> tuple[int, str]:
    try:
        user = await use_case.execute(CreateUserRequest.from_raw(email=email, name=name))
    except Exception as exc:
        return to_response(exc)  # this adapter's one error table; see python-error-handling
    return 0, str(user.id)
```

A controller is given its use case. It never imports the composition root, another driving adapter, or a driven
adapter. An HTTP controller describes its body with a Pydantic model and passes the fields to `from_raw`.

## Vendor adapter

An adapter for an external service (payments, email, another API) follows the same contract.

- The port is named for what the domain needs (`PaymentGateway.charge(amount, customer_id)`), not for the vendor.
- The adapter is handed the vendor client its connector factory opened. It does not read settings or set
  module-level state such as a global API key.
- Catch the vendor's exceptions in the adapter and raise a domain error, chained with `from exc`. No vendor
  exception type appears in a use case.
- Use the vendor's async client. Where only a blocking client exists, wrap the call inside the adapter
  (`asyncio.to_thread`, see `python-async`), so the blocking call never shows in the port.
- The test double is a small class with fixed answers (`FakePaymentGateway`), not a mocking library.

## Connector factories

A connector is anything with a connection or a pool: a database engine, an HTTP client, a model client, a queue.
Each has one factory in `infrastructure/connectors.py`. `driver` stands for whichever library is adopted.

```python
# --- shop/infrastructure/connectors.py
# Local store: a connect that takes longer than this means the store is down, not slow.
DATABASE_CONNECT_TIMEOUT_SECONDS = 5.0


@asynccontextmanager
async def open_database(settings: Settings) -> AsyncGenerator[driver.Database]:
    database = await driver.connect(settings.database_url, timeout=DATABASE_CONNECT_TIMEOUT_SECONDS)
    try:
        yield database
    finally:
        await database.close()


@asynccontextmanager
async def open_object_client(settings: Settings) -> AsyncGenerator[driver.ObjectClient]:
    yield driver.ObjectClient()  # nothing to close; the same shape, so every factory composes the same way
```

- Build from settings, yield, close in `finally`. Annotate the return as `AsyncGenerator[T]`: ty reports
  `AsyncIterator[T]` under `@asynccontextmanager` as deprecated.
- Timeouts and retries for a connector are set once, here, as named constants with the reasoning beside them. A
  call is retried at one layer only. `python-resilience` has the policy.
- Every entry point opens connectors through these factories. None has its own way to build one.

## Composition root

```python
# --- shop/infrastructure/container.py
@dataclass(frozen=True, slots=True)
class Container:
    """Process scope: built once, after every connector is open."""

    database: driver.Database
    objects: driver.ObjectClient
    clock: Clock

    @asynccontextmanager
    async def create_user(self) -> AsyncGenerator[CreateUser]:
        """Request scope: one session, one unit of work, one use case."""
        async with self.database.session() as session:
            yield CreateUser(SqlUnitOfWork(session), self.clock)


@asynccontextmanager
async def open_container(settings: Settings) -> AsyncGenerator[Container]:
    async with AsyncExitStack() as stack:
        database = await stack.enter_async_context(open_database(settings))
        objects = await stack.enter_async_context(open_object_client(settings))
        yield Container(database=database, objects=objects, clock=utc_now)
```

- Enter every factory on one `AsyncExitStack`, or one `async with (...)`. Teardown then runs in reverse order, and
  a startup that fails part-way closes what was already open.
- Two scopes. Settings, connectors, and stateless adapters live for the process. A session, a unit of work, and
  the use case built on them live for one request or one command, opened with `async with`. Request state never
  lives in a process-scoped object.
- The command line and the MCP server call `open_container` for the length of one command or one server run:
  `async with open_container(get_settings()) as container, container.create_user() as use_case:`.
- The HTTP entry point's composition root is its lifespan, which enters the same factories and keeps the result on
  typed state; request-scoped objects come from `Depends` providers. `python-fastapi` owns both.
- The function an entry point starts from opens the composition root, so it cannot live under `adapters/`: the
  layers contract stops an adapter importing `infrastructure`.
- Tests construct the use case directly on in-memory implementations. No patching.

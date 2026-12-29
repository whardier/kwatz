# Ports and adapters: one worked slice

One feature from entity to wiring. The rules are in `SKILL.md`; this file shows the shapes. Each `# ---` comment
names the module the code below it belongs in. Module names outside `shop_core` are placeholders.

## Domain: entity and ports

```python
# --- shop_core/domain/user.py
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


# --- shop_core/domain/ports.py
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
- Behavior that needs only the entity's own state (`deactivate`) belongs on the entity.
- A port lists what the use cases call. `UnitOfWork`, which exposes `users`, is in `persistence.md`.

## Use case

```python
# --- shop_core/use_cases/create_user.py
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

- The use case owns its request. Every driving adapter in the server builds it with `from_raw`, so they share one
  use case and one set of validation rules.
- A use case with several driven ports (unit of work, payment gateway, notifier) has the same shape: call the
  domain to decide, call the ports to act, and stop at the first failure.

## Controller

```python
# --- shop_server/users.py
async def create_user_controller(use_case: CreateUser, email: str, name: str) -> tuple[int, dict[str, str]]:
    try:
        user = await use_case.execute(CreateUserRequest.from_raw(email=email, name=name))
    except Exception as exc:
        return to_response(exc)  # this adapter's one error table; see python-error-handling
    return 201, {"id": str(user.id)}
```

A controller is given its use case. It never opens the composition root or names a capability package. An HTTP
controller describes its body with a Pydantic model and passes the fields to `from_raw`. The command line does not
call use cases: `shop-cli` sends the request to the server.

## Vendor adapter

An adapter for an external service (payments, email, another API) is a capability package with the same contract.
`domain-driven-design.md` shows an aiohttp one.

- The port is named for what the domain needs (`PaymentGateway.charge(amount, customer_id)`), not for the vendor.
- The adapter is handed the vendor client its connector factory opened. It does not read settings or set
  module-level state such as a global API key.
- Catch the vendor's exceptions in the adapter and raise a domain error, chained with `from exc`. No vendor
  exception type appears in a use case.
- Call an HTTP API through a thin aiohttp client of the project's own. Weigh a vendor SDK that brings in httpx
  before adopting it.
- Use the vendor's async client. Where only a blocking client exists, wrap the call inside the adapter
  (`asyncio.to_thread`, see `python-async`), so the blocking call never shows in the port.
- The test double is a small class with fixed answers (`FakePaymentGateway`), not a mocking library.

## Connector factories

A connector is anything with a connection or a pool: a database engine, an HTTP client, a model client, a queue.
Each has one factory in `shop-server`. `driver` stands for whichever library is adopted.

```python
# --- shop_server/connectors.py
# Local store: a connect that takes longer than this means the store is down, not slow.
DATABASE_CONNECT_TIMEOUT_SECONDS = 5.0


@asynccontextmanager
async def open_database(settings: Settings) -> AsyncGenerator[driver.Database]:
    database = await driver.connect(settings.database_url, timeout=DATABASE_CONNECT_TIMEOUT_SECONDS)
    try:
        yield database
    finally:
        await database.close()


CATALOG_TIMEOUT = aiohttp.ClientTimeout(total=10, sock_connect=5)  # aiohttp's default total is 300 s


@asynccontextmanager
async def open_catalog_session(settings: Settings) -> AsyncGenerator[aiohttp.ClientSession]:
    # A base_url with a path must end in "/", and request paths must not start with one.
    async with aiohttp.ClientSession(base_url=settings.catalog_url, timeout=CATALOG_TIMEOUT) as session:
        yield session
```

- Build from settings, yield, close in `finally`. Annotate the return as `AsyncGenerator[T]`: ty reports
  `AsyncIterator[T]` under `@asynccontextmanager` as deprecated.
- Timeouts and retries for a connector are set once, here, as named constants with the reasoning beside them. A
  call is retried at one layer only. `python-resilience` has the policy.
- A factory with nothing to close has the same shape. Every entry point in the server opens connectors through
  these factories.

## Composition root

```python
# --- shop_server/container.py
@dataclass(frozen=True, slots=True)
class Container:
    """Process scope: built once, after every connector is open."""

    database: driver.Database
    catalog: CatalogClient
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
        session = await stack.enter_async_context(open_catalog_session(settings))
        yield Container(database=database, catalog=CatalogHttpClient(session), clock=utc_now)
```

- Enter every factory on one `AsyncExitStack`, so teardown runs in reverse and a failed startup closes what opened.
- Two scopes. Settings, connectors, and stateless adapters live for the process. A session, a unit of work, and
  the use case built on them live for one request or one command, opened with `async with`. Request state never
  lives in a process-scoped object.
- An MCP server calls `open_container` for the length of one server run, and a one-off server command for the
  length of the command: `async with open_container(get_settings()) as container, container.create_user() as use_case:`.
- The HTTP entry point's composition root is its lifespan, which enters the same factories and keeps the result on
  typed state; request-scoped objects come from `Depends` providers. `python-fastapi` owns both.
- Tests construct the use case directly on in-memory implementations. No patching.

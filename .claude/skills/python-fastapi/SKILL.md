---
name: python-fastapi
description: >
  Load when building or changing a FastAPI application: the app factory, lifespan, typed state, routers, Annotated
  providers, the error handler, the SQLAlchemy unit of work, CORS, JWT and password auth, or tests through the HTTP
  client. Not for connector factories (python-architecture-patterns) or settings classes (python-configuration).
sources:
  - path: .reference/skills.sh/.agents/skills/fastapi-templates
    date: 2026-12-22
    hash: ff45d61c054d67cf62da1b1ce0107ac8185cf5061e80bbf38ac6156f4a5d0542
  - path: .reference/skills.sh/.agents/skills/fastapi-templates
    date: 2026-12-29
    hash: ff45d61c054d67cf62da1b1ce0107ac8185cf5061e80bbf38ac6156f4a5d0542
---

# FastAPI application wiring

Targets Python 3.14. No version is set for FastAPI, Starlette, uvicorn, or httpx: the code below was run on their
current releases on 2026-12-22, so check the documentation for the installed version before relying on a detail.

- `references/sqlalchemy.md`: read when writing a SQLAlchemy adapter: storage models, mappers, the unit of work, or
  the translation of an integrity error.
- `references/auth.md`: read when adding login, password hashing, JWT issuing or checking, or a current-user
  provider.

## Where each piece goes

- **`create_app()` and its lifespan are wiring, so they live in `infrastructure/`** (`shop/infrastructure/api.py`
  here). The lifespan is the HTTP entry point's composition root: the only HTTP code that names a concrete adapter
  or reads `Settings`. Run it with `uvicorn --factory shop.infrastructure.api:create_app`.
- **The state class, providers, routers, schemas, and error handler are the HTTP adapter,** under `adapters/`
  (`shop/adapters/http/` here; the name is a placeholder). It imports `use_cases` and `domain`, never
  `infrastructure` or another adapter. So the state holds ports, port factories, and plain values, not `Settings`
  and not a client library's type. `Depends` appears nowhere else.
- Whether the API is one application or several mounted ones is not decided. Write one, and ask before mounting.

## Typed state and providers

```python
# --- shop/adapters/http/state.py
type UnitOfWorkFactory = Callable[[], AbstractAsyncContextManager[UnitOfWork]]


class ApiState(State):  # starlette.datastructures.State
    unit_of_work: UnitOfWorkFactory
    clock: Clock  # shop.domain.ports
    ready: bool

    def __init__(self, *, unit_of_work: UnitOfWorkFactory, clock: Clock) -> None:
        super().__init__({"unit_of_work": unit_of_work, "clock": clock, "ready": False})


# --- shop/adapters/http/dependencies.py
def get_api_state(request: Request) -> ApiState:
    state = request.app.state
    if not isinstance(state, ApiState):
        raise RuntimeError(f"app.state is {type(state).__name__}, not ApiState: the lifespan has not run")
    return state


ApiStateDependency = Annotated[ApiState, Depends(get_api_state)]


async def get_unit_of_work(state: ApiStateDependency) -> AsyncIterator[UnitOfWork]:
    async with state.unit_of_work() as unit_of_work:  # one per request, closed when the request ends
        yield unit_of_work


UnitOfWorkDependency = Annotated[UnitOfWork, Depends(get_unit_of_work)]


def get_create_user(state: ApiStateDependency, unit_of_work: UnitOfWorkDependency) -> CreateUser:
    return CreateUser(unit_of_work, state.clock)


CreateUserDependency = Annotated[CreateUser, Depends(get_create_user)]
```

- **Every process-scoped object is a declared field of `ApiState`.** `State` stores attributes in a dictionary, so
  the keyword-only constructor is what makes a missing field an error. No bare `app.state.x = ...` anywhere.
- **`get_api_state` is the only code that touches `request.app.state`.** Everything else takes
  `state: ApiStateDependency`.
- **Each dependency has one `Annotated` alias.** Do not write `param: T = Depends(...)`.
- **Request-scoped objects come from a provider that yields inside `async with`.** Its exit code runs after the
  response is sent, error or not. That is safe only because it never commits: the use case commits through the
  unit of work before the handler returns. A provider that commits on exit reports success for a write it then
  loses.
- **A use case is built per request,** by a plain provider, on that request's unit of work.
- A `yield` provider that catches an exception re-raises it. Request state never goes on `ApiState`.
- Do not use `Depends(..., scope="lifespan")`: process-scoped objects go on the typed state.

## Application factory and lifespan

```python
# --- shop/infrastructure/api.py
def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()  # loaded once, at startup; a bad value stops the process here

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        async with AsyncExitStack() as stack:
            engine = await stack.enter_async_context(open_database(settings))  # shop/infrastructure/connectors.py
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            state = ApiState(unit_of_work=partial(open_unit_of_work, session_factory), clock=utc_now)
            app.state = state  # assigned once, after every connector is open
            sweeper = asyncio.create_task(sweep_stale_jobs(state.unit_of_work))
            state.ready = True
            try:
                yield
            finally:
                state.ready = False
                sweeper.cancel()
                with suppress(asyncio.CancelledError):
                    await sweeper

    app = FastAPI(lifespan=lifespan)
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,  # explicit origins only
            allow_credentials=True,
            allow_methods=["GET", "POST", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type"],
        )
    app.add_exception_handler(ShopError, handle_shop_error)
    app.include_router(health)
    app.include_router(users, prefix="/api/v1")
    return app
```

- **Every connector is entered on the one `AsyncExitStack`,** through its factory. Teardown then runs in reverse
  order, and a startup that fails part-way closes what had opened. `python-architecture-patterns` owns the
  factories; never build a client in the lifespan body or at import time.
- **A background task the lifespan starts is cancelled and awaited in `finally`,** before the stack unwinds, so it
  stops while its connectors are still open.
- Settings load in `create_app()`, because middleware is added before the lifespan runs. Importing the module
  still builds nothing. A test passes its own `Settings`.
- **CORS:** with `allow_credentials=True`, none of `allow_origins`, `allow_methods`, or `allow_headers` may be
  `["*"]`; name each value, and take the origins from configuration.
- **A mounted sub-application's lifespan does not run at all** unless the outer lifespan enters it:
  `await stack.enter_async_context(inner.router.lifespan_context(inner))`. `request.app` inside it is the inner
  application, with its own state.

## Handlers and health routes

```python
@users.post("/users", status_code=201)
async def create_user(body: UserIn, use_case: CreateUserDependency) -> UserOut:
    user = await use_case.execute(CreateUserRequest.from_raw(email=body.email, name=body.name))
    return UserOut.from_domain(user)


@health.get("/readyz")
async def readyz(state: ApiStateDependency, response: Response) -> dict[str, bool]:
    if not state.ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"ready": state.ready}
```

- **A handler parses the input, calls exactly one use case, and maps the result.** No repository, session, or
  second use case in a handler.
- Pydantic schemas live here, separate for input, update, and output. A timestamp leaves as `format_iso()` text
  (`python-timestamps`). The output schema has no password or hash field.
- A liveness route (`/livez`) takes no dependency and always answers 200. Readiness reads the flag. The paths
  are placeholders.

## Errors

`python-error-handling` owns the hierarchy under `ShopError` and the shape of the ordered table. The HTTP adapter
has its own table, with status codes, and one handler that serves every route:

```python
# --- shop/adapters/http/errors.py
# (error, status code, public message). None: the error's own message is safe to show. Most specific first.
ERROR_TABLE: tuple[tuple[type[ShopError], int, str | None], ...] = (
    (InvalidInputError, 422, None),
    (EmailAlreadyExistsError, 409, "that email is already registered"),
)
INTERNAL_ERROR = (500, "internal error")


async def handle_shop_error(request: Request, exc: Exception) -> JSONResponse:
    for error_type, status, message in ERROR_TABLE:
        if isinstance(exc, error_type):
            logger.warning("%s %s rejected: %s", request.method, request.url.path, exc)
            return JSONResponse({"detail": message or str(exc)}, status_code=status)
    logger.error("%s %s failed", request.method, request.url.path, exc_info=exc)
    status, message = INTERNAL_ERROR
    return JSONResponse({"detail": message}, status_code=status)
```

- Handlers do not catch domain errors or raise `HTTPException` for them. They let the error reach this handler.
- A row is a caller's mistake and logs one warning line. A `ShopError` with no row is a failure on our side: it
  logs the traceback and answers with the generic message.
- Anything that is not a `ShopError` gets the framework's plain 500, which shows nothing of the exception while
  `debug` is off. Never put `str(exc)` of an arbitrary exception, or the input, in a response.

## Tests through the HTTP client

```python
@pytest_asyncio.fixture
async def app(settings: Settings) -> AsyncIterator[FastAPI]:
    app = create_app(settings)
    async with app.router.lifespan_context(app):  # startup, then teardown after the test
        yield app


@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        yield client
```

- **`ASGITransport` does not run the lifespan.** Without the `app` fixture, a route that needs state fails with
  the `RuntimeError` from `get_api_state`. `app.router.lifespan_context(app)` needs no extra package but is not in
  Starlette's documentation. The documented way is `asgi_lifespan.LifespanManager(app)` with
  `ASGITransport(app=manager.app)`: a new dependency, so ask first.
- Replace a provider with `app.dependency_overrides[get_unit_of_work] = lambda: InMemoryUnitOfWork()`, keyed by
  the original function, on a fresh app per test. A use case alone needs no app: build it on in-memory adapters.
- `AsyncClient(transport=ASGITransport(app=app))`, not the removed `AsyncClient(app=app)`.
- Do not import Starlette's `TestClient`: it currently warns that httpx is deprecated for it in favor of httpx2,
  and under `filterwarnings = ["error"]` that fails collection. No client change is decided.
- Fixtures, markers, and fakes belong to `python-testing`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing a use case, a
  port, a connector factory, or the composition root.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when adding a domain error or a row to
  the error table.
- `python-configuration` (`.claude/skills/python-configuration/`): load when writing the settings class or handling
  secrets.
- `python-testing` (`.claude/skills/python-testing/`): load when configuring async tests, fixtures, or fakes.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when a schema or a token carries a timestamp.

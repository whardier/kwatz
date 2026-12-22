---
name: python-fastapi
description: >
  Load when building or changing a FastAPI application: the app factory, lifespan, routers, Annotated dependencies,
  the async SQLAlchemy session, CORS, JWT and password auth, or tests through the HTTP client. Covers that wiring.
  Not for the directory tree (python-project-structure) or settings classes (python-configuration).
sources:
  - path: .reference/skills.sh/.agents/skills/fastapi-templates
    date: 2026-12-22
    hash: ff45d61c054d67cf62da1b1ce0107ac8185cf5061e80bbf38ac6156f4a5d0542
---

# FastAPI application wiring

Targets Python 3.14. No version is set for FastAPI, uvicorn, SQLAlchemy, PyJWT, pwdlib, or httpx: the forms below
were checked against their current documentation on 2026-12-22, so check the documentation for the installed version
before relying on a detail. No database or driver is decided. The database URL, and with it the driver, comes from
configuration; never write one into code.

Add dependencies with uv: `uv add fastapi uvicorn 'sqlalchemy[asyncio]'`, plus the driver once a database is chosen,
and `uv add --dev httpx pytest-asyncio` for tests. Auth adds more; see the reference file.

Read `references/auth.md` when adding login, password hashing, JWT issuing or checking, or a current-user dependency.

## What is FastAPI-specific in the layout

`python-project-structure` owns the tree. FastAPI adds only: one module that builds the app (`main.py`), one
`APIRouter` per resource mounted under a versioned prefix, and one module of shared dependency aliases.

## Application factory and lifespan

```python
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import Settings, get_settings
from app.routes import router


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_async_engine(settings.database_url)  # URL and driver come from configuration
        app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)
        yield
        await engine.dispose()

    app = FastAPI(lifespan=lifespan)
    app.dependency_overrides[get_settings] = lambda: settings
    if origins := settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,  # explicit origins only
            allow_credentials=True,
            allow_methods=["GET", "POST", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type"],
        )
    app.include_router(router, prefix="/api/v1")
    return app
```

- Build the app in a factory that accepts settings, so a test passes its own. Run it with
  `uvicorn --factory app.main:create_app`.
- Create the engine in the lifespan, not at import time, and dispose it after `yield`.
- Use `lifespan`, not `@app.on_event`: those decorators are deprecated, and FastAPI skips them when `lifespan` is set.
  A mounted sub-application's lifespan does not run at all unless the parent's lifespan enters it.
- CORS: list origins from configuration. With `allow_credentials=True`, none of `allow_origins`, `allow_methods`, or
  `allow_headers` may be `["*"]`; name each value.
- Leave `echo` off on the engine outside local debugging; it logs every statement.

## Dependencies

Declare each dependency once as an `Annotated` alias and use the alias in signatures. Do not write
`param: T = Depends(...)`.

```python
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    # begin() commits when the block exits cleanly and rolls back when it raises.
    async with request.app.state.session_factory.begin() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session, scope="function")]
```

- A dependency with `yield` runs its exit code **after the response is sent** by default (`scope="request"`). A commit
  that fails there cannot change the response, so the client sees success for a write that was lost.
  `scope="function"` runs the exit code when the handler returns, before the response.
- If a `yield` dependency catches an exception, re-raise it unless it raises an `HTTPException` instead. A swallowed
  exception becomes a 500 with nothing in the logs.
- `Depends(dep, scope="lifespan")` creates a value once at startup and shares it across requests. It is an
  alternative to `app.state` for clients and pools.

## SQLAlchemy in handlers

- `async_sessionmaker`, not the stale `sessionmaker(class_=AsyncSession)`. Set `expire_on_commit=False` so objects
  stay readable after the commit.
- `select()` style only, never `session.query`: `await session.get(Model, key)`,
  `await session.scalar(select(Model).where(...))`, `(await session.scalars(select(Model))).all()`.
- Attribute access must not trigger a lazy load under asyncio. Load relationships with `selectinload()`, or set
  `lazy="raise"` so a missed one fails loudly.
- One `AsyncSession` per request and per task. Never share one across the tasks of a `TaskGroup`.
- `await session.flush()` to get a generated key inside the request; the dependency commits.

A generic repository, where one is wanted (`python-design-patterns` covers whether it is):

```python
class Repository[M: Base]:
    def __init__(self, model: type[M]) -> None:
        self.model = model

    async def get(self, session: AsyncSession, key: int) -> M | None:
        return await session.get(self.model, key)

    async def page(self, session: AsyncSession, *, offset: int = 0, limit: int = 100) -> Sequence[M]:
        return (await session.scalars(select(self.model).offset(offset).limit(limit))).all()
```

## Handlers

- Keep handlers thin: parse, call a service or repository, map the result. Business rules live below the router.
- Annotate the return type with the response schema (`-> UserOut`); FastAPI validates and filters the response with
  it.
- Use separate schemas for input, update, and output. The output schema has no password or hash field.
- Raise `HTTPException` with a fixed `detail`. Never pass `str(exc)`: exception text can carry request data.
  Translate known domain errors to 4xx and let anything unexpected become a 500.
- Authentication is not authorization. After resolving the current user, check that the user may act on this
  object, and return 403 when not.
- Request validation rules belong to `python-error-handling`.

## Tests through the HTTP client

```python
@pytest_asyncio.fixture
async def session(settings: Settings) -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(settings.database_url)  # the test database URL, from configuration
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(session: AsyncSession, settings: Settings) -> AsyncIterator[AsyncClient]:
    app = create_app(settings)

    async def override_session() -> AsyncIterator[AsyncSession]:
        yield session

    app.dependency_overrides[get_session] = override_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
```

- `AsyncClient(transport=ASGITransport(app=app))`, not the removed `AsyncClient(app=app)`.
- `ASGITransport` does not run the lifespan. Either override the dependencies that need startup state, as above, or
  wrap the app in `asgi_lifespan.LifespanManager` and pass `manager.app` to the transport.
- Overrides are keyed by the original dependency function and last until removed. Build a fresh app per test, or
  reset with `app.dependency_overrides = {}`.
- Form endpoints such as an OAuth2 login take `data=`, not `json=`.
- Starlette's synchronous `TestClient` currently warns that using it with httpx is deprecated in favor of httpx2.
  No client change is decided, so use the pattern above.
- Async fixtures, markers, and loop scope belong to `python-testing`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where modules and
  tests go.
- `python-configuration` (`.claude/skills/python-configuration/`): load when writing the settings class or handling
  secrets.
- `python-testing` (`.claude/skills/python-testing/`): load when configuring async tests, fixtures, or mocks.
- `python-async` (`.claude/skills/python-async/`): load when a handler runs concurrent work or needs a timeout.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when validating input or designing the
  error hierarchy behind the HTTP mapping.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether a repository or
  service layer is worth adding.
- `python-background-jobs` (`.claude/skills/python-background-jobs/`): load when a request should return a job ID
  and finish the work later.

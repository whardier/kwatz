---
name: python-testing
description: >
  Load when writing, fixing, or configuring Python tests: fixtures, parametrization, mocks and fakes, async tests,
  tests of retries and timeouts, time control, markers, coverage, or pytest settings. Covers pytest practice for this
  repository. Not for the retry code itself (python-resilience) or FastAPI test clients (python-fastapi).
sources:
  - path: .reference/skills.sh/.agents/skills/python-testing-patterns
    date: 2026-12-22
    hash: 8113c05a831d4872c9294b0df26a335c09af423ee2e23d8b9b6817b300d96796
  - path: .reference/skills.sh/.agents/skills/async-python-patterns
    date: 2026-12-22
    hash: 5ed4e3ea95b394323088b0754668d72d8d0f70905826be41bf3b440f71fa9f07
---

# Python testing

Targets pytest 9, pytest-asyncio 1, pytest-socket 0.8, typeguard 4, Hypothesis 6, and pytest-cov 7 on Python 3.14.
Run everything through uv: `uv run pytest`. The rules come from the 2026-12-22 testing and async testing records in
`knowledge/decisions/`.

- `references/guards.md`: read when setting up or changing the test configuration: the `[tool.pytest]` table, the
  network guard, the environment fixture, the typeguard plugin and its canary, doctests, or coverage settings.
- `references/advanced.md`: read when writing property-based tests with Hypothesis, integration tests for an
  adapter, a staleness test for a generated file, or the test data fixture.

## Layout and what each directory may fake

`python-project-structure` owns the tree. There is no `__init__.py` anywhere under `tests/`: pytest runs with
`--import-mode=importlib`, and tests do not import from each other.

| Directory | Runs | Stands in for the outside |
| --- | --- | --- |
| `tests/unit/<layer>/` | one directory per layer: `domain/`, `use_cases/`, `adapters/`, `infrastructure/` | hand-written in-memory fakes of the ports |
| `tests/integration/` | each real adapter | its real dependency or an emulator of it |
| `tests/functional/` | the real entry points, with the real composition root and adapters | emulators only |
| `tests/data/` | nothing: small, synthetic, committed data files and a README on naming | |
| `tests/support/` | nothing: plain helper modules, on `pythonpath`, imported as `from in_memory import ...` | |

Mark every test module with its kind: `pytestmark = pytest.mark.unit`, `integration`, or `functional`.

## Fakes, builders, and outcomes

```python
# --- tests/conftest.py
@pytest.fixture
def clock() -> Callable[[], ZonedDateTime]:
    now = ZonedDateTime.parse_iso("2026-01-01T00:00:00+00:00[UTC]")
    return lambda: now


@pytest.fixture
def make_user(clock: Callable[[], ZonedDateTime]) -> Callable[..., User]:
    from shop.domain.user import User  # inside the fixture: see the conftest rule below
    from shop.domain.values import EmailAddress

    def build(*, email: str = "a@example.com", name: str = "Alice", is_active: bool = True) -> User:
        return User(
            id=uuid7(), email=EmailAddress.from_raw(email), name=name, created_at=clock(), is_active=is_active
        )

    return build


# --- tests/unit/use_cases/test_create_user.py
pytestmark = pytest.mark.unit


@pytest.mark.asyncio
async def test_create_user_duplicate_email_keeps_the_first(clock: Clock) -> None:
    unit_of_work = InMemoryUnitOfWork()  # tests/support/in_memory.py
    use_case = CreateUser(unit_of_work, clock)
    first = await use_case.execute(CreateUserRequest.from_raw(email="A@Example.com", name="Alice"))
    with pytest.raises(EmailAlreadyExistsError, match="a@example.com"):
        await use_case.execute(CreateUserRequest.from_raw(email="a@example.com", name="Other"))
    async with unit_of_work:
        assert await unit_of_work.users.find_by_email(first.email) == first
```

- **A use case is tested with in-memory fakes of its ports.** A fake is a small hand-written class in
  `tests/support/` that satisfies the port's Protocol structurally. `python-architecture-patterns` shows
  `InMemoryUnitOfWork`.
- **Never `unittest.mock` for one of the project's own classes,** sync or async. A mock accepts any call, so it
  keeps passing after the port changes.
- **An adapter is tested against an emulator of the service it talks to,** not a mock of the client library. A
  handler behind `httpx.MockTransport` is the emulator for an HTTP service, as below. Which emulators the stores
  get is open, because no store is chosen: ask.
- **A failure an emulator cannot produce is injected by patching the project's own wrapper method,** with
  `monkeypatch.setattr(SqlUnitOfWork, "commit", fail)` and a plain function. Never patch inside the client
  library.
- **Assert on outcomes:** what was stored, returned, raised, or logged. Not on an emulator's internals, and not on
  call counts, except where the count is the behavior, as it is for a retry.
- **Seed with builders.** A fixture returns a function that takes keyword overrides, as `make_user` does. Binary
  inputs are generated in the test, not committed.
- **A `conftest.py` never imports the package at module level.** Import inside the fixture. A module-level import
  loads the package before typeguard's hook, and the run aborts; `references/guards.md` has the details.

## Rules

- One behavior per test, arranged as arrange, act, assert. Name it `test_<unit>_<scenario>_<expected>`.
- Test the error paths: `with pytest.raises(UserNotFoundError, match="user-42")`. `match` is a regular expression
  applied with `re.search`.
- Tests share no state and pass in any order. Whatever a test creates, a fixture removes.
- No test reaches the network: pytest-socket allows only localhost, and an autouse fixture removes the
  developer's credentials. Unit tests also touch no clock and no real sleep.
- A fixture that needs cleanup yields. The default scope is `function`; widen it only for an expensive, read-only
  resource. `autouse=True` is for isolation every test needs, not for test data.
- `monkeypatch.setenv`, `monkeypatch.delenv(name, raising=False)`, and `monkeypatch.setattr` undo themselves.
  `tmp_path` is a per-test `pathlib.Path`. Use both instead of editing `os.environ` or writing into the repository.
- Give parameter sets IDs so a failure names its case: `pytest.param(60, 59, False, id="before-expiry")`.
- Pure functions carry doctest examples, and `--doctest-modules` runs them. A doctest never does I/O.

## HTTP and retries

Emulate an HTTP service at the transport, so the adapter builds real requests and parses real responses. The same
handler tests retry behavior: count the requests it saw. Remove the wait with tenacity's `retry_with`, so the test
never sleeps.

```python
def flaky(failures: int) -> tuple[httpx.MockTransport, list[httpx.Request]]:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if len(seen) <= failures:
            raise httpx.ConnectError("refused", request=request)
        return httpx.Response(200, json={"status": "ok"})

    return httpx.MockTransport(handler), seen


def test_fetch_retries_transient_errors() -> None:
    transport, seen = flaky(failures=2)
    with httpx.Client(transport=transport) as client:
        assert fetch.retry_with(wait=wait_none())(client, "https://api.test/x") == {"status": "ok"}
    assert len(seen) == 3
```

Every retry policy gets three tests: it recovers after transient failures, it gives up after the attempt limit and
raises the documented exception, and it makes exactly one call for a permanent error such as a 400.

## Async tests

pytest-asyncio runs in strict mode: an async test needs `@pytest.mark.asyncio`, and an async fixture needs
`@pytest_asyncio.fixture`, not `@pytest.fixture`.

```python
@pytest_asyncio.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json={"ok": True}))
    async with httpx.AsyncClient(transport=transport, base_url="https://api.test") as client:
        yield client


@pytest.mark.asyncio
async def test_health_returns_ok(client: httpx.AsyncClient) -> None:
    assert (await client.get("/health")).json() == {"ok": True}
```

- The `event_loop` fixture is gone. Share a loop with `loop_scope`:
  `pytestmark = pytest.mark.asyncio(loop_scope="module")`, or `@pytest_asyncio.fixture(loop_scope="session",
  scope="session")`. A fixture's loop scope must be at least as wide as its caching scope. Inside a test, get the
  loop with `asyncio.get_running_loop()`.
- Overriding `event_loop_policy` is deprecated. A custom loop comes from the `pytest_asyncio_loop_factories` hook.
- A timeout raises the built-in `TimeoutError`: `with pytest.raises(TimeoutError)`. Keep test deadlines in
  milliseconds.
- A failure inside `asyncio.TaskGroup` arrives as an `ExceptionGroup`, which `pytest.raises(ValueError)` does not
  match. Use `with pytest.RaisesGroup(pytest.RaisesExc(ValueError, match="bad item")):`.
- A test that needs process-scoped state enters the lifespan and leaves it. `python-fastapi` has the fixture.

## Time

Code under test never reads the clock: it takes one, a callable that returns a `whenever.ZonedDateTime`
(`python-timestamps` has the type and the forms). A test passes the `clock` fixture above, or a clock it can move:

```python
# --- tests/support/clocks.py
class SteppingClock:
    def __init__(self, start: str = "2026-01-01T00:00:00+00:00[UTC]") -> None:
        self.now = ZonedDateTime.parse_iso(start)

    def __call__(self) -> ZonedDateTime:
        return self.now

    def advance(self, **delta: float) -> None:
        self.now = self.now.add(**delta)  # clock.advance(minutes=5)
```

Do not add freezegun or time-machine: an injected clock needs neither. For code that cannot take a clock,
`python-timestamps` names the one helper to use.

## Markers and coverage

- The markers are `unit`, `integration`, and `functional`, and no others. Select with `uv run pytest -m unit`. A
  doctest carries no marker, so a `-m` selection leaves the doctests out.
- `skip` and `skipif` take a `reason`. `xfail` takes `reason` and `raises=`, so only the known failure is excused.
- Coverage is reported on every run by pytest-cov, from `addopts`. No threshold is set: do not add `fail_under`
  or `--cov-fail-under`. Coverage shows what was never run; it does not show that the assertions are good.
- Commit hooks and the CI gate belong to `python-code-style`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing a port, its
  in-memory implementation, or the adapter under test.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when testing routes, entering the lifespan, or
  overriding a provider.
- `python-resilience` (`.claude/skills/python-resilience/`): load when writing the retry, timeout, or circuit
  breaker that the tests exercise.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when a test builds, compares, or freezes a
  timestamp.
- `python-code-style` (`.claude/skills/python-code-style/`): load when changing the commit hooks or the CI gate that
  runs the tests.
- `python-async` (`.claude/skills/python-async/`): load when the code under test uses task groups, cancellation, or
  `asyncio.timeout()`.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where a test file or
  helper module goes.

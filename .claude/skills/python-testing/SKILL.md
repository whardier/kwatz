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

Targets pytest 9 on Python 3.14. pytest-asyncio, pytest-cov, and Hypothesis have no version target: check each
one's documentation for the installed version. Run everything through uv: `uv run pytest`.

## Layout and configuration

Tests live in `tests/` beside `src/`, split by kind (`tests/unit/`, `tests/integration/`), with shared fixtures in
`conftest.py`. Test directories need no `__init__.py` under the importlib import mode.

Configure pytest in `pyproject.toml` under `[tool.pytest]`, the native TOML table of pytest 9, where lists are lists.
Do not use the stale `[tool.pytest.ini_options]`; pytest refuses a file that has both tables.

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["tests"]
addopts = ["-ra", "--import-mode=importlib"]
strict = true
filterwarnings = ["error"]
markers = [
    "slow: takes more than a second",
    "integration: needs a real service",
]
asyncio_mode = "strict"
asyncio_default_fixture_loop_scope = "function"
asyncio_default_test_loop_scope = "function"
```

- `strict = true` turns on `strict_config`, `strict_markers`, `strict_parametrization_ids`, and `strict_xfail`: an
  unknown option, an unregistered marker, a duplicate parameter ID, or an unexpectedly passing `xfail` is an error.
  `strict_xfail` is the current name, not the stale `xfail_strict`.
- `filterwarnings = ["error"]` makes a deprecation fail the run. Add a narrow `ignore:` entry for a third-party
  warning; do not remove the line.

## Rules

- One behavior per test, arranged as arrange, act, assert. Name it `test_<unit>_<scenario>_<expected>`.
- Test the error paths, not only the success path: `with pytest.raises(NotFoundError, match="user-42")`. `match` is a
  regular expression applied with `re.search`.
- Tests share no state and pass in any order. Whatever a test creates, a fixture removes.
- Unit tests touch no network, clock, or real sleep. A test that needs a real service is marked `integration`.
- Mock at the boundary you own. Prefer passing a fake to the constructor over `patch`; when patching, patch the name
  where it is looked up (`myapp.service.send`), not where it is defined, and pass `autospec=True`.
- Assert on results and state. Assert on calls only when the call is the behavior, as it is for retries.

## Fixtures and parameters

- A fixture that needs cleanup yields: code after `yield` is the teardown, and it runs when the test fails.
- The default scope is `function`. Widen to `module` or `session` only for an expensive, read-only resource.
- `autouse=True` is for isolation that every test needs, such as resetting a registry. Not for test data.
- `@pytest.fixture(params=[...])` runs every dependent test once per value; read it from `request.param`.
- `monkeypatch.setenv`, `monkeypatch.delenv(name, raising=False)`, and `monkeypatch.setattr` undo themselves.
  `tmp_path` is a per-test `pathlib.Path`. Use both instead of editing `os.environ` or writing into the repository.
- Give parameter sets IDs so a failure names its case:

```python
@pytest.mark.parametrize(
    ("ttl", "elapsed", "expired"),
    [
        pytest.param(60, 59, False, id="before-expiry"),
        pytest.param(60, 60, True, id="at-expiry"),
    ],
)
def test_token_expiry(ttl: int, elapsed: int, expired: bool) -> None: ...
```

## HTTP and retries

Fake httpx at the transport, so the code under test builds real requests and parses real responses. The same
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

pytest-asyncio runs in strict mode here: an async test needs `@pytest.mark.asyncio`, and an async fixture needs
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
- Use `unittest.mock.AsyncMock` for an awaited collaborator; a plain `Mock` returns a value that cannot be awaited.

## Time

Do not read the clock inside the code under test. Take it as a parameter and pass a fixed one in tests:

```python
class Token:
    def __init__(self, ttl: timedelta, now: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self._now = now
        self.expires_at = now() + ttl
```

The project has not chosen a time-mocking library; freezegun and time-machine both freeze and move the clock for
code that cannot take one, so ask before adding either. Test datetimes are timezone-aware.

## Markers and coverage

- Register every marker in `markers`. Select with `uv run pytest -m "not slow"` or `-m integration`.
- `skip` and `skipif` take a `reason`. `xfail` takes `reason` and `raises=`, so only the known failure is excused.
- Coverage comes from pytest-cov: `uv run pytest --cov --cov-report=term-missing`. Add `--cov-report=xml` for CI.
  Coverage shows what was never run; it does not show that the assertions are good.

## References

- `references/advanced.md`: read when writing property-based tests with Hypothesis, testing database code,
  configuring coverage, or adding the CI test workflow.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-async` (`.claude/skills/python-async/`): load when the code under test uses task groups, cancellation, or
  `asyncio.timeout()`.
- `python-resilience` (`.claude/skills/python-resilience/`): load when writing the retry, timeout, or circuit
  breaker that the tests exercise.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when testing FastAPI routes and dependency overrides.

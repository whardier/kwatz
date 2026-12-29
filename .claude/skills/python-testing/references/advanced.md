# Python testing: properties, adapters, HTTP emulator, generated files, test data

Read this for one of the tasks below. Everything else is in `SKILL.md`. Run on Hypothesis 6 and pytest 9 on
2026-12-22; the HTTP emulator on 2026-12-29.

## Property-based tests

Use Hypothesis where inputs have structure worth exploring: a round trip (`decode(encode(x)) == x`), idempotence,
an ordering, or "never raises for valid input". Keep example tests for named business cases.

```python
@given(st.emails(), st.text(min_size=1).filter(str.strip))
def test_from_raw_is_idempotent(email: str, name: str) -> None:
    once = CreateUserRequest.from_raw(email=email, name=name)
    assert CreateUserRequest.from_raw(email=once.email.value, name=once.name) == once
```

Two profiles, registered once in the root `conftest.py`:

```python
from hypothesis import settings

settings.register_profile("dev", max_examples=200)  # explores more
settings.register_profile("ci", max_examples=50, derandomize=True)  # smaller, and the same inputs every run
settings.load_profile("dev")
```

- CI selects its profile on the command line: `uv run pytest --hypothesis-profile=ci`. The flag wins over the
  `load_profile` call in the conftest. The example counts are starting values, not a recorded decision.
- Name the second profile `ci` and register it yourself. Hypothesis has a built-in profile of that name that it
  loads when it detects a CI environment, and registering replaces it, so CI runs what this file says.
- State the property; do not reimplement the function under test inside the assertion.
- Build domain objects with `st.builds(Model, ...)` and constrain at the strategy (`st.integers(min_value=1)`)
  instead of discarding inputs with `assume`.
- Hypothesis shrinks a failure to a minimal input and replays it from `.hypothesis/`; keep that directory out of
  Git. Turn the minimal input into a named example test when it is a real bug.
- A function-scoped fixture is not reset between generated inputs, and Hypothesis fails the test with a health
  check for using one. Create per-input state inside the test.

## Adapter tests

A real adapter and its in-memory twin pass the same assertions, so the two cannot drift. Write each assertion once,
as a plain function in the `tests/support/` of the package that owns the port, and call it from both places:

```python
# --- packages/shop-core/tests/support/contracts.py
async def check_duplicate_email_is_rejected(uow: UnitOfWork, make_user: Callable[..., User]) -> None:
    async with uow:
        await uow.users.save(make_user())
        await uow.commit()
    with pytest.raises(EmailAlreadyExistsError):
        async with uow:
            await uow.users.save(make_user())  # same email, new identifier


# --- packages/shop-storage-sql/tests/integration/test_unit_of_work.py
# packages/shop-core/tests/unit/ has the same test on the in-memory twin
pytestmark = pytest.mark.integration


@pytest_asyncio.fixture
async def uow(session_factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[UnitOfWork]:
    async with open_unit_of_work(session_factory) as uow:  # the real adapter, on the emulator
        yield uow


@pytest.mark.asyncio
async def test_duplicate_email_is_rejected(uow: UnitOfWork, make_user: Callable[..., User]) -> None:
    await contracts.check_duplicate_email_is_rejected(uow, make_user)
```

- The `uow` fixture is the only part that differs: the unit one returns `InMemoryUnitOfWork()`.
- **Which emulator each store gets is open,** because no store is chosen. Ask before adding one. It listens on
  locally.
- One fixture owns the connection, every test starts from a known schema, and nothing survives the test: create
  the schema once in a `session` fixture and give each test a transaction that is rolled back, or a fresh store.
- An emulator that works by patching one client library does not intercept another client for the same service. A
  change of client can turn an emulated test into a real call: change the emulator in the same commit.
- Inject a failure the emulator cannot produce by patching the project's own wrapper method:

```python
async def test_failed_commit_stores_nothing(uow: UnitOfWork, monkeypatch: pytest.MonkeyPatch) -> None:
    async def fail(self: SqlUnitOfWork) -> None:
        raise ConnectionError("connection lost")

    monkeypatch.setattr(SqlUnitOfWork, "commit", fail)
    ...  # save and commit, expect the error, then assert through a new unit of work that nothing was stored
```

- Integration tests run in Docker, with every service image pinned by digest and published for `linux/amd64` and
  `linux/arm64`. arm64 is not tested yet, by a recorded decision.

## HTTP emulator

No version is set for aiohttp or tenacity: check the documentation for the installed version. The handler records
what it received and answers with the statuses the test sets:

```python
# --- packages/shop-payments-acme/tests/support/fake_acme.py
@dataclass
class FakeAcme:
    statuses: Sequence[int] = ()  # answered in order, then 200
    seen: list[str] = field(default_factory=list)

    async def handle(self, request: web.Request) -> web.Response:
        self.seen.append(request.path)
        status = self.statuses[len(self.seen) - 1] if len(self.seen) <= len(self.statuses) else 200
        return web.json_response({"status": "ok"}, status=status)

    def app(self) -> web.Application:
        app = web.Application()
        app.router.add_get("/{tail:.*}", self.handle)
        return app


# --- packages/shop-payments-acme/tests/integration/test_client.py
@pytest.fixture
def acme() -> FakeAcme:
    return FakeAcme()


@pytest_asyncio.fixture
async def session(acme: FakeAcme) -> AsyncIterator[aiohttp.ClientSession]:
    async with TestServer(acme.app()) as server:  # a free port on 127.0.0.1
        async with aiohttp.ClientSession(base_url=server.make_url("/")) as session:
            yield session


@pytest.mark.asyncio
async def test_fetch_retries_transient_errors(acme: FakeAcme, session: aiohttp.ClientSession) -> None:
    acme.statuses = [503, 503]
    assert await fetch_status.retry_with(wait=wait_none())(session, "/x") == {"status": "ok"}
    assert len(acme.seen) == 3
```

## Generated files

A file generated from code, such as an OpenAPI document, is committed, and a test fails when it no longer matches:

```python
# from packages/shop-server/tests/unit/, parents[4] is the repository root; the path is a placeholder
OPENAPI = Path(__file__).parents[4] / "docs" / "openapi.json"


def test_openapi_document_is_current(settings: Settings) -> None:
    rendered = json.dumps(create_app(settings).openapi(), indent=2, sort_keys=True) + "\n"
    assert OPENAPI.read_text() == rendered, "regenerate docs/openapi.json"
```

- The test and the generator call the same render function, so they cannot disagree about formatting.
- Sort keys and end with one newline, so the file is stable and the end-of-file hook leaves it alone.
- `create_app()` builds the schema without entering the lifespan, so this test needs no connector.
- The same check runs as a commit hook; `python-code-style` owns the hooks and the CI gate.

## Test data

A member's `tests/data/` holds small, synthetic, committed files and a README that explains their naming. One session
fixture in the member's `tests/conftest.py` checks them all, so a broken file is reported once instead of as a failure
in every test that reads it:

```python
DATA = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def data() -> Path:
    broken = []
    for path in sorted(DATA.glob("*.json")):
        try:
            json.loads(path.read_text())
        except ValueError as exc:
            broken.append(f"{path.name}: {exc}")
    if broken:
        pytest.fail("broken test data: " + "; ".join(broken), pytrace=False)
    return DATA
```

- Never commit real data, a real credential, or anything copied from a real account.
- Binary inputs are generated in the test or in a fixture, not committed.

## CI

`python-code-style` owns the commit hooks and the CI gate, which runs the hooks and then `uv run pytest`. This skill
defines no workflow.

# Python testing: property tests, databases, coverage, CI

Read this for one of the four tasks below. Everything else is in `SKILL.md`.

## Property-based tests

Use Hypothesis when a function has an invariant over a whole input space: a round trip (`decode(encode(x)) == x`),
idempotence, an ordering, or "never raises for valid input". Keep example tests for named business cases.

```python
from hypothesis import given
from hypothesis import strategies as st


@given(st.lists(st.integers()))
def test_sort_is_idempotent(values: list[int]) -> None:
    assert sorted(sorted(values)) == sorted(values)
```

- State the property, do not reimplement the function under test inside the assertion.
- Build domain objects with `st.builds(Model, ...)` and constrain at the strategy (`st.integers(min_value=1)`)
  instead of discarding inputs with `assume`.
- Hypothesis shrinks a failure to a minimal input and replays it from `.hypothesis/`; keep that directory out of
  Git. Turn the minimal input into a named example test when it is a real bug.
- A function-scoped fixture is not reset between generated inputs, and Hypothesis fails the test with a health
  check for using one. Create per-input state inside the test.

## Database code

No database or driver is decided for this project, so the pattern is shown with the standard library. It carries
over to any driver: one fixture owns the connection, every test starts from a known schema, and nothing survives
the test.

```python
@pytest.fixture
def conn() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE users (email TEXT UNIQUE)")
    yield connection
    connection.close()


def test_duplicate_email_is_rejected(conn: sqlite3.Connection) -> None:
    add_user(conn, "a@example.com")
    with pytest.raises(sqlite3.IntegrityError):
        add_user(conn, "a@example.com")
```

- Against a server database, create the schema once in a `session` fixture and wrap each test in a transaction
  that the fixture rolls back.
- Test constraints and queries against the same engine production uses. An in-memory SQLite test says nothing
  about another engine's types, locking, or SQL dialect; mark the real-engine tests `integration`.
- Run integration tests in Docker, on `linux/amd64` and `linux/arm64`, with the service image pinned by digest.

## Coverage configuration

pytest-cov reads coverage.py's settings from `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["kwatz"]
branch = true

[tool.coverage.report]
show_missing = true
fail_under = 80
exclude_also = ["if TYPE_CHECKING:", "raise NotImplementedError"]
```

- `source` names the import package. `--cov` with no value then uses it.
- `fail_under` here replaces `--cov-fail-under` on the command line. The number is a project choice; 80 is a
  placeholder, not a recorded decision.
- `--cov-report=html` writes `htmlcov/` for reading locally; `--cov-report=xml` writes `coverage.xml` for CI.
- `exclude_also` adds patterns to the default exclusions, which already cover `# pragma: no cover`.

## CI workflow

Actions are pinned by full commit SHA with the version in a comment. Dependencies come from the lockfile through
uv, and the Python version from the project.

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha> # <version>
      - uses: astral-sh/setup-uv@<sha> # <version>
      - run: uv python install
      - run: uv sync --locked
      - run: uv run pytest --cov --cov-report=xml
```

- One Python version, 3.14, so there is no version matrix.
- This job runs on one architecture. The project also requires tests to pass in Docker on `linux/amd64` and
  `linux/arm64`; that job is not defined yet.
- No coverage service is chosen. Upload `coverage.xml` with a SHA-pinned action once one is.

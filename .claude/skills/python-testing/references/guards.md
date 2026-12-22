# Test configuration and guards

Read this when setting up or changing the test configuration. Every setting below was run together on pytest 9,
pytest-asyncio 1, pytest-socket 0.8, typeguard 4, Hypothesis 6, and pytest-cov 7 on 2026-12-22.

## The pytest table

Configure pytest in `pyproject.toml` under `[tool.pytest]`, the native TOML table of pytest 9, where lists are
lists. Do not use the stale `[tool.pytest.ini_options]`; pytest refuses a file that has both tables.

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["src", "tests"]
pythonpath = ["tests/support"]
addopts = [
    "-ra",
    "--import-mode=importlib",
    "--doctest-modules",
    "--disable-socket",
    "--allow-hosts=127.0.0.1,::1",
    "--cov",
    "--cov-report=term-missing",
]
strict = true
filterwarnings = ["error"]
doctest_optionflags = ["ELLIPSIS", "NORMALIZE_WHITESPACE"]
markers = [
    "unit: one layer, against in-memory fakes",
    "integration: a real adapter against its dependency or an emulator",
    "functional: a real entry point with the real composition root",
]
typeguard-packages = ["shop"]
asyncio_mode = "strict"
asyncio_default_fixture_loop_scope = "function"
asyncio_default_test_loop_scope = "function"
```

- `strict = true` turns on `strict_config`, `strict_markers`, `strict_parametrization_ids`, and `strict_xfail`: an
  unknown option, an unregistered marker, a duplicate parameter ID, or an unexpectedly passing `xfail` is an error.
  `strict_xfail` is the current name, not the stale `xfail_strict`.
- `filterwarnings = ["error"]` makes any warning fail the test that raised it. Add a narrow `ignore:` entry for a
  third-party warning; do not remove the line. Two of the guards below depend on it.
- `testpaths` includes `src` so that `--doctest-modules` collects the package's docstrings.

## No network

`--disable-socket --allow-hosts=127.0.0.1,::1` lets a test reach an emulator on localhost and nothing else.

- A blocked call raises `pytest_socket.SocketConnectBlockedError` and, first, emits a plain `UserWarning`. Under
  `filterwarnings = ["error"]` the warning is what fails the test, so the report shows
  `UserWarning: A test tried to use socket.socket.connect() with host ...`. Both are ordinary exceptions: code
  that catches `Exception` around the call swallows the block, and the test passes. A broad `except` in an adapter
  is therefore also a hole in this guard.
- Do not add `--allow-unix-socket` for asyncio. With `--allow-hosts` set, creating a socket is allowed and only
  `connect()` is checked, so asyncio tests, `asyncio.to_thread`, subprocesses, and a localhost server all run
  without it. It is needed only when a test connects to a Unix domain socket path, for example an emulator that
  listens on one. With `--disable-socket` alone, and no `--allow-hosts`, every asyncio test fails at setup unless
  the flag is added.
- A test never opts out with `@pytest.mark.enable_socket` or the `socket_enabled` fixture.
- pytest-socket's newer documentation names a `SocketBlockedWarning` class. The 0.8 target does not have it, so a
  `filterwarnings` entry that names it is a configuration error.

## No ambient configuration

```python
# --- tests/conftest.py
AMBIENT_PREFIXES = ("SHOP_", "AWS_")  # the settings prefix, plus each provider's variables as it is adopted
FAKE_ENVIRONMENT = {"SHOP_ENVIRONMENT": "test"}  # placeholder values, never real ones


@pytest.fixture(autouse=True)
def no_ambient_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in os.environ:
        if name.startswith(AMBIENT_PREFIXES):
            monkeypatch.delenv(name)
    for name, value in FAKE_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)
```

Every test then starts without the developer's credentials and profile variables, and with fake ones, so it cannot
act as a real account. The prefixes and values above are placeholders: no provider is chosen. Add a provider's
variables in the same change that adopts it.

## Runtime type checks

`typeguard-packages = ["shop"]` installs typeguard's import hook when pytest configures itself. Every annotated
function in the package then checks its arguments and return value during the test run, and only then.

- The key is the hyphenated name, and under `[tool.pytest]` its value is a list. A string is rejected
  (`expects a list for type 'linelist'`), and `typeguard_packages` is an unknown option. `--typeguard-packages=shop`
  in `addopts` also works. typeguard's own documentation shows only the `[tool.pytest.ini_options]` form.
- **The conftest trap.** A `conftest.py` that pytest loads at startup, and that imports the package at module
  level, loads it before the hook exists. typeguard then emits `InstrumentationWarning: typeguard cannot check
  these packages because they are already imported: shop`. Under `filterwarnings = ["error"]` pytest stops with
  an `INTERNALERROR` and exit status 3 before collecting anything. Without that line the run continues with the
  package unchecked.
- Which conftest files load at startup depends on the command line. `tests/conftest.py` always does.
  `tests/unit/conftest.py` does when the run is `pytest tests/unit/...`, and not in a full run. So the rule has no
  exceptions: no `conftest.py` imports the package at module level. Import inside the fixture body. Test modules
  and `tests/support/` modules may import it at the top, because they load during collection.
- **The canary.** One test proves the hook is active, so the guard cannot be lost silently if the warning filter
  changes:

```python
def test_typeguard_is_active() -> None:
    with pytest.raises(typeguard.TypeCheckError):
        slugify(42)  # type: ignore[arg-type]  # any annotated function of the package, called with a wrong type
```

## Doctests

- `--doctest-modules` imports every module under `src`, so a module that does work at import time fails
  collection. Nothing is built at import time anyway.
- `ELLIPSIS` lets `...` stand for text that varies, and `NORMALIZE_WHITESPACE` ignores line wrapping in expected
  output. A doctest that needs more than those has outgrown a docstring: move it to `tests/unit/`.
- Doctests go on pure functions only, and never do I/O.

## Coverage

pytest-cov reads coverage.py's settings from `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["shop"]
branch = true

[tool.coverage.report]
show_missing = true
exclude_also = ["if TYPE_CHECKING:", "raise NotImplementedError"]
```

- `source` names the import package, and `--cov` with no value then uses it. In this project it is `kwatz`.
- There is no `fail_under`. Coverage is reported on every run and no threshold is set.
- `--cov-report=xml` writes `coverage.xml` when a tool needs it. `--no-cov` turns the report off for one run.
- `exclude_also` adds patterns to the default exclusions, which already cover `# pragma: no cover`.

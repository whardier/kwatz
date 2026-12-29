# Test configuration

Read this when setting up or changing the test configuration. The settings below were run together on pytest 9,
pytest-asyncio 1, typeguard 4, Hypothesis 6, and pytest-cov 7 on 2026-12-29.

## The pytest table

One table, in the workspace root's `pyproject.toml`: `[tool.pytest]`, the native TOML table of pytest 9, where lists
are lists. Do not use the stale `[tool.pytest.ini_options]`; pytest refuses a file that has both tables.

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["packages", "tests"]
pythonpath = ["packages/shop-core/tests/support", "packages/shop-payments-acme/tests/support"]
addopts = [
    "-ra",
    "--import-mode=importlib",
    "--doctest-modules",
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
typeguard-packages = ["shop_core", "shop_payments_acme"]
asyncio_mode = "strict"
asyncio_default_fixture_loop_scope = "function"
asyncio_default_test_loop_scope = "function"
```

- `strict = true` turns on `strict_config`, `strict_markers`, `strict_parametrization_ids`, and `strict_xfail`: an
  unknown option, an unregistered marker, a duplicate parameter ID, or an unexpectedly passing `xfail` is an error.
  `strict_xfail` is the current name, not the stale `xfail_strict`.
- `filterwarnings = ["error"]` makes any warning fail the test that raised it. Add a narrow `ignore:` entry for a
  third-party warning; do not remove the line.
- `testpaths` names `packages`, so members' tests and their `src/` docstrings are collected without a list per
  member, and `tests` for the cross-package ones.
- **A new member goes into three lists:** `typeguard-packages`, the coverage `source`, and, when it has helpers,
  `pythonpath`. A package missing from the first two is silently unchecked and unmeasured.
- `pythonpath` is for pytest only. List each helper directory in `[tool.ty.environment] extra-paths` too, or `ty check`
  cannot resolve the import.

## Where a `conftest.py` goes

| File | Holds |
| --- | --- |
| `conftest.py` at the repository root | what every package needs: the environment fixture, `clock`, Hypothesis profiles |
| `packages/<name>/tests/conftest.py` | that member's builders and data fixture |
| `tests/conftest.py` | fixtures for cross-package tests only; it does not reach `packages/` |

## No ambient configuration

```python
# --- conftest.py at the repository root
AMBIENT_PREFIXES = ("SHOP_", "AWS_")  # the settings prefix, plus each provider's variables as it is adopted
FAKE_ENVIRONMENT = {"SHOP_ENVIRONMENT": "test"}  # placeholder values, never real ones


def reset_environment(patch: pytest.MonkeyPatch) -> None:
    for name in list(os.environ):
        if name.upper().startswith(AMBIENT_PREFIXES):  # settings read names in either case
            patch.delenv(name)
    for name, value in FAKE_ENVIRONMENT.items():
        patch.setenv(name, value)


def pytest_configure(config: pytest.Config) -> None:  # before any test module is imported
    patch = pytest.MonkeyPatch()
    config.add_cleanup(patch.undo)
    reset_environment(patch)


@pytest.fixture(autouse=True)
def no_ambient_configuration(monkeypatch: pytest.MonkeyPatch) -> None:  # what a test set earlier in the run
    reset_environment(monkeypatch)
```

Every test then starts without the developer's credentials and profile variables, and with fake ones, so it cannot
act as a real account. The prefixes and values above are placeholders: no provider is chosen. Add a provider's
variables in the same change that adopts it.

## Runtime type checks

`typeguard-packages` installs typeguard's import hook when pytest configures itself. Every annotated function in the
listed packages then checks its arguments and return value during the test run, and only then.

- The key is the hyphenated name, its values are import names, and under `[tool.pytest]` it is a list. A string is
  rejected (`expects a list for type 'linelist'`), and `typeguard_packages` is an unknown option. typeguard's own
  documentation shows only the `[tool.pytest.ini_options]` form.
- **The conftest trap.** A `conftest.py` that pytest loads at startup, and that imports a listed package at module
  level, loads it before the hook exists. typeguard then emits `InstrumentationWarning: typeguard cannot check
  these packages because they are already imported: shop_core`. Under `filterwarnings = ["error"]` pytest stops
  with an `INTERNALERROR` and exit status 3. Without that line the run continues with the package unchecked.
- Which conftest files load at startup depends on the command line. The root `conftest.py` and `tests/conftest.py`
  do in a full run. A member's `tests/conftest.py` does not, but does under `pytest packages/shop-core`, so a full
  run passes and a narrowed one aborts. So the rule has no exceptions. Test modules and `tests/support/` modules may
  import packages at the top, because they load during collection.
- **The canary.** One test proves the hook is active, so the check cannot be lost silently:

```python
def test_typeguard_is_active() -> None:
    with pytest.raises(typeguard.TypeCheckError):
        slugify(42)  # type: ignore[arg-type]  # any annotated function of a listed package, called with a wrong type
```

## Doctests

- `--doctest-modules` imports every module it finds under `testpaths`, so a module that does work at import time
  fails collection. Nothing is built at import time anyway.
- `ELLIPSIS` lets `...` stand for text that varies, and `NORMALIZE_WHITESPACE` ignores line wrapping in expected
  output. A doctest that needs more than those has outgrown a docstring: move it to `tests/unit/`.
- Doctests go on pure functions only, and never do I/O.

## Coverage

pytest-cov reads coverage.py's settings from the root `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["shop_core", "shop_payments_acme"]
branch = true

[tool.coverage.report]
show_missing = true
exclude_also = ["if TYPE_CHECKING:", "raise NotImplementedError"]
```

- `source` names the import packages, and `--cov` with no value then uses it.
- There is no `fail_under`. Coverage is reported on every run and no threshold is set.
- `--cov-report=xml` writes `coverage.xml` when a tool needs it. `--no-cov` turns the report off for one run.
- `exclude_also` adds patterns to the default exclusions, which already cover `# pragma: no cover`.

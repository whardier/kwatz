"""Guards for the tests of every package, under `packages/` and `tests/` alike.

No `kwatz` module may be imported here. pytest loads this file before typeguard installs its import hook, so an import
here would load the package unchecked, and pytest would stop with INTERNALERROR.
"""

import os

import pytest

# The settings prefix. A provider's own prefix, and fake values for its variables, join in the change that adopts the
# provider. None is adopted yet, so no fake value is set.
AMBIENT_PREFIXES = ("KWATZ_",)


def remove_ambient_settings(patch: pytest.MonkeyPatch) -> None:
    """Remove the developer's own settings, in either case, as pydantic-settings reads them."""
    # A list, because the loop removes entries from the mapping it would otherwise be iterating over.
    for name in list(os.environ):
        if name.upper().startswith(AMBIENT_PREFIXES):
            patch.delenv(name)


def pytest_configure(config: pytest.Config) -> None:
    """Remove the settings for the whole run. pytest calls this before it imports a test module."""
    patch = pytest.MonkeyPatch()
    config.add_cleanup(patch.undo)
    remove_ambient_settings(patch)


@pytest.fixture(autouse=True)
def no_ambient_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove a setting that something set during the run, for the length of one test."""
    remove_ambient_settings(monkeypatch)

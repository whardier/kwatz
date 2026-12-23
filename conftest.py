"""Guards for the tests of every package, under `packages/` and `tests/` alike.

No `kwatz` module may be imported here. pytest loads this file before typeguard installs its import hook, so an import
here would load the package unchecked, and pytest would stop with INTERNALERROR.
"""

import os
import socket
import sys
from typing import Any

import pytest

# The settings prefix. A provider's own prefix, and fake values for its variables, join in the change that adopts the
# provider. None is adopted yet, so no fake value is set.
AMBIENT_PREFIXES = ("KWATZ_",)

# The audit events that Python raises for the socket calls that take an address. `connect_ex` raises `socket.connect`.
OUTBOUND_EVENTS = frozenset({"socket.connect", "socket.sendto", "socket.sendmsg"})


def remove_ambient_settings(patch: pytest.MonkeyPatch) -> None:
    """Remove the developer's own settings, in either case, as pydantic-settings reads them."""
    # A list, because the loop removes entries from the mapping it would otherwise be iterating over.
    for name in list(os.environ):
        if name.upper().startswith(AMBIENT_PREFIXES):
            patch.delenv(name)


def refuse_outside_hosts(allowed: frozenset[str]) -> None:
    """Fail every call that would reach an internet host which is not allowed, until the process ends.

    pytest-socket guards `connect` only, and only until a test's fixtures are torn down.
    """

    def hook(event: str, args: tuple[Any, ...]) -> None:
        if event not in OUTBOUND_EVENTS:
            return
        connection, address = args
        # A Unix socket reaches no other host. A socket that is connected already sends without an address.
        if connection.family not in (socket.AF_INET, socket.AF_INET6) or address is None:
            return
        if address[0] not in allowed:
            # Not an `Exception`, so a library's broad `except Exception` does not swallow it.
            pytest.fail(f'The test run called {event} with host "{address[0]}", which --allow-hosts does not list.')

    sys.addaudithook(hook)


def pytest_configure(config: pytest.Config) -> None:
    """Set the guards for the whole run. pytest calls this before it imports a test module."""
    patch = pytest.MonkeyPatch()
    config.add_cleanup(patch.undo)
    remove_ambient_settings(patch)
    # pytest-socket's own option, so that there is one list. Without it no host is allowed.
    hosts = (config.getoption("--allow-hosts") or "").split(",")
    refuse_outside_hosts(frozenset(host.strip() for host in hosts if host.strip()))


@pytest.fixture(autouse=True)
def no_ambient_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove a setting that something set during the run, for the length of one test."""
    remove_ambient_settings(monkeypatch)

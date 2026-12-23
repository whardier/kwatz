"""The guards around the test run work.

Each guard has a test here that fails when the guard is gone, so losing one cannot go unnoticed.
"""

import os
import re
import socket
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from typeguard import TypeguardFinder

pytestmark = pytest.mark.functional

THIS_FILE = Path(__file__).resolve()
ROOT = THIS_FILE.parents[2]

# Not an allowed host, and nothing sent to it leaves the machine when the guard is gone.
OUTSIDE = ("127.0.0.2", 9)


def ambient_settings() -> list[str]:
    """Name every environment variable that is a Kwatz setting, in either case, as pydantic-settings reads them."""
    return [name for name in os.environ if name.upper().startswith("KWATZ_")]


def refusal(event: str) -> str:
    return f'The test run called {event} with host "{OUTSIDE[0]}"'


def connect_outside() -> str:
    """Connect to a host that is not allowed. Return the guard's message, or "" when the guard did not stop the call."""
    with socket.socket() as connection:
        connection.settimeout(1)
        try:
            connection.connect(OUTSIDE)
        except pytest.fail.Exception as refused:
            return str(refused)
        except OSError:
            return ""
    return ""


SEEN_AT_IMPORT = ambient_settings()
# pytest imports this module while it collects the tests, where pytest-socket guards nothing.
CONNECTED_AT_IMPORT = connect_outside()


@pytest.fixture(scope="module")
def seen_by_a_module_fixture() -> list[str]:
    return ambient_settings()


def test_no_ambient_settings() -> None:
    assert ambient_settings() == []


def test_no_ambient_settings_at_import() -> None:
    assert SEEN_AT_IMPORT == []


def test_no_ambient_settings_in_a_module_fixture(seen_by_a_module_fixture: list[str]) -> None:
    assert seen_by_a_module_fixture == []


# The tests above pass on any machine that sets no such variable, which proves nothing. This one plants a variable. The
# readers are named by string, because ty rejects `__name__` on a callable.
@pytest.mark.parametrize("variable", ["KWATZ_PLANTED", "kwatz_planted"])
@pytest.mark.parametrize(
    "reader",
    [
        "test_no_ambient_settings",
        "test_no_ambient_settings_at_import",
        "test_no_ambient_settings_in_a_module_fixture",
    ],
)
def test_a_planted_setting_is_removed(reader: str, variable: str) -> None:
    node = f"{THIS_FILE.relative_to(ROOT).as_posix()}::{reader}"
    command = [sys.executable, "-m", "pytest", "--no-cov", "-q", node]
    env = os.environ | {variable: "1"}
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stdout + result.stderr


# A variable that appears after pytest_configure is for the autouse fixture to remove. A scope wider than a test's makes
# pytest set this one first.
@pytest.fixture(scope="class")
def planted_during_the_run() -> Iterator[None]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("KWATZ_PLANTED_LATE", "1")
        yield


@pytest.mark.usefixtures("planted_during_the_run")
def test_a_setting_made_during_the_run_is_removed() -> None:
    assert ambient_settings() == []


# pytest-socket warns before it raises, and `filterwarnings = ["error"]` turns the warning into the exception seen here.
# 192.0.2.1 is reserved for documentation, and the timeout keeps this from hanging when the guard is gone.
def test_network_is_blocked() -> None:
    with socket.socket() as connection:
        connection.settimeout(1)
        with pytest.raises(UserWarning, match=r"tried to use socket\.socket\.connect"):
            connection.connect(("192.0.2.1", 80))


# pytest-socket guards `connect` only. These are the other calls that take an address.
@pytest.mark.parametrize(
    ("kind", "call", "event"),
    [
        pytest.param(socket.SOCK_STREAM, lambda s: s.connect_ex(OUTSIDE), "socket.connect", id="connect_ex"),
        pytest.param(socket.SOCK_DGRAM, lambda s: s.sendto(b"x", OUTSIDE), "socket.sendto", id="sendto"),
        pytest.param(socket.SOCK_DGRAM, lambda s: s.sendto(b"x", 0, OUTSIDE), "socket.sendto", id="sendto-with-flags"),
        pytest.param(socket.SOCK_DGRAM, lambda s: s.sendmsg([b"x"], [], 0, OUTSIDE), "socket.sendmsg", id="sendmsg"),
    ],
)
def test_other_ways_to_an_outside_host_are_blocked(
    kind: socket.SocketKind, call: Callable[[socket.socket], int], event: str
) -> None:
    with socket.socket(socket.AF_INET, kind) as outbound:
        outbound.settimeout(1)
        with pytest.raises(pytest.fail.Exception, match=re.escape(refusal(event))):
            call(outbound)


def test_an_outside_host_is_blocked_during_collection() -> None:
    assert refusal("socket.connect") in CONNECTED_AT_IMPORT


# pytest-socket lifts its own restriction before a test's fixtures are torn down.
@pytest.fixture
def connects_in_its_teardown() -> Iterator[None]:
    yield
    assert refusal("socket.connect") in connect_outside()


@pytest.mark.usefixtures("connects_in_its_teardown")
def test_an_outside_host_is_blocked_in_a_teardown() -> None:
    pass


def test_the_local_host_stays_reachable() -> None:
    with (
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver,
        socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender,
    ):
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(1)
        sender.settimeout(1)
        address = receiver.getsockname()
        sender.sendto(b"sendto", address)
        sender.sendmsg([b"sendmsg"], [], 0, address)
        assert sender.connect_ex(address) == 0
        sender.sendmsg([b"connected"])
        assert [receiver.recv(16) for _ in range(3)] == [b"sendto", b"sendmsg", b"connected"]


# The usual canary calls an annotated function with a wrong type. No package has a function yet, so check the hook.
def test_typeguard_hook_is_installed() -> None:
    finders = [finder for finder in sys.meta_path if isinstance(finder, TypeguardFinder)]
    assert finders
    assert finders[0].should_instrument("kwatz_core")

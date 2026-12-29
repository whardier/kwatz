"""The guards around the test run work.

Each guard has a test here that fails when the guard is gone, so losing one cannot go unnoticed.
"""

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from typeguard import TypeguardFinder

pytestmark = pytest.mark.functional

THIS_FILE = Path(__file__).resolve()
ROOT = THIS_FILE.parents[2]


def ambient_settings() -> list[str]:
    """Name every environment variable that is a Kwatz setting, in either case, as pydantic-settings reads them."""
    return [name for name in os.environ if name.upper().startswith("KWATZ_")]


SEEN_AT_IMPORT = ambient_settings()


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


# The usual canary calls an annotated function with a wrong type. No package has a function yet, so check the hook.
def test_typeguard_hook_is_installed() -> None:
    finders = [finder for finder in sys.meta_path if isinstance(finder, TypeguardFinder)]
    assert finders
    assert finders[0].should_instrument("kwatz_core")

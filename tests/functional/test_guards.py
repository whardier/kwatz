"""The guards around the test run work.

Each guard has a test here that fails when the guard is gone, so losing one cannot go unnoticed.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.functional

THIS_FILE = Path(__file__).resolve()
ROOT = THIS_FILE.parents[2]


def test_no_ambient_settings() -> None:
    assert [name for name in os.environ if name.startswith("KWATZ_")] == []


# The test above passes on any machine that sets no such variable, which proves nothing. This one plants a variable.
def test_a_planted_setting_is_removed() -> None:
    node = f"{THIS_FILE.relative_to(ROOT).as_posix()}::test_no_ambient_settings"
    command = [sys.executable, "-m", "pytest", "--no-cov", "-q", node]
    env = os.environ | {"KWATZ_PLANTED": "1"}
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stdout + result.stderr

"""A commit runs every check that `uv run poe check` runs.

The check tasks and the commit hooks are two lists kept by hand. A check added to the first and left out of the second
would let a commit through that the command rejects.
"""

import tomllib
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
LOCKED = "uv run --no-sync "


def read(path: Path) -> dict[str, Any]:
    """Parse one TOML file."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


def tool_of(command: str) -> str:
    """Name the tool a command runs: its first word, and for ruff and ty the subcommand too."""
    words = command.split()
    return " ".join(words[:2] if words[0] in ("ruff", "ty") else words[:1])


def test_a_commit_runs_every_check() -> None:
    tasks = read(ROOT / "pyproject.toml")["tool"]["poe"]["tasks"]
    # A hook counts only if it runs the locked tool and runs on every commit, whatever files the commit holds.
    hooked = {
        tool_of(hook["entry"].removeprefix(LOCKED))
        for repo in read(ROOT / "prek.toml")["repos"]
        for hook in repo["hooks"]
        if hook.get("entry", "").startswith(LOCKED) and hook.get("always_run")
    }
    missing = [name for name in tasks["check"] if tool_of(tasks[name]) not in hooked]
    assert missing == []

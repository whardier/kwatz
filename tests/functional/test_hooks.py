"""A commit, a merge commit included, runs every check that `uv run poe check` runs.

The check tasks and the commit hooks are two lists kept by hand. A check added to the first and left out of the second
would let a commit or a merge through that the command rejects.
"""

import tomllib
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
LOCKED = "uv run --no-sync "
# Git runs pre-commit for `git commit`, the one that finishes a merge after a conflict included. For a merge without
# conflicts it runs pre-merge-commit instead.
STAGES = {"pre-commit", "pre-merge-commit"}


def read(path: Path) -> dict[str, Any]:
    """Parse one TOML file."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


def normalized(command: str) -> str:
    """Drop `--fix` and `--check`, the only intended difference: the hooks rewrite, and the tasks only report."""
    return " ".join(word for word in command.split() if word not in ("--fix", "--check"))


def test_a_commit_runs_every_check() -> None:
    tasks = read(ROOT / "pyproject.toml")["tool"]["poe"]["tasks"]
    config = read(ROOT / "prek.toml")
    # Without default_stages, prek makes a hook that names no stages eligible at every stage.
    default_stages = config.get("default_stages", STAGES)
    # A hook counts only if it runs the locked tool on every commit and every merge, whatever files they hold.
    hooked = {
        normalized(hook["entry"].removeprefix(LOCKED))
        for repo in config["repos"]
        for hook in repo["hooks"]
        if hook.get("entry", "").startswith(LOCKED)
        and hook.get("always_run")
        and set(hook.get("stages", default_stages)) >= STAGES
    }
    missing = [name for name in tasks["check"] if normalized(tasks[name]) not in hooked]
    assert missing == []


def test_setup_installs_the_hook_for_every_stage() -> None:
    # `prek install` installs the types listed here, whatever stages the hooks name. Without the key, pre-commit alone.
    installed = read(ROOT / "prek.toml").get("default_install_hook_types", ["pre-commit"])
    assert STAGES - set(installed) == set()

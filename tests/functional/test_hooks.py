"""A commit, a merge commit included, runs every check that `uv run poe check` runs.

The check tasks and the commit hooks are two lists kept by hand. A check added to the first and left out of the second
would let a commit or a merge through that the command rejects.

The comparison reads prek.toml and `[tool.poe]`, and cannot see:

- `SKIP`, `PREK_SKIP`, or `PYTEST_ADDOPTS` set in the shell
- a commit with `--no-verify`
- a clone where the hooks are not installed
- a setting of a tool itself, such as pytest's `testpaths`, which narrows the task and the hook alike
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
# The settings a check hook may hold, and those of prek.toml itself. Others, such as `args`, `env`, and `default_env`,
# can make a hook check less than its task. Add one here only if it cannot do that.
HOOK_SETTINGS = {"id", "name", "language", "entry", "always_run", "pass_filenames", "stages"}
FILE_SETTINGS = {"default_install_hook_types", "default_stages", "repos"}


def read(path: Path) -> dict[str, Any]:
    """Parse one TOML file."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


POE = read(ROOT / "pyproject.toml")["tool"]["poe"]
TASKS = POE["tasks"]


def normalized(command: str) -> str:
    """Drop `--fix` and `--check`, the only intended difference: the hooks rewrite, and the tasks only report."""
    return " ".join(word for word in command.split() if word not in ("--fix", "--check"))


def unhooked(config: dict[str, Any]) -> list[str]:
    """Return the tasks of `check` that no hook runs in full on every commit and every merge."""
    if not config.keys() <= FILE_SETTINGS:
        return list(TASKS["check"])
    # Without default_stages, prek makes a hook that names no stages eligible at every stage.
    default_stages = config.get("default_stages", STAGES)
    # A hook counts only if it runs the locked tool on every commit and every merge, whatever files they hold, and holds
    # no setting that could narrow the run. prek passes file names to the entry unless pass_filenames is written as false.
    hooked = {
        normalized(hook["entry"].removeprefix(LOCKED))
        for repo in config["repos"]
        for hook in repo["hooks"]
        if hook.keys() <= HOOK_SETTINGS
        and hook.get("language") == "system"
        and hook.get("entry", "").startswith(LOCKED)
        and hook.get("always_run")
        and hook.get("pass_filenames") is False
        and set(hook.get("stages", default_stages)) >= STAGES
    }
    return [name for name in TASKS["check"] if normalized(TASKS[name]) not in hooked]


def test_a_commit_runs_every_check() -> None:
    assert unhooked(read(ROOT / "prek.toml")) == []
    # A setting of poe itself, such as `env`, would reach the tasks and not the hooks.
    assert set(POE) == {"tasks"}


@pytest.mark.parametrize(
    ("setting", "value"),
    [
        pytest.param("args", ["--exit-zero"], id="args-added"),
        pytest.param("env", {"PYTEST_ADDOPTS": "--co"}, id="env-added"),
        pytest.param("language", "pygrep", id="language-pygrep"),
        pytest.param("pass_filenames", None, id="pass-filenames-removed"),
        pytest.param("always_run", None, id="always-run-removed"),
        pytest.param("stages", ["pre-commit"], id="merge-stage-removed"),
    ],
)
def test_a_hook_that_may_check_less_does_not_count(setting: str, value: object) -> None:
    config = read(ROOT / "prek.toml")
    # The change goes into every hook, so no check keeps a hook that counts. None stands for a setting that is removed.
    for repo in config["repos"]:
        for hook in repo["hooks"]:
            if value is None:
                hook.pop(setting, None)
            else:
                hook[setting] = value
    assert unhooked(config) == TASKS["check"]


def test_a_setting_for_every_hook_does_not_count() -> None:
    config = read(ROOT / "prek.toml")
    config["default_env"] = {"PYTEST_ADDOPTS": "--co"}
    assert unhooked(config) == TASKS["check"]


def test_setup_installs_the_hook_for_every_stage() -> None:
    # `prek install` installs the types listed here, whatever stages the hooks name. Without the key, pre-commit alone.
    installed = read(ROOT / "prek.toml").get("default_install_hook_types", ["pre-commit"])
    assert STAGES - set(installed) == set()
    # The exact step: `--hook-type` or `--skip` would install less.
    assert {"cmd": "prek install"} in TASKS["setup"]

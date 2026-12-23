---
phase: 01-workspace-and-guardrails
reviewed: 2026-12-23T06:02:23Z
depth: deep
files_reviewed: 5
files_reviewed_list:
  - tests/functional/test_hooks.py
  - DEVELOPMENT.md
  - knowledge/decisions/2026-12-23-commit-hooks.md
  - knowledge/decisions/2026-12-23-guardrail-self-checks.md
  - knowledge/log.md
findings:
  critical: 0
  warning: 4
  info: 4
  total: 8
  necessity: 0
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-23T06:02:23Z, at commit `541e0a3`
**Depth:** deep
**Files Reviewed:** 5
**Status:** issues_found

## Summary

This review covers plan 01-12: the stricter hook parity test, and the guide and draft records on refused merges. The
files they depend on (`prek.toml`, `pyproject.toml`, `conftest.py`, `test_workspace.py`, `test_dependencies.py`) were
read as well.

No finding is a BLOCKER. All five findings that the plan set out to close are closed as far as it promised. There are 5
new findings, and 3 earlier ones still hold in the reviewed files. The main result: the new way out of a refused merge
covers one of the ways Ruff and the tests leave files behind. In two other cases, following the guide exactly leaves a
checkout where the checks fail (WR-12, WR-13).

**Context7 was not used in this review.** No statement about prek, uv, Git, pytest, or pytest-socket was checked
against current documentation. Each rests on running the installed version in scratch clones: prek 0.6.1, uv 0.14.0,
Git 2.56.1, and pytest 9.2.0.

What held up under test:

- The 9 tests in `test_hooks.py` pass on the current files.
- `env` or `exclude` on a `[[repos]]` table is not on the test's list and gets past it, but prek ignores both keys with
  a warning. It is not a gap.
- The merge hook is installed in the main checkout, as `git hook list pre-merge-commit` shows. It is set in Git's
  configuration, so there is no file for it in `.git/hooks`.
- The strict knowledge validator and the attributes script report nothing.

The limits that the draft records already list as open are not repeated as findings. No necessity finding met the
evidence rule.

### Status of the previous findings

New findings continue the numbering, so that no earlier ID gets a second meaning.

| Finding | Status | Evidence |
| --- | --- | --- |
| WR-05 The hook parity test passes when a hook is weakened | **Fixed** | `args`, `env`, `language`, `default_env`, and a missing `pass_filenames` are refused. See WR-14 and IN-08 for what is left |
| WR-10 `git merge --abort` fails after Ruff rewrote a file | **Fixed** for files of the merge | The guide and the record name `git restore <file>`. See WR-12 for the other files |
| WR-11 An aborted merge leaves its dependencies installed | **Documented**, not controlled | As planned. The record calls it a residual risk that is not accepted |
| IN-06 The setup test does not look at `setup` | **Fixed** | The exact `prek install` step is required |
| IN-07 The guide leaves out `git am` | **Fixed** | `DEVELOPMENT.md:84` |
| WR-06, IN-01, IN-03 | Still hold | In `DEVELOPMENT.md`, below |
| WR-08 | Still holds | Its cause is outside this scope. WR-13 shows a new way to reach it |
| WR-02, WR-03, WR-04, WR-09, IN-02, IN-04, IN-05 | Not reviewed again | Outside this scope, and their files have not changed since the last report, `946d4e0`, which has the details |

## Narrative Findings (AI reviewer)

## Warnings

### WR-06: `uv run` updates a stale lockfile before `uv sync --locked` can refuse it

**Classification:** WARNING
**File:** `DEVELOPMENT.md:35,91,132`; `README.md:88,96`
**Issue:** Still holds, reproduced again. With one range changed in `pyproject.toml`, `uv lock --check` failed as it
should. Then `uv run poe --version` rewrote `uv.lock` without a message. So the documented `uv run poe setup` can never
fail at its `uv sync --locked` step, and `uv run poe check` can change `uv.lock` and report success.

**Fix:** Document `uv run --locked poe setup` and `uv run --locked poe check`. The previous review found that `--locked`
stops the command on the same stale lock.

### WR-12: The way out of a refused merge leaves Ruff's rewrites of other files behind

**Classification:** WARNING
**File:** `DEVELOPMENT.md:62-66`; `knowledge/decisions/2026-12-23-commit-hooks.md:52-54`
**Issue:** The new text covers only files that the merge itself changed (`MM`, `AM`, `RM`). The hooks run Ruff over the
whole tree, so a merge that changes Ruff's settings makes it rewrite files that the merge does not touch. An upgrade of
Ruff in `uv.lock` could do the same, which was not tried.

Reproduced with a branch that changes only `line-length` in `pyproject.toml`. `ruff format` refused the merge and
rewrote 8 other files. `git status --short` marked them ` M`, in one column, so the guide does not mention them.
`git merge --abort` succeeded and kept all 8, because to Git they are ordinary unstaged edits. After the documented
`uv sync --locked`, `uv run poe check` failed:

```text
8 files would be reformatted, 16 files already formatted
Error: Sequence aborted after failed subtask 'format'
```

The reader cannot tell these files from their own edits by status. When one of the 8 already had an unstaged edit, the
file ended up holding both that edit and Ruff's rewrite. `git restore .` is the obvious cleanup, and the guide rightly
warns against it.

**Fix:** Add the case to the guide, and one sentence to the draft record. For example:

```markdown
When the merge changes Ruff's settings or version, Ruff can also rewrite files that the merge does not touch. They show
as ` M`, and `git merge --abort` keeps them. Look at each with `git diff <file>`, and restore the ones that hold only
Ruff's changes. Commit or stash your own work before such a merge, so that everything left over is Ruff's.
```

### WR-13: After an aborted merge that adds a package, every commit fails

**Classification:** WARNING
**File:** `DEVELOPMENT.md:68-70`; cause at `tests/functional/test_workspace.py:17` and
`tests/functional/test_dependencies.py:18`
**Issue:** This is WR-08, reached by following the new recovery steps. The hooks import and test the new package during
the merge, which writes `__pycache__` directories under `packages/<name>/`. The abort removes the tracked files and
keeps the ignored ones. The tests count every directory under `packages/` as a package.

Reproduced with a branch that adds `kwatz-ingest-foo` and a failing test. The merge was refused, `git merge --abort` and
`uv sync --locked` both succeeded, and `git status` showed nothing. The next commit, a one-line change to `TODO.md`,
was refused with four failed tests, such as
`test_dependencies.py::test_package_imports_only_what_it_declares[kwatz-ingest-foo]`. The guide does not mention it, and
the errors name a package that is no longer in the repository.

**Fix:** Fix the cause, in both test files. With this change, the tests under `tests/` passed with the leftover directory
still in place:

```python
PACKAGES = sorted(path.parent.name for path in (ROOT / "packages").glob("*/pyproject.toml"))
```

Until then, have the guide say to remove the leftover directory with `git clean -fdX packages/<name>`. A dry run
(`-n`) listed the directory.

### WR-14: A check can be dropped from `uv run poe check` and no test notices

**Classification:** WARNING
**File:** `tests/functional/test_hooks.py:47-72,95,101`; `knowledge/decisions/2026-12-23-guardrail-self-checks.md:28-32`
**Issue:** `unhooked` starts from `TASKS["check"]` and looks for a hook for each entry. It never looks the other way.
With `"test"` removed from `check` in `pyproject.toml`, all 9 tests passed, while the `pytest` hook was still there. With
`check = []` all 9 passed too, because the seven cases for weakened hooks then compare an empty list with an empty
list.

The [check command](../../../knowledge/decisions/2026-12-22-check-command.md) record makes `uv run poe check` the one
command for all five checks. It is also the fallback the guide names for commits that ran no hook
(`DEVELOPMENT.md:88`). The module lists what the comparison cannot see, and this is not on the list.

**Fix:** Compare both ways. This was tried: it passes on the current files, and both edits above then fail
`test_a_commit_runs_every_check`.

```python
def hooked(config: dict[str, Any]) -> set[str]:
    """Return the commands that a hook runs in full on every commit and every merge."""
    if not config.keys() <= FILE_SETTINGS:
        return set()
    default_stages = config.get("default_stages", STAGES)
    return {...}  # the set that unhooked builds today


def unhooked(config: dict[str, Any]) -> list[str]:
    """Return the tasks of `check` that no hook runs in full on every commit and every merge."""
    commands = hooked(config)
    return [name for name in TASKS["check"] if normalized(TASKS[name]) not in commands]


def test_a_commit_runs_every_check() -> None:
    config = read(ROOT / "prek.toml")
    assert unhooked(config) == []
    # The other way round: a check that only the hooks run has been dropped from the command.
    assert hooked(config) == {normalized(TASKS[name]) for name in TASKS["check"]}
```

A check removed from both lists at once would still pass. Add that to the module's list of what it cannot see.

## Info

### IN-01: The guide does not say that a Unix socket is refused inside a test

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:141-146`
**Issue:** Still holds. The guide says the guards do not cover "every use of a Unix socket", which reads as if Unix
sockets get through. `connect` on one inside a test still fails, with
`A test tried to use socket.socket.connect() with host "None"`.
**Fix:** Say that `connect` on a Unix socket is refused inside a test.

### IN-03: `DEVELOPMENT.md` says `.reference/local/` is empty, and it is not

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:198`
**Issue:** Still holds. Git tracks `.reference/local/.agents/skills/python-timestamps/SKILL.md`.
**Fix:** Name the `python-timestamps` skill there instead of saying that the directory is empty.

### IN-08: Two conditions of the parity test have no case

**Classification:** WARNING (Info tier)
**File:** `tests/functional/test_hooks.py:61-63,75-85`
**Issue:** The cases exist so that a condition cannot be lost unnoticed. Two losses still pass all 9 tests:

- the condition that `entry` starts with `uv run --no-sync`, without which a tool from `PATH` counts
- `pass_filenames` compared with `False`, weakened to "is written out", so that `pass_filenames = true` counts

The conditions themselves are correct today.
**Fix:** Add two cases. This was tried: both pass now, and each fails when its condition is weakened as above.

```python
pytest.param("entry", "pytest", id="entry-not-locked"),
pytest.param("pass_filenames", True, id="pass-filenames-on"),
```

### IN-09: The guide does not say which name to restore for a renamed file

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:63-64`
**Issue:** For `RM`, `git status --short` prints two names, `RM old.py -> new.py`. The guide says to run
`git restore <file>` "by name". With the first name, Git answers
`error: pathspec 'scripts/skill-drift.py' did not match any file(s) known to git`.
**Fix:** Add "for `RM`, use the name after the arrow".

---

_Reviewed: 2026-12-23T06:02:23Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

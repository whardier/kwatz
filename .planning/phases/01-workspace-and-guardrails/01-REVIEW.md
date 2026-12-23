---
phase: 01-workspace-and-guardrails
reviewed: 2026-12-23T07:37:41Z
depth: deep
files_reviewed: 7
files_reviewed_list:
  - DEVELOPMENT.md
  - knowledge/decisions/2026-12-23-commit-hooks.md
  - knowledge/decisions/2026-12-23-guardrail-self-checks.md
  - knowledge/log.md
  - tests/functional/test_dependencies.py
  - tests/functional/test_hooks.py
  - tests/functional/test_workspace.py
findings:
  critical: 0
  warning: 3
  info: 3
  total: 6
  necessity: 0
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-23T07:37:41Z, at commit `d12d89d`
**Depth:** deep
**Files Reviewed:** 7
**Status:** issues_found

## Summary

This review covers plan 01-13: the two-way hook parity test, the new way of counting packages, and the guide and draft
records on refused merges. The files they depend on (`prek.toml`, `pyproject.toml`, `conftest.py`, `README.md`,
`test_contracts.py`, `test_guards.py`) were read as well.

No finding is a BLOCKER. All six findings that the plan set out to close are closed. There are 3 new findings, and 3
earlier ones still hold in the reviewed files. The two new warnings are both in the plan's own tests:

- The parity test still passes when `uv run poe check` stops reporting format errors and repairs them instead (WR-15).
- The new test for dot directories refuses every commit over a tool's ignored cache, the kind of block that WR-13 was
  about (WR-16).

Every behavior reported here was reproduced in throwaway clones, with prek 0.6.1, uv 0.14.0, Git 2.56.1, and Ruff
0.17.8. Nothing was installed or set up in the reviewed checkout.

**Context7 was used**, for prek (`/j178/prek`), uv (`/astral-sh/uv`), and Git (`/git/htmldocs`). It confirmed the
defaults of `default_stages` and `always_run`, that every directory matching a workspace member glob needs a
`pyproject.toml`, and how `git stash -u` and `git stash pop` behave. The answers did not cover two statements in the
reviewed files: that prek passes file names unless `pass_filenames` is false, and that uv passes over a directory whose
name begins with a dot. Neither was checked against documentation.

What held up under test:

- `uv run poe check` passes in a fresh clone, with 85 tests.
- The guide's way out of a refused merge works as written, for `AM`, `RM`, and ` M` files, with the reader's own edit in
  a file that Ruff also rewrote.
- The `git stash -u` advice works too. The own edit and an untracked file came back unchanged. A linked worktree inside
  the checkout was left alone.
- When Ruff's changes collide with an unstaged edit, prek takes back the hook's changes and keeps the edit.
- The strict knowledge validator and the attributes script report nothing.

The limits that the draft records already list as open are not repeated as findings. No necessity finding met the
evidence rule.

### Status of the previous findings

New findings continue the numbering, so that no earlier ID gets a second meaning.

| Finding | Status | Evidence |
| --- | --- | --- |
| WR-12 The way out of a refused merge leaves Ruff's rewrites of other files behind | **Closed** as documentation | `DEVELOPMENT.md:69-79`, followed step by step. The risk itself stays open in the draft record, not accepted by the project owner |
| WR-13 After an aborted merge that adds a package, every commit fails | **Closed** | Reproduced again: the leftover directory was there after the abort, and the next commit went in. See WR-16 for another way to the same block |
| WR-14 A check can be dropped from `uv run poe check` and no test notices | **Closed** | `test` dropped, and `check = []`, each fail two tests. See WR-15 for a check that is weakened and not dropped |
| WR-08 A leftover package directory makes every commit fail | **Closed** | Same fix as WR-13 |
| IN-08 Two conditions of the parity test have no case | **Closed** | Each new case fails when its condition is weakened |
| IN-09 The guide does not say which name to restore for a renamed file | **Closed** | `DEVELOPMENT.md:66-67` |
| WR-05, WR-10, IN-06, IN-07 | **Closed** by the previous review | Nothing in this diff reopens them |
| WR-01, WR-07 | **Closed** by the review at `946d4e0` | Not tested again |
| WR-11 An aborted merge leaves its dependencies installed | Documented, not controlled | Unchanged. The draft record calls it a residual risk that is not accepted |
| WR-06, IN-01, IN-03 | Still hold | In `DEVELOPMENT.md`, below |
| WR-02, WR-03, WR-04, WR-09, IN-02, IN-04, IN-05 | Not reviewed again | Outside this scope. The review at `946d4e0` has the details |

## Narrative Findings (AI reviewer)

## Warnings

### WR-06: `uv run` updates a stale lockfile before `uv sync --locked` can refuse it

**Classification:** WARNING
**File:** `DEVELOPMENT.md:35,104,145`; `README.md:88,96`
**Issue:** Still holds, reproduced again. With one range changed in `pyproject.toml`, `uv lock --check` failed as it
should. Then `uv run poe --version` succeeded and rewrote `uv.lock`. So the documented `uv run poe setup` can never fail
at its `uv sync --locked` step, and `uv run poe check` can change `uv.lock` and report success.

**Fix:** Document `uv run --locked poe setup` and `uv run --locked poe check`. On the same stale lock, `uv run --locked`
stopped with an error and left `uv.lock` alone.

### WR-15: The parity test passes when `uv run poe check` repairs files instead of reporting them

**Classification:** WARNING
**File:** `tests/functional/test_hooks.py:44-46,72`; `knowledge/decisions/2026-12-23-guardrail-self-checks.md:29-30`
**Issue:** `normalized` drops `--fix` and `--check` from both sides. Its docstring says "the hooks rewrite, and the tasks
only report", but nothing tests that. Two one-word edits to `pyproject.toml` pass every test in `test_hooks.py` and
`test_workspace.py`:

- `format = "ruff format ."`
- `lint = "ruff check --fix ."`

With the first edit and a badly formatted tracked file, `uv run poe check` printed `1 file reformatted`, exited 0, and
left the file changed. The format check can then never fail. The guide says of this command that it "reports and changes
nothing" (`DEVELOPMENT.md:40`), and names `uv run poe check` as what finds the commits that ran no hook
(`DEVELOPMENT.md:101-102`). Neither the module's list of what it cannot see nor the draft record mentions this. The
record does say that the two flags are left out of the comparison.

**Fix:** Translate the hook's command and compare the task's command exactly. This was tried: all 12 tests pass on the
current files, both edits then fail two tests, and Ruff and ty accept it.

```python
def reported(command: str) -> str:
    """Return the command that reports what a hook's command rewrites, which is the one its task has to run."""
    return {"ruff check --fix .": "ruff check .", "ruff format .": "ruff format --check ."}.get(command, command)
```

In `hooked`, use `reported(hook["entry"].removeprefix(LOCKED))`. In `unmatched`, use
`{TASKS[name] for name in check}`, and in `test_a_check_dropped_from_the_command_is_noticed`, `{TASKS[dropped]}`. Then
correct the sentence in the draft record.

### WR-16: A tool's ignored cache directory under `packages/` makes every commit fail

**Classification:** WARNING
**File:** `tests/functional/test_workspace.py:52-54`
**Issue:** `test_no_directory_is_hidden_from_uv` refuses every directory under `packages/` whose name begins with a dot,
including those that Git ignores. Tools create such directories when they run from `packages/`:

- pytest with a Hypothesis test left `packages/.hypothesis/`. Hypothesis is a locked dev dependency. No test uses it yet.
- `ruff check --isolated .` left `packages/.ruff_cache/`.

With `packages/.ruff_cache/` in place, `git status` showed nothing, and a commit that only changed `TODO.md` was refused
by this test. This is the block that WR-13 described: a leftover that Git hides, and a refusal unrelated to the commit.
The test is meant for code that nothing else would notice, and an ignored cache is not that.

**Fix:** Ask Git instead of the file system. This was tried: with an ignored `packages/.hypothesis/` the commit goes in,
and `packages/.stray/stray.py` is still refused, untracked and staged alike.

```python
def test_no_directory_is_hidden_from_uv() -> None:
    # Git's own view, so a tool's ignored cache such as `.hypothesis/` does not count.
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", ":(glob)packages/.*/**"]
    found = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
    assert found.stdout == ""
```

It needs `import subprocess`.

## Info

### IN-01: The guide does not say that a Unix socket is refused inside a test

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:154-159`
**Issue:** Still holds, reproduced again. The guide says the guards do not cover "every use of a Unix socket", which reads
as if Unix sockets get through. `connect` on one inside a test still fails, with
`A test tried to use socket.socket.connect() with host "None"`.
**Fix:** Say that `connect` on a Unix socket is refused inside a test.

### IN-03: `DEVELOPMENT.md` says `.reference/local/` is empty, and it is not

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:211`
**Issue:** Still holds. Git tracks `.reference/local/.agents/skills/python-timestamps/SKILL.md`.
**Fix:** Name the `python-timestamps` skill there instead of saying that the directory is empty.

### IN-10: The draft record leaves out what counts as a package and the rule on dot directories

**Classification:** WARNING (Info tier)
**File:** `knowledge/decisions/2026-12-23-guardrail-self-checks.md:34-36`
**Issue:** The record lists what the tests require. Plan 01-13 changed two such rules without recording them. A package is
now a directory with a `pyproject.toml`, where every directory counted before, and finding the others is left to uv. A
directory under `packages/` whose name begins with a dot now fails a test. Someone whose commit is refused for the second
reason finds it in a code comment only.
**Fix:** Add both rules to the bullet on the package lists, with the reason that the test comments already give. If WR-16
is fixed first, describe the rule as fixed.

---

_Reviewed: 2026-12-23T07:37:41Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

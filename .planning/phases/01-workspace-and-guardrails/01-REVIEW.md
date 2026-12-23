---
phase: 01-workspace-and-guardrails
reviewed: 2026-12-23T01:35:00Z
depth: deep
files_reviewed: 36
files_reviewed_list:
  - .python-version
  - DEVELOPMENT.md
  - README.md
  - conftest.py
  - packages/kwatz-cli/pyproject.toml
  - packages/kwatz-cli/src/kwatz_cli/__init__.py
  - packages/kwatz-cli/tests/unit/test_package.py
  - packages/kwatz-core/pyproject.toml
  - packages/kwatz-core/src/kwatz_core/__init__.py
  - packages/kwatz-core/src/kwatz_core/domain/__init__.py
  - packages/kwatz-core/src/kwatz_core/use_cases/__init__.py
  - packages/kwatz-core/tests/unit/test_package.py
  - packages/kwatz-ingest-confluence-cloud/pyproject.toml
  - packages/kwatz-ingest-confluence-cloud/src/kwatz_ingest_confluence_cloud/__init__.py
  - packages/kwatz-ingest-confluence-cloud/tests/unit/test_package.py
  - packages/kwatz-ingest-github/pyproject.toml
  - packages/kwatz-ingest-github/src/kwatz_ingest_github/__init__.py
  - packages/kwatz-ingest-github/tests/unit/test_package.py
  - packages/kwatz-ingest-jira-cloud/pyproject.toml
  - packages/kwatz-ingest-jira-cloud/src/kwatz_ingest_jira_cloud/__init__.py
  - packages/kwatz-ingest-jira-cloud/tests/unit/test_package.py
  - packages/kwatz-server/pyproject.toml
  - packages/kwatz-server/src/kwatz_server/__init__.py
  - packages/kwatz-server/tests/unit/test_package.py
  - packages/kwatz-storage-filesystem/pyproject.toml
  - packages/kwatz-storage-filesystem/src/kwatz_storage_filesystem/__init__.py
  - packages/kwatz-storage-filesystem/tests/unit/test_package.py
  - prek.toml
  - pyproject.toml
  - scripts/check-knowledge-attributes.py
  - scripts/skill-drift.py
  - tests/functional/test_contracts.py
  - tests/functional/test_dependencies.py
  - tests/functional/test_guards.py
  - tests/functional/test_hooks.py
  - tests/functional/test_workspace.py
findings:
  critical: 0
  warning: 9
  info: 4
  total: 13
  necessity: 0
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-23T01:35:00Z
**Depth:** deep
**Files Reviewed:** 36
**Status:** issues_found

## Summary

The phase delivers configuration, two scripts, and self-checking tests. The packages hold only docstrings. No finding
is a BLOCKER: there is no runtime code, no secret, and no injection path.

Nearly every WARNING is of one kind: a guardrail that reports success while the thing it guards is not covered. That is
the failure this phase set out to prevent.

Each finding was reproduced in a scratch clone, unless it says otherwise. The proposed fixes for WR-01, WR-03, WR-04,
WR-05, and WR-06 were tried there too. For WR-01 that means the configuration validated and the hooks ran at the new
stage; the hook was not installed.

What held up under test:

- All 58 tests, `poe check`, and `prek run --all-files` pass in a fresh clone.
- Typeguard instruments a real function in `kwatz_core`, doctests import the canonical module, and coverage counts it.
- Tags on two packages set only those two versions. Wheels carry `py.typed` and the declared ranges.
- The "Adding a package" steps in `DEVELOPMENT.md` work, and the workspace tests catch the lists that are left out.

The four limits the orchestrator listed as known are not repeated. No necessity finding met the evidence rule.

## Narrative Findings (AI reviewer)

## Warnings

### WR-01: Merge commits reach `main` with no check run

**Classification:** WARNING
**File:** `prek.toml:11`; claims at `README.md:99-100` and `DEVELOPMENT.md:49`
**Issue:** `default_stages = ["pre-commit"]` limits every hook to Git's `pre-commit` hook. Git does not run that hook
for a merge that completes without conflict; it runs `pre-merge-commit`. In a scratch repository, a `pre-commit` hook
ran on `git commit` and did not run on `git merge --no-ff` or `git cherry-pick`.

This is the project's normal path, not a corner case. The history has eight `chore: merge executor worktree` commits,
work goes straight to `main`, and there is no CI. Two branches that each pass can merge into a tree that fails, and
nothing reports it until a later commit. The accepted risk T-01-17 covers `--no-verify` only. The README's "A commit
runs the same checks" is not true of these commits.

**Fix:** Run the hooks for merges too, then run setup again in existing clones so the second hook is installed:

```toml
default_install_hook_types = ["pre-commit", "pre-merge-commit"]
default_stages = ["pre-commit", "pre-merge-commit"]
```

Cherry-picks and rebases stay uncovered until CI exists. Say so in `DEVELOPMENT.md`.

### WR-02: The knowledge hook runs whatever `python3` is on `PATH`

**Classification:** WARNING
**File:** `prek.toml:45`; `scripts/check-knowledge-attributes.py:26`; `README.md:77-81`
**Issue:** The hook entry is `python3 scripts/check-knowledge-attributes.py`. The header at `prek.toml:6` says the
Python hooks run from the locked environment, and this one does not. Three results:

- The README lists only Git, Git LFS, and uv as prerequisites, and says uv downloads Python. With no `python3` on
  `PATH`, the hook stops the commit with `No such file or directory`.
- With Python 3.9, the script stops at line 26: `TypeError: unsupported operand type(s) for |`.
- Ruff formats `scripts/` for `py314`. It rewrites `except (ValueError, TypeError):` to
  `except ValueError, TypeError:`, which is a `SyntaxError` on Python 3.12. The first such handler added to a script
  breaks the hook on any older system Python, and the hook's own formatter is what breaks it.

**Fix:**

```toml
entry = "uv run --no-sync python scripts/check-knowledge-attributes.py"
```

`scripts/skill-drift.py` has the same exposure through its shebang and its use of Ruff. Either run it through `uv run`,
or give `scripts/` its own older target with Ruff's `per-file-target-version`.

### WR-03: A decision record with a wrong or missing `type` skips every check

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:111-119`
**Issue:** Both checks depend on `type` being exactly `Decision`. A dated file in `knowledge/decisions/` with
`type: decision`, `type: Decision Record`, or no `type`, and with no `x-adr-status`, gives exit 0. The file is not
checked against the index either. The strict OKF validator also accepts `type: Decision Record` with no errors or
warnings, so nothing catches it. This defeats the rule that every decision states its ADR status, which the script
exists to enforce.

**Fix:** Take the expected type from the directory:

```python
if path.parent == DECISIONS and path.name != "index.md" and meta.get("type") != "Decision":
    problems.append(f"{path}: type is {meta.get('type')!r}; a decision record needs 'Decision'")
```

### WR-04: Frontmatter is cut at the first `---` found anywhere, including inside a value

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:57-62`
**Issue:** `text.split("---", 2)` does not require the delimiter to be on its own line. It fails both ways:

- **Valid file refused.** `description: "a --- b"` above `x-adr-status: adopted` reports that `x-adr-status` is
  required. The OKF validator accepts the same file.
- **Invalid file accepted.** With `x-adr-status: adopted`, then `title: Foo --- bar`, then `status: draft` and a
  `superseded_by`, the script exits 0. The two contradictory lines are never read.

`scripts/skill-drift.py:36` already anchors its delimiters correctly.

**Fix:**

```python
FRONTMATTER_RE = re.compile(r"---[ \t]*\n(.*?)^---[ \t]*$", re.DOTALL | re.MULTILINE)

match = FRONTMATTER_RE.match(text)
if match is None:
    return None
return {key: value.strip("\"'") for key, value in KEY_RE.findall(match[1])}
```

### WR-05: The hook parity test passes when a hook is weakened or never runs on a commit

**Classification:** WARNING
**File:** `tests/functional/test_hooks.py:24-40`
**Issue:** `tool_of` compares only the tool name, and the test ignores `stages`. The comment at line 32 says a hook
counts only if it "runs on every commit". With both of these edits to `prek.toml`, the test still passed:

- `pytest` narrowed to `uv run --no-sync pytest packages/kwatz-core`.
- `ty` changed to `stages = ["manual"]` with `--exit-zero`. `prek run` then left `ty` out completely.

**Fix:** Compare whole commands apart from the one intended difference, and check the stage:

```python
def normalized(command: str) -> str:
    """Drop the flags that differ on purpose: the hooks fix, and the tasks only report."""
    return " ".join(word for word in command.split() if word not in ("--fix", "--check"))

config = read(ROOT / "prek.toml")
default_stages = config.get("default_stages", ["pre-commit"])
hooked = {
    normalized(hook["entry"].removeprefix(LOCKED))
    for repo in config["repos"]
    for hook in repo["hooks"]
    if hook.get("entry", "").startswith(LOCKED)
    and hook.get("always_run")
    and "pre-commit" in hook.get("stages", default_stages)
}
missing = [name for name in tasks["check"] if normalized(tasks[name]) not in hooked]
```

This passes on the current files and reports `types` and `test` for the edits above.

### WR-06: `uv run` updates a stale lockfile before `uv sync --locked` can refuse it

**Classification:** WARNING
**File:** `README.md:88,96`; `pyproject.toml:176-191`
**Issue:** The documented command is `uv run poe setup`, and its first step is `uv sync --locked`. A plain `uv run`
locks and syncs first. After changing one range in `pyproject.toml`, `uv lock --check` failed as it should. Then
`uv run poe --version` rewrote `uv.lock` without a message, and `uv sync --locked` passed. So `--locked` in `setup` can
never fail when it is run as documented, and new versions can be resolved and installed on a new clone. The threat
register relies on "installs use `--locked`" for T-01-01 and T-01-SC, both rated high.

`uv run poe check` has the same effect: it changes `uv.lock` and reports success. The commit hook catches a stale lock
only when the commit holds a `pyproject.toml` or `uv.lock`.

**Fix:** Document `uv run --locked poe setup` and `uv run --locked poe check`. With `--locked`, the same stale lock
stopped the command with exit 1.

### WR-07: The settings guard misses lowercase names and wider fixtures

**Classification:** WARNING
**File:** `conftest.py:16-22`
**Issue:** The guard is there so that no test acts with a developer's settings or credentials (T-01-06). Two gaps were
reproduced:

- **Case.** `startswith("KWATZ_")` leaves `kwatz_token` in place. The project's `python-configuration` skill plans
  pydantic-settings with `env_prefix="KWATZ_"` and notes that names are matched without regard to case, so that
  variable would be read.
- **Timing.** The fixture has function scope. A module-scoped fixture ran first and saw `KWATZ_B`. A session or module
  fixture that builds the real composition root is the likely shape of the functional tests to come.

No settings class exists yet, so nothing leaks today. The planned class also sets `env_file=".env"`, which removing
environment variables does not cover. That part comes from reading the skill and was not run.

**Fix:** Also remove the variables once, before any fixture or test module loads, and ignore case:

```python
def is_ambient(name: str) -> bool:
    """Say whether a variable is one of the developer's own settings."""
    return name.upper().startswith(AMBIENT_PREFIXES)


def pytest_configure() -> None:
    """Remove the developer's own settings before any fixture or test module loads."""
    for name in list(os.environ):
        if is_ambient(name):
            del os.environ[name]
```

Use `is_ambient` in the fixture and in `test_no_ambient_settings`, and plant a lowercase variable in the canary test.
Turn off `env_file` for tests in the change that adds the settings class.

### WR-08: A leftover package directory makes every commit fail

**Classification:** WARNING
**File:** `tests/functional/test_workspace.py:17`; `tests/functional/test_dependencies.py:18`
**Issue:** `PACKAGES` takes every directory under `packages/`. Git does not remove ignored files, so switching from a
branch that adds a package, or pulling a rename, leaves `packages/<old>/` holding only `__pycache__`. `git status`
shows nothing and `uv lock --check` passes. One such directory fails four tests, with errors that do
not name the cause. The hooks run the tests on every commit, so all commits are refused. This happened by itself during
the review, after a trial package was removed with `git clean -fd`.

**Fix:** Count a directory as a package only when it has project metadata, in both files:

```python
PACKAGES = sorted(path.parent.name for path in (ROOT / "packages").glob("*/pyproject.toml"))
```

### WR-09: `skill-drift.py` passes an active skill that records no source

**Classification:** WARNING
**File:** `scripts/skill-drift.py:113-136`
**Issue:** When `sources_of` returns an empty list, the loop body does not run and the skill is not mentioned. The
`unused` check notices only when no other skill uses the same reference. Four references are shared by several skills.
After removing the `sources` block from `python-opentelemetry`, the script exited 0 and left the skill out of its
output, because `opentelemetry-collector` uses the same reference. Later upstream changes to that reference would never
mark the skill as stale. The script's header and `DEVELOPMENT.md:159` both say each active skill records its source.

**Fix:**

```python
entries = sources_of(skill_md)
if not entries:
    rows.append(f"{'NO-SOURCE':8} {name}: records no source")
    stale.append(name)
for entry in entries:
```

## Info

### IN-01: The network guard also blocks `localhost` by name and Unix sockets

**Classification:** WARNING (Info tier)
**File:** `pyproject.toml:69`; `DEVELOPMENT.md:105-106`
**Issue:** The guide says a `socket.connect` to any host but the local one fails. `connect(("localhost", port))` and a
Unix socket connection both fail too, because only the two literal addresses are allowed. `socket.create_connection`
with an address works. This will surprise whoever writes the first test against a local service.
**Fix:** Say in `DEVELOPMENT.md` that only `127.0.0.1` and `::1` are allowed, by address. Add `--allow-unix-socket`
when a test needs it.

### IN-02: An index line for a decision that no longer exists is not reported

**Classification:** WARNING (Info tier)
**File:** `scripts/check-knowledge-attributes.py:99-103`
**Issue:** The check goes from file to index only. After deleting a record and leaving its index line, both this script
and the strict OKF validator pass. A renamed record can leave its old line behind.
**Fix:** In `main`, collect the `](YYYY-MM-DD-*.md)` targets from the index and report any that is not a file.

### IN-03: `DEVELOPMENT.md` says `.reference/local/` is empty, and it is not

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:158`
**Issue:** Git tracks `.reference/local/.agents/skills/python-timestamps/SKILL.md`, and the active `python-timestamps`
skill names it as its source. That entry has no hash, so `skill-drift.py` lists it as `untracked` and never checks it.
**Fix:** Correct the sentence, and say that skills built from local references are not checked for drift.

### IN-04: `skill-drift.py` depends on the current directory and leaves cleanup to the garbage collector

**Classification:** WARNING (Info tier)
**File:** `scripts/skill-drift.py:93,100`
**Issue:** The root comes from `git rev-parse` in the caller's directory. Run from outside the repository, the script
ends in a `CalledProcessError` traceback; run from another repository, it would look at that one. `TemporaryDirectory()`
is used without `with`, so it is removed only by implicit cleanup.
**Fix:** Use `root = Path(__file__).resolve().parents[1]`, and wrap the work in
`with tempfile.TemporaryDirectory() as workdir:`.

---

_Reviewed: 2026-12-23T01:35:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

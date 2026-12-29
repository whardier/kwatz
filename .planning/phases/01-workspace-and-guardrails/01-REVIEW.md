---
phase: 01-workspace-and-guardrails
reviewed: 2026-12-29T22:50:03Z
depth: deep
files_reviewed: 13
files_reviewed_list:
  - CLAUDE.md
  - DEVELOPMENT.md
  - TODO.md
  - conftest.py
  - packages/kwatz-ingest-confluence-cloud/pyproject.toml
  - prek.toml
  - pyproject.toml
  - scripts/check-knowledge-attributes.py
  - tests/functional/test_contracts.py
  - tests/functional/test_dependencies.py
  - tests/functional/test_guards.py
  - tests/functional/test_hooks.py
  - tests/functional/test_workspace.py
findings:
  critical: 0
  warning: 7
  info: 5
  total: 12
  necessity: 0
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-29T22:50:03Z, at commit `cb4d868`
**Depth:** deep
**Files Reviewed:** 13
**Status:** issues_found

## Summary

This review covers what changed since `8f0ff9e`: the removal of the socket guards and of the httpx ban, the wrapped index
entries in the knowledge checker, and the rewritten guides. The other package files, the README, the testing skill, and
the knowledge index were read as well.

No finding is a BLOCKER. There are 12 findings: 5 are new, and 7 are earlier ones that nobody fixed.

- **New in this diff:** the knowledge checker now refuses a correct index when a heading or a paragraph follows an entry
  (WR-17). Four Info findings are about the guides.
- **Still open from earlier reviews:** WR-18 to WR-23 and IN-11. Each names its earlier ID. Numbers continue from the
  seed, so no earlier ID is reused.

**The socket guard removal is clean in the code.** No import, option, dependency, lockfile entry, or test of it is left
in the reviewed files. One thing went missing with it: the guide's note on `tests/conftest.py`, which also applied to the
settings guard (IN-12).

Every behavior reported as reproduced was run in a throwaway clone with uv 0.14.0, Git 2.56.1, Python 3.14.4, and the
locked tools. Nothing was changed in the reviewed checkout. In that clone:

- `uv run poe check` passes, with 71 tests, and `prek run --all-files` passes.
- Removing either half of the settings guard, or the typeguard setting, fails a test in `test_guards.py`.

**Context7 was used** for uv (`/astral-sh/uv`) and pytest (`/pytest-dev/pytest`). It confirmed that `uv run --locked`
stops on a stale lockfile, and that pytest loads the initial `conftest.py` files at startup.

No necessity finding met the evidence rule.

### Earlier findings that are closed or were not reviewed

- **Closed by the removal of the guards:** IN-01 and IN-05.
- **Closed because the draft record was deleted:** IN-10.
- **Closed in `DEVELOPMENT.md:262`:** IN-03. `.reference/local/README.md` still says "There are no skills here yet". That
  file is outside this scope.
- **Unchanged:** WR-11, which `DEVELOPMENT.md:124-126` and `TODO.md:19-23` describe as a risk that nobody has accepted.
- **Not reviewed, outside this scope:** WR-09 and IN-04, both in `scripts/skill-drift.py`.

## Narrative Findings (AI reviewer)

## Warnings

### WR-17: The knowledge checker refuses a correct index when text follows an entry

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:99-105`
**Issue:** New in this diff. The index is now split only where a line starts with `* ` or `- `. Everything up to the next
bullet therefore counts as part of the entry, including a heading or a paragraph. The entry then no longer ends with its
ADR status.

Reproduced by adding a `## Deprecated` heading and a list after the last entry:

```text
knowledge/decisions/2026-12-29-no-socket-guards.md: its index line must end with **ADR status: adopted.**
```

The line does end that way, so the message misleads, and the commit is refused. The version at `8f0ff9e` accepted the same
addition to its own index. Grouping the index under headings, such as adopted and deprecated, breaks it at every group.

The lookup on line 101 has a related flaw, which is older. It takes the first entry that contains a link to the file, not
the entry for the file. When an earlier entry cites a later record, the check reads the wrong entry. This was reproduced
too, by citing the no-authentication record in the first entry.

**Fix:** Take only the bullet and its indented lines, and match the link that opens the entry. This was tried: both cases
pass, and so does the current index.

```python
# An index entry is one list item: its first line and the indented lines after it.
entries = [" ".join(entry.split()) for entry in re.findall(r"^[*-] .*(?:\n[ \t]+\S.*)*", index, re.MULTILINE)]
own_link = re.compile(rf"[*-] \[[^\]]*\]\({re.escape(path.name)}\)")
line = next((entry for entry in entries if own_link.match(entry)), None)
```

### WR-18: The knowledge hook runs whatever `python3` is on `PATH` (earlier WR-02)

**Classification:** WARNING
**File:** `prek.toml:47`; `scripts/check-knowledge-attributes.py:26`
**Issue:** The header at `prek.toml:7` says the Python hooks run from the locked environment. This one runs `python3` from
`PATH`.

- The README lists Git, Git LFS, and uv as prerequisites, and says uv downloads Python. With no `python3` on `PATH`, prek
  stopped with `No such file or directory` and exit 2 (reproduced).
- Ruff formats `scripts/` for Python 3.14. It rewrote `except (ValueError, TypeError):` to
  `except ValueError, TypeError:`, which is a `SyntaxError` on Python 3.12 (reproduced). The first such handler in this
  script breaks the hook for anyone with an older system Python.

**Fix:** This was tried, and the hook passes with no `python3` on `PATH`.

```toml
entry = "uv run --no-sync python scripts/check-knowledge-attributes.py"
```

### WR-19: A decision record with a wrong or missing `type` skips every check (earlier WR-03)

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:113-121`
**Issue:** Every rule for decisions depends on `type` being exactly `Decision`. A dated file in `knowledge/decisions/` with
`type: Decision Record`, or with no `type`, and with no `x-adr-status` and no index line, gives exit 0 (both reproduced).
`CLAUDE.md` says every decision file states its ADR status and never leaves it out. The script exists to enforce that.

**Fix:** Take the expected type from the directory, in `main` before `check_attributes`. This was tried.

```python
if path.parent == DECISIONS and path.name != "index.md" and meta.get("type") != "Decision":
    problems.append(f"{path}: type is {meta.get('type')!r}; a decision record needs 'Decision'")
```

### WR-20: Frontmatter is cut at the first `---` found anywhere, also inside a value (earlier WR-04)

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:57-62`
**Issue:** `text.split("---", 2)` does not require the delimiter to stand on its own line. It fails both ways, and both were
reproduced:

- **A valid record is refused.** With `title: No --- socket guards in tests`, the script reports that `x-adr-status` is
  required, although it is there.
- **A contradictory record is accepted.** With `x-adr-status: adopted`, then a value that holds `---`, then
  `status: draft` and a `superseded_by`, the script exits 0. It never reads the last two lines.

**Fix:** This was tried, and both cases then give the right result.

```python
FRONTMATTER_RE = re.compile(r"---[ \t]*\n(.*?)^---[ \t]*$", re.DOTALL | re.MULTILINE)

match = FRONTMATTER_RE.match(text)
if match is None:
    return None
return {key: value.strip("\"'") for key, value in KEY_RE.findall(match[1])}
```

### WR-21: `uv run` updates a stale lockfile before anything can refuse it (earlier WR-06)

**Classification:** WARNING
**File:** `DEVELOPMENT.md:46-54,144-147,189`; `pyproject.toml:159-160`; `README.md` (Contributing)
**Issue:** With one range changed in `pyproject.toml`, `uv lock --check` failed as it should. Then `uv run poe --version`
succeeded and rewrote `uv.lock` (reproduced). Two documented commands are affected:

- `uv run poe setup` starts with `uv sync --locked`. That step cannot fail on a stale lockfile, because `uv run` has
  already updated it.
- `uv run poe check` can change `uv.lock` and report success. The guide names this command as what finds the changes that
  ran no hook.

**Fix:** Document `uv run --locked poe setup` and `uv run --locked poe check`. On the same stale lockfile,
`uv run --locked` stopped with an error and left `uv.lock` alone.

### WR-22: The parity test passes when `uv run poe check` repairs files instead of reporting them (earlier WR-15)

**Classification:** WARNING
**File:** `tests/functional/test_hooks.py:44-46,59,73,85`
**Issue:** `normalized` drops `--fix` and `--check` from both sides. With `format = "ruff format ."` and
`lint = "ruff check --fix ."` in `pyproject.toml`, all 22 tests in `test_hooks.py` and `test_workspace.py` pass
(reproduced). `uv run poe check` would then rewrite files and could no longer fail on formatting, while
`DEVELOPMENT.md:51` says it "reports and changes nothing". The module's list of what it cannot see does not mention this.

**Fix:** Translate the hook's command, and compare the task's command exactly. This was tried: all 12 tests in
`test_hooks.py` pass on the current files, and each of the two edits then fails two of them.

```python
def reported(command: str) -> str:
    """Return the task's command for a hook's command: a hook of Ruff rewrites, and its task only reports."""
    return {"ruff check --fix .": "ruff check .", "ruff format .": "ruff format --check ."}.get(command, command)
```

Use `reported(hook["entry"].removeprefix(LOCKED))` in `hooked`, `{TASKS[name] for name in check}` in `unmatched`, and
`{TASKS[dropped]}` in `test_a_check_dropped_from_the_command_is_noticed`.

### WR-23: A tool's ignored cache directory under `packages/` makes every commit fail (earlier WR-16)

**Classification:** WARNING
**File:** `tests/functional/test_workspace.py:51-53`
**Issue:** `test_no_directory_is_hidden_from_uv` refuses every directory under `packages/` whose name begins with a dot,
also one that Git ignores. `ruff check --isolated .`, run in `packages/`, leaves `packages/.ruff_cache/` there. With it in
place `git status` shows nothing, and a commit that only changed `TODO.md` was refused (reproduced). The test is meant for
code that nothing else would notice, and an ignored cache is not that.

**Fix:** Ask Git instead of the file system. The command was tried: it lists `packages/.stray/s.py` and leaves out an
ignored `packages/.hypothesis/`. The test needs `import subprocess`.

```python
def test_no_directory_is_hidden_from_uv() -> None:
    # Git's own view, so a tool's ignored cache such as `.hypothesis/` does not count.
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", ":(glob)packages/.*/**"]
    found = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
    assert found.stdout == ""
```

## Info

### IN-11: An index line for a decision that no longer exists is not reported (earlier IN-02)

**Classification:** WARNING (Info tier)
**File:** `scripts/check-knowledge-attributes.py:109-124`
**Issue:** The check goes from file to index only. After a record was deleted and its index line left behind, this script
and the strict OKF validator both passed (reproduced). Records have been renamed and deleted several times since the last
review.
**Fix:** In `main`, report index targets that are not files. This was tried.

```python
for name in re.findall(r"\]\((\d{4}-\d\d-\d\d-[^)/]+\.md)\)", index):
    if not (DECISIONS / name).is_file():
        problems.append(f"{DECISIONS / 'index.md'}: {name} does not exist")
```

### IN-12: The guide no longer says that `tests/conftest.py` sees the `KWATZ_` variables

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:202-203`; `conftest.py:24-25`
**Issue:** The guide says the variables "are removed for the whole test run". They are removed in `pytest_configure`, and
pytest imports `tests/conftest.py` before that. With `KWATZ_X=1` set, a planted `tests/conftest.py` read it at import
(reproduced). The old text named this limit in its sentence on the network guards, and it was deleted with them. The limit
still applies to the settings. No such file exists yet.
**Fix:** Add to the guide: "A `conftest.py` that pytest loads at startup, such as `tests/conftest.py`, is imported before
that, so it must not read settings at module level."

### IN-13: The guide says to list only the first `tests/support/` directory

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:198-200`
**Issue:** "The first such directory is listed in the root `pythonpath`" reads as if later ones need no entry. The
`python-testing` skill says to list each one, because a pattern is not expanded. It also says that helper modules need
names that are unique across packages, because the first directory on the path wins silently. The guide leaves that out.
**Fix:** "List each such directory in the root `pythonpath` under `[tool.pytest]` and in
`[tool.ty.environment] extra-paths`. Give helper modules names that no other package uses."

### IN-14: The guide does not mention the knowledge attributes hook

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:84-98,362-373`
**Issue:** "Commit hooks" lists the built-in file checks and the checks of `uv run poe check`. "Validating" lists two
commands for the knowledge base. Neither names `scripts/check-knowledge-attributes.py`, which can refuse a commit that
touches `knowledge/`. The guide also calls `uv lock --check` "the exception" that does not run on every commit, and this
hook is a second one.
**Fix:** Name the hook in "Commit hooks" as the second exception, and add its command to "Validating".

### IN-15: Two passages describe work as open that is done

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:313-316`; `TODO.md:45-46`
**Issue:**

- The guide says that several skills are behind the decisions "and a second run picks them up". The sync log records five
  runs, the last on 2026-12-29.
- The CI item says to run `prek run --all-files` "and then the tests". pytest is one of the hooks, and
  `prek run --all-files` ran it (reproduced), so CI would run the tests twice.

**Fix:** Remove the sentence about the second run, and keep the one on security advisories. Remove "and then the tests" from
the CI item.

---

_Reviewed: 2026-12-29T22:50:03Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

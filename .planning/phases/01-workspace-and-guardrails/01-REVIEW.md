---
phase: 01-workspace-and-guardrails
reviewed: 2026-12-23T04:38:09Z
depth: deep
files_reviewed: 16
files_reviewed_list:
  - DEVELOPMENT.md
  - README.md
  - conftest.py
  - knowledge/decisions/2026-12-23-commit-hooks.md
  - knowledge/decisions/2026-12-23-guardrail-self-checks.md
  - knowledge/decisions/2026-12-23-python-testing.md
  - knowledge/decisions/index.md
  - knowledge/log.md
  - prek.toml
  - tests/functional/test_guards.py
  - tests/functional/test_hooks.py
  - pyproject.toml
  - scripts/check-knowledge-attributes.py
  - scripts/skill-drift.py
  - tests/functional/test_dependencies.py
  - tests/functional/test_workspace.py
findings:
  critical: 0
  warning: 9
  info: 7
  total: 16
  necessity: 0
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-23T04:38:09Z, at commit `4a9b3c3`
**Depth:** deep
**Files Reviewed:** 16
**Status:** issues_found

## Summary

This review covers the changes since `b363a20`: the merge hook, the test guards for the whole run, and their documents.
Those are the first 11 files listed above. The last five did not change; they were read again because earlier findings
are about them.

No finding is a BLOCKER. The two gap fixes work. Of the previous 13 findings, 2 are fixed and 11 still hold, two of
those in a narrower form. There are 5 new findings. The two new warnings are both about what happens after the merge
hook refuses a merge.

**Context7 was not available to this reviewer.** No statement about prek, uv, Git, or pytest-socket was checked against
current documentation. Each rests on running the installed version: prek 0.6.1, uv 0.14.0, Git 2.56.1, pytest 9.2.0,
and pytest-socket 0.8.1.

Everything was run in scratch clones. For merges, the hook was passed to a single `git merge` with `git -c`, because
installing hooks was ruled out for this review. In the main checkout, `git hook list` shows both hooks installed.

What held up under test:

- `uv run --no-sync poe check` passes in a fresh clone, with 74 tests.
- A merge that a check refuses adds no commit. A merge that changes dependencies updates the right environment, also in
  a linked worktree.
- With the audit hook switched off, its six canaries fail. The guards also hold when pytest starts inside a package.
- The strict knowledge validator and the attributes script report nothing.

The limits that the draft records list as open are not repeated as findings. No necessity finding met the evidence rule.

### Status of the previous findings

| Finding | Status | Evidence |
| --- | --- | --- |
| WR-01 Merge commits reach `main` with no check run | **Fixed** | Every check runs at `pre-merge-commit`, and the hook is installed in the main checkout. `DEVELOPMENT.md:69-78` lists what stays unchecked, apart from IN-07 |
| WR-02 The knowledge hook runs whatever `python3` is on `PATH` | Still holds | Failure without `python3` reproduced |
| WR-03 A wrong or missing `type` skips every check | Still holds | Reproduced |
| WR-04 Frontmatter is cut at the first `---` | Still holds | Reproduced both ways |
| WR-05 The hook parity test passes when a hook is weakened | Partly fixed, kept | Both edits from the last review are now caught. Two other fields are not compared |
| WR-06 `uv run` updates a stale lockfile first | Still holds | Reproduced |
| WR-07 The settings guard misses lowercase names and wider fixtures | **Fixed** | Both cases are removed at import, in a module fixture, and in a test. The draft testing record covers the `.env` part |
| WR-08 A leftover package directory makes every commit fail | Still holds | Four tests fail. It now stops merges too |
| WR-09 `skill-drift.py` passes a skill that records no source | Still holds | Reproduced |
| IN-01 The network guard also blocks `localhost` and Unix sockets | Partly fixed, kept | The guide now says addresses only. It does not say that a Unix socket is refused |
| IN-02 An index line for a missing decision is not reported | Still holds | Reproduced |
| IN-03 `DEVELOPMENT.md` says `.reference/local/` is empty | Still holds | Now at line 187 |
| IN-04 `skill-drift.py` depends on the current directory | Still holds | Traceback reproduced |

## Narrative Findings (AI reviewer)

## Warnings

### WR-02: The knowledge hook runs whatever `python3` is on `PATH`

**Classification:** WARNING
**File:** `prek.toml:47`; `scripts/check-knowledge-attributes.py:26`; `README.md:77-81`
**Issue:** The hook entry is `python3 scripts/check-knowledge-attributes.py`. The header at `prek.toml:7` says the
Python hooks run from the locked environment, and this one does not. Three results:

- The README lists only Git, Git LFS, and uv as prerequisites, and says uv downloads Python. With no `python3` on
  `PATH`, the hook stops the commit with `No such file or directory`. The hook now runs on merges as well.
- With Python 3.9, the script stops at line 26: `TypeError: unsupported operand type(s) for |`. (Run in the previous
  review, not again.)
- Ruff formats `scripts/` for `py314`. It rewrites `except (ValueError, TypeError):` to
  `except ValueError, TypeError:`, which is a `SyntaxError` on Python 3.12. The first such handler added to a script
  breaks the hook on any older system Python. (Run in the previous review, not again.)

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
`type: Decision Record` and no `x-adr-status` gives exit 0. The file is not checked against the index either. The strict
OKF validator also accepts it with no errors or warnings, so nothing catches it. This defeats the rule that every
decision states its ADR status, which the script exists to enforce.

**Fix:** Take the expected type from the directory:

```python
if path.parent == DECISIONS and path.name != "index.md" and meta.get("type") != "Decision":
    problems.append(f"{path}: type is {meta.get('type')!r}; a decision record needs 'Decision'")
```

### WR-04: Frontmatter is cut at the first `---` found anywhere, including inside a value

**Classification:** WARNING
**File:** `scripts/check-knowledge-attributes.py:57-62`
**Issue:** `text.split("---", 2)` does not require the delimiter to be on its own line. It fails both ways:

- **Valid file refused.** `description: "a --- b"` above the status line reports that `x-adr-status` is required.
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
**File:** `tests/functional/test_hooks.py:38-45`
**Issue:** Partly fixed. The test now compares whole commands and both stages, and it reports the two edits from the
previous review. It still ignores two fields that change what a hook runs. With both of these edits it passed:

- `args = ["--exit-zero"]` on the `ty` hook. prek adds `args` to the entry. The hook found a type error and reported
  Passed, while `ty check` exited 1.
- `pass_filenames = false` removed from the `pytest` hook. prek then adds the names of the changed files, so pytest ran
  one test and passed, while the whole suite had a failing test.

The second is an easy slip in a new hook: `pass_filenames` has to be turned off by hand each time.

**Fix:** Add both conditions. This was tried: it passes on the current files and reports `types` and `test` for the
edits above.

```python
if hook.get("entry", "").startswith(LOCKED)
and hook.get("always_run")
and not hook.get("args")
and hook.get("pass_filenames") is False
and set(hook.get("stages", default_stages)) >= STAGES
```

### WR-06: `uv run` updates a stale lockfile before `uv sync --locked` can refuse it

**Classification:** WARNING
**File:** `README.md:88,96`; `DEVELOPMENT.md:35,80`; `pyproject.toml:186-191`
**Issue:** The documented command is `uv run poe setup`, and its first step is `uv sync --locked`. A plain `uv run`
locks and syncs first. After changing one range in `pyproject.toml`, `uv lock --check` failed as it should. Then
`uv run poe --version` rewrote `uv.lock` without a message, and `uv sync --locked` passed. So `--locked` in `setup` can
never fail when it is run as documented, and new versions can be resolved and installed on a new clone. The threat
register relies on "installs use `--locked`" for T-01-01 and T-01-SC, both rated high.

`uv run poe check` has the same effect: it changes `uv.lock` and reports success. The commit hook catches a stale lock
only when the commit holds a `pyproject.toml` or `uv.lock`.

**Fix:** Document `uv run --locked poe setup` and `uv run --locked poe check`. With `--locked`, the same stale lock
stopped the command with exit 1.

### WR-08: A leftover package directory makes every commit fail

**Classification:** WARNING
**File:** `tests/functional/test_workspace.py:17`; `tests/functional/test_dependencies.py:18`
**Issue:** `PACKAGES` takes every directory under `packages/`. Git does not remove ignored files, so switching from a
branch that adds a package, or pulling a rename, leaves `packages/<old>/` holding only `__pycache__`. `git status`
shows nothing and `uv lock --check` passes. One such directory fails four tests, with errors that do not name the
cause. The hooks run the tests on every commit, and now on every merge, so all of them are refused.

**Fix:** Count a directory as a package only when it has project metadata, in both files:

```python
PACKAGES = sorted(path.parent.name for path in (ROOT / "packages").glob("*/pyproject.toml"))
```

### WR-09: `skill-drift.py` passes an active skill that records no source

**Classification:** WARNING
**File:** `scripts/skill-drift.py:113-136`
**Issue:** When `sources_of` returns an empty list, the loop body does not run and the skill is not mentioned. The
`unused` check notices only when no other skill uses the same reference. Some references are shared by several skills.
After removing the `sources` block from `python-opentelemetry`, the script exited 0 and left the skill out of its
output, because `opentelemetry-collector` uses the same reference. Later upstream changes to that reference would never
mark the skill as stale. The script's header and `DEVELOPMENT.md:188` both say each active skill records its source.

**Fix:**

```python
entries = sources_of(skill_md)
if not entries:
    rows.append(f"{'NO-SOURCE':8} {name}: records no source")
    stale.append(name)
for entry in entries:
```

### WR-10: `git merge --abort` fails after Ruff rewrites a file in a refused merge

**Classification:** WARNING
**File:** `DEVELOPMENT.md:59-60`; `knowledge/decisions/2026-12-23-commit-hooks.md:49-50`; `prek.toml:60-61`
**Issue:** The guide and the draft record both say that a refused merge can be undone with `git merge --abort`. That
does not work when Ruff is what stopped the merge. The hooks run Ruff with `--fix` and with formatting, so the file in
the working tree no longer matches the index, and Git refuses to reset it.

Reproduced with two branches that each pass Ruff. Each removed one of the two uses of an import, so the merged file had
an unused import, and Ruff removed it:

```text
$ git merge --abort
error: Entry 'packages/kwatz-core/src/kwatz_core/domain/probe.py' not uptodate. Cannot merge.
fatal: Could not reset index file to revision 'HEAD'.
```

It exits 128 and leaves the merge in progress. Work reaches `main` through automated merges here, so an agent that
follows the guide gets stuck at this point, and may try something more destructive.

**Fix:** Correct both texts. Restoring the rewritten file first made the abort succeed:

```bash
git restore <the files Ruff changed>
git merge --abort
```

Name the files instead of using `git restore .`, which also discards unrelated unstaged work.

### WR-11: An aborted merge leaves its dependencies installed, and later checks use them

**Classification:** WARNING
**File:** `prek.toml:57-59`; `DEVELOPMENT.md:57-67`; `knowledge/decisions/2026-12-23-commit-hooks.md:44-58`
**Issue:** The `uv-sync` hook changes `.venv` before the other checks run. If one of them then refuses the merge,
`git merge --abort` restores the files but not the environment. The later hooks use `--no-sync`, so they check `main`
with the packages of the refused branch, and nothing says so.

Reproduced: `main` did not have `hypothesis`. A branch that added it, together with a failing test, was refused, and the
merge was aborted cleanly. A new test on `main` that imports `hypothesis` then passed every hook, although `uv.lock`
does not name the package. After `uv sync --locked`, the same commit failed `ty check` and `pytest`. The same happens in
the other direction, or with a different version of Ruff or ty.

Neither the guide nor the draft record mentions this. The guide does say to run `uv sync` "after a change to
dependencies", but after an abort the dependencies appear unchanged.

**Fix:** Say in both texts that `uv sync --locked` follows `git merge --abort` when the merge changed a
`pyproject.toml` or `uv.lock`. To have it noticed automatically, a read-only hook could run
`uv sync --locked --offline --check` before the checks. That command did report the outdated environment here, but it
was not tried as a hook.

## Info

### IN-01: The network guard also blocks `localhost` by name and Unix sockets

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:130-135`; `pyproject.toml:69`
**Issue:** Partly fixed. The guide now says that only `127.0.0.1` and `::1` are allowed, and as addresses. For Unix
sockets it says only that the guards do not cover "every use". A reader takes that to mean they get through, but
`connect` on a Unix socket inside a test still fails. The draft testing record has it right.
**Fix:** Say in the guide that `connect` on a Unix socket is refused inside a test, and that `--allow-unix-socket`
allows it. That option was not tried.

### IN-02: An index line for a decision that no longer exists is not reported

**Classification:** WARNING (Info tier)
**File:** `scripts/check-knowledge-attributes.py:99-103`
**Issue:** The check goes from file to index only. After deleting a record and leaving its index line, both this script
and the strict OKF validator pass. A renamed record can leave its old line behind.
**Fix:** In `main`, collect the `](YYYY-MM-DD-*.md)` targets from the index and report any that is not a file.

### IN-03: `DEVELOPMENT.md` says `.reference/local/` is empty, and it is not

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:187`
**Issue:** Git tracks `.reference/local/.agents/skills/python-timestamps/SKILL.md`, and the active `python-timestamps`
skill names it as its source. `skill-drift.py` lists that entry as `untracked` and never checks it.
`.reference/local/README.md` also says there are no skills there yet.
**Fix:** Correct both sentences, and say that skills built from local references are not checked for drift.

### IN-04: `skill-drift.py` depends on the current directory and leaves cleanup to the garbage collector

**Classification:** WARNING (Info tier)
**File:** `scripts/skill-drift.py:93,100`
**Issue:** The root comes from `git rev-parse` in the caller's directory. Run from outside the repository, the script
ends in a `CalledProcessError` traceback; run from another repository, it would look at that one. `TemporaryDirectory()`
is used without `with`, so it is removed only by implicit cleanup.
**Fix:** Use `root = Path(__file__).resolve().parents[1]`, and wrap the work in
`with tempfile.TemporaryDirectory() as workdir:`.

### IN-05: No canary covers the IPv6 half of the network guard

**Classification:** WARNING (Info tier)
**File:** `tests/functional/test_guards.py:113-128`; `conftest.py:41`
**Issue:** The module says each guard has a test that fails when the guard is gone. Every canary uses an IPv4 address.
With `socket.AF_INET6` removed from the condition in `conftest.py`, all 19 guard tests still passed. The guard itself is
correct today.
**Fix:** Add a case on an `AF_INET6` socket. An IPv4-mapped loopback address stays on the machine when the guard is
gone. This was tried: it passes now, and fails with `AF_INET6` removed.

```python
def test_an_outside_ipv6_host_is_blocked() -> None:
    with socket.socket(socket.AF_INET6) as connection:
        connection.settimeout(1)
        with pytest.raises(pytest.fail.Exception, match=r"socket\.connect"):
            connection.connect_ex(("::ffff:127.0.0.2", 9))
```

### IN-06: `test_setup_installs_the_hook_for_every_stage` does not look at `setup`

**Classification:** WARNING (Info tier)
**File:** `tests/functional/test_hooks.py:50-53`
**Issue:** The test reads `default_install_hook_types` only. With the `prek install` step deleted from the `setup` task
in `pyproject.toml`, it still passed. A new clone would then have no hooks at all. The security register names this test
as part of the control for T-01-20.
**Fix:** Also require the step:

```python
setup = read(ROOT / "pyproject.toml")["tool"]["poe"]["tasks"]["setup"]
assert {"cmd": "prek install"} in setup
```

### IN-07: The list of Git commands that run no check leaves out `git am`

**Classification:** WARNING (Info tier)
**File:** `DEVELOPMENT.md:69-75`; `README.md:99-101`; `knowledge/decisions/2026-12-23-commit-hooks.md:56-57`
**Issue:** The README says that `DEVELOPMENT.md` lists the commands that add commits with no check. `git am` is one of
them and is not listed. In a scratch clone it added a commit without running a `pre-commit` hook that did run for
`git commit`.
**Fix:** Add `git am` to the first item of the list and to the draft record.

---

_Reviewed: 2026-12-23T04:38:09Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

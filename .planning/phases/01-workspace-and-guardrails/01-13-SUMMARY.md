---
phase: 01-workspace-and-guardrails
plan: 13
subsystem: testing
tags: [prek, poethepoet, pytest, git-hooks, uv, ruff]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "plans 01-09 to 01-12: the merge-commit hooks, the hook parity test, and the guide for a refused merge"
provides:
  - "A hook test that compares the checks of `uv run poe check` and the commit hooks both ways"
  - "Package tests that count only directories with a pyproject.toml, and a test that refuses a dot directory under packages/"
  - "A way out of a refused merge that also covers files which Ruff rewrote outside the merge"
affects: [prek.toml changes, pyproject.toml tool.poe changes, new packages under packages/]

actuals:
  tokens: 4236
  tasks: 3
  commits: 4
plan_head_before: f1dac751f0b86c564b5f66943348f1d18e75113a02bf9cd723fbca34d31a3d16
plan_head_after: e384f6f80daa0a0e1b968678e83bffb007ce720ad3cf89e5024a33564953748b

tech-stack:
  added: []
  patterns: ["Two hand-kept lists are compared as sets, both ways"]

key-files:
  created: []
  modified:
    - tests/functional/test_hooks.py
    - tests/functional/test_workspace.py
    - tests/functional/test_dependencies.py
    - DEVELOPMENT.md
    - knowledge/decisions/2026-12-23-guardrail-self-checks.md
    - knowledge/decisions/2026-12-23-commit-hooks.md
    - knowledge/log.md

key-decisions:
  - "The hook test compares both ways, so a hook that runs a locked tool over the whole tree has to be a check of `uv run poe check` too (draft record, the project owner has not been asked)"
  - "What Ruff rewrites outside a refused merge is documented and not controlled (residual risk that nobody has accepted)"

patterns-established:
  - "A package is a directory under packages/ with a pyproject.toml"

requirements-completed: [WORK-02, WORK-03, DOCS-02]

coverage:
  - id: D1
    description: "A check dropped from `uv run poe check` while its hook stays fails a test, as does a check with no hook, and each condition on a hook has a case"
    requirement: WORK-03
    verification:
      - kind: unit
        ref: "tests/functional/test_hooks.py (12 tests)"
        status: pass
      - kind: other
        ref: "seven one-line edits to pyproject.toml, prek.toml, and the test module in a throwaway clone, each reported by a test (plan Task 1, second verify command)"
        status: pass
    human_judgment: false
  - id: D2
    description: "An aborted merge that added a package no longer blocks the next commit, while an unregistered package, files with no pyproject.toml, and a dot directory are still refused"
    requirement: WORK-02
    verification:
      - kind: unit
        ref: "tests/functional/test_workspace.py and tests/functional/test_dependencies.py (19 tests)"
        status: pass
      - kind: e2e
        ref: "refused merge, abort, and three commits in a throwaway clone (plan Task 2, second verify command)"
        status: pass
    human_judgment: false
  - id: D3
    description: "DEVELOPMENT.md leads out of a refused merge when Ruff rewrote files outside it, names which of two names to restore, and advises `git stash -u` beforehand"
    requirement: DOCS-02
    verification:
      - kind: e2e
        ref: "the documented steps in throwaway clones, with and without a stash (plan Task 3, second and third verify commands)"
        status: pass
    human_judgment: true
    rationale: "The commands work. Whether a developer can follow the text alone, and whether it warns enough about lost work, is a judgment."
  - id: D4
    description: "Two draft records carry the new comparison, the files outside the merge, a residual risk, and an alternative"
    requirement: DOCS-02
    verification:
      - kind: other
        ref: "validate.py knowledge --strict and scripts/check-knowledge-attributes.py"
        status: pass
    human_judgment: true
    rationale: "Only the project owner can judge the drafts and accept or reject a limit."

duration: 6min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 13: Refused merges and the two-way hook test Summary

**The hook test now fails when a check is dropped from `uv run poe check`, package tests ignore what an aborted merge leaves behind, and the guide covers files that Ruff rewrote outside a refused merge**

## Performance

- **Duration:** 6 min
- **Started:** 2026-12-23T07:25:56Z
- **Completed:** 2026-12-23T07:32:00Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- `unhooked` is replaced by `hooked` and `unmatched`; `unmatched` returns what either side runs and the other does not (WR-14, IN-08)
- `PACKAGES` is built from `*/pyproject.toml` in both test files, and `test_no_directory_is_hidden_from_uv` is new (WR-13, WR-08)
- `DEVELOPMENT.md` covers the renamed file and the files outside the merge (WR-12, IN-09)

## Task Commits

1. **Task 1: A check that is dropped from the command fails a test** - `7fd2c3c` (test), `9ff49dc` (fix)
2. **Task 2: An aborted merge that added a package no longer blocks every commit** - `4daa85d` (fix)
3. **Task 3: The guide leads out when Ruff rewrote files outside the merge** - `e384f6f` (docs)

The plan metadata commit holds this summary.

## RED and GREEN Runs

- **RED** (`7fd2c3c`, committed with `SKIP=pytest,ty`): `uv run --no-sync pytest tests/functional/test_hooks.py --no-cov -q`
  gave `1 failed, 11 passed`. The failure was `test_a_check_dropped_from_the_command_is_noticed` on its assertion,
  `assert set() == {'pytest'}`. `check tdd-red-evidence` on the JUnit report returned `RED_EVIDENCE_OK`. The other 11
  tests ran and passed, with no load or fixture fault. The two new cases passed already, as the plan said they would.
- **GREEN** (`9ff49dc`): the same command gave `12 passed`, and all commit hooks passed.
- **Tracer gate:** the three verify commands of Task 1 passed, and passed again before Task 2 started.
- **Task 2** has no failing-test commit, as planned. 19 tests pass in the two package test files.

## Verification

All ten `<automated>` commands of the plan exit 0, run as written from the plan file, with `TMPDIR` set to the session
scratchpad so that the throwaway clones are made there.

- `uv run poe check`: 85 passed. `prek run --all-files`: no hook failed.
- Task 2: the merge was refused with both registration tests `FAILED`, the unrelated commit went in, all five check hooks
  refused the commit with a stray file, and the new test refused the dot directory.
- Task 3: the documented steps left only the reader's own changes, with and without a stash, and with a Ruff that only
  reports on merges a plain `git merge --abort` restored the status.
- `prek.toml`, `pyproject.toml`, `uv.lock`, `README.md`, the adopted record, and `decisions/index.md` are unchanged.

Not rehearsed again in this run, and taken from the rehearsals in the plan: the case of a newer Ruff in `uv.lock`, which
is where the guide's statement that `uv run poe check` can pass with changes left comes from.

## Decisions Made

- Two drafts that the project owner still has to judge have new text (human check 2 of the verification report):
  [keeping the checks complete](../../../knowledge/decisions/2026-12-23-guardrail-self-checks.md) and
  [commit hooks on merges](../../../knowledge/decisions/2026-12-23-commit-hooks.md). Both stay `x-adr-status: draft`.
- The commit-hooks draft now lists an alternative: a Ruff that only reports on merges and rewrites nothing. It is not
  done, and the project owner has not been asked.
- The record says that Ruff "can also rewrite" files outside the merge, a little weaker than the plan's "also rewrites",
  because not every change of settings or version has to change a file.

## Residual Risk

**T-01-37, not accepted by anybody.** What Ruff rewrote outside an aborted merge can go into a later commit unnoticed, or
end up in one file with the developer's own changes. No control exists. The guide says how to find and restore the files,
and nothing enforces it. A security audit counts it as open. T-01-32 and T-01-33 stay open too.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical] The guide says what to do when one part of `git restore -p` holds both changes**
- **Found during:** Task 3
- **Issue:** `git restore -p` can show a reader's own change and Ruff's as one part. Answering yes to it discards both,
  and the plan's text did not say so, although the guide must not offer a command that discards own changes unsaid.
- **Fix:** One sentence: `s` splits the part where an unchanged line lies between the changes, and otherwise answer `n`
  and take Ruff's change out by hand.
- **Files modified:** DEVELOPMENT.md
- **Verification:** Tried with Git 2.56.1 in a throwaway repository. Context7 confirms that `s` splits a hunk.
- **Committed in:** `e384f6f`

---

**Total deviations:** 1 auto-fixed (1 missing critical)
**Impact on plan:** One sentence of documentation. No scope change.

## Issues Encountered

None. No requirement was marked complete: `requirements.ready-ids` returns none for a gap-closure plan.

## Known Stubs

None.

## User Setup Required

None - no external service configuration required.

## Library documentation

Looked up in Context7 while planning:

- Git: `/git/htmldocs`
- uv: `/astral-sh/uv`
- Ruff: `/astral-sh/ruff`

Added during execution:

- CPython: `/python/cpython`, for `Path.glob`: a trailing slash matches directories only, and names with a leading dot
  are not special
- Git: `/git/htmldocs`, for the `s` and `e` keys of `git restore -p`

No lookup failed. That uv passes over a directory with ignored files only, or with a name that begins with a dot, comes
from trial runs, not from documentation.

## Next Phase Readiness

- Truth 43 of `01-VERIFICATION.md` is ready to be verified again, with the three missing items in the guide.
- The five human verification items of the report are still the project owner's and unanswered.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

## Self-Check: PASSED

The eight files exist, and the commits `7fd2c3c`, `9ff49dc`, `4daa85d`, and `e384f6f` are ancestors of HEAD.

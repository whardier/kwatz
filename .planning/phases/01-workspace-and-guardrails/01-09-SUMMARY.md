---
phase: 01-workspace-and-guardrails
plan: 09
subsystem: tooling
tags: [prek, git-hooks, pre-merge-commit, uv]

requires:
  - phase: 01-workspace-and-guardrails (plan 07)
    provides: prek.toml with the check hooks, the setup task, and the parity test
  - phase: 01-workspace-and-guardrails (plan 08)
    provides: README, DEVELOPMENT.md, and the guardrail records
provides:
  - Every check of `uv run poe check` runs before a merge commit
  - A merge that changes dependencies updates the environment from uv's cache first
  - A test that fails when a check stops covering merges, or covers less than its task
  - A guide to the Git operations that run no check
affects: [01-10, 01-11, gsd-execute-phase merges]

estimate_ref: 35000
actuals:
  tokens: 4532
  tasks: 2
  commits: 4
plan_head_before: 19e36fcb83ba2079c0f4a19f1f5ad421340a5389811ba7cee25f4ccf1a8a990b
plan_head_after: 3b0c4421d34aec54d315446ec95e80b338c1ea9d628bfce8473c137a87e0a195

tech-stack:
  added: []
  patterns:
    - Hooks without their own stages run at pre-commit and pre-merge-commit
    - The parity test compares whole commands, apart from --fix and --check

key-files:
  created:
    - knowledge/decisions/2026-12-23-commit-hooks.md
  modified:
    - prek.toml
    - tests/functional/test_hooks.py
    - README.md
    - DEVELOPMENT.md
    - knowledge/decisions/2026-12-23-guardrail-self-checks.md
    - knowledge/decisions/index.md
    - knowledge/log.md

key-decisions:
  - "Draft, owner not asked: every check runs at pre-commit and pre-merge-commit, and prek installs both hooks"
  - "Draft, owner not asked: a merge that changes pyproject.toml or uv.lock runs `uv sync --locked --offline` first"

requirements-completed: [WORK-03, DOCS-01, DOCS-02]

coverage:
  - id: D1
    description: "A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean"
    requirement: WORK-03
    verification:
      - kind: e2e
        ref: "throwaway clone at 3b0c442: setup, two passing branches, git merge --no-ff refused with import contracts Failed"
        status: pass
      - kind: unit
        ref: "tests/functional/test_hooks.py#test_a_commit_runs_every_check"
        status: pass
      - kind: unit
        ref: "tests/functional/test_hooks.py#test_setup_installs_the_hook_for_every_stage"
        status: pass
    human_judgment: false
  - id: D2
    description: "A branch that adds a dependency can be merged when uv has the package in its cache"
    requirement: WORK-03
    verification:
      - kind: e2e
        ref: "throwaway clone: merge brings hypothesis back through uv.lock, uv-sync and pytest Passed"
        status: pass
    human_judgment: false
  - id: D3
    description: "README.md and DEVELOPMENT.md say what a merge runs and which operations stay unchecked"
    requirement: DOCS-01
    verification:
      - kind: manual_procedural
        ref: "statements about Git reproduced in throwaway clones"
        status: pass
    human_judgment: true
    rationale: "Whether the guide is clear to a reader is a judgment"
  - id: D4
    description: "A draft record for merge checks that builds on the adopted commit hooks record"
    requirement: DOCS-02
    verification:
      - kind: other
        ref: "validate.py knowledge --strict; scripts/check-knowledge-attributes.py"
        status: pass
    human_judgment: true
    rationale: "Only the project owner can give the record an ADR status"

duration: 35min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 09: Commit hooks on merges Summary

> The merge hook is in `prek.toml` but not yet installed in the main checkout. Plan 11 does that. From then on Git runs
> every check before each merge commit, those of `/gsd-execute-phase` included, and refuses a merge that fails one.

**prek now runs every check of `uv run poe check` before a merge commit, and first updates the environment from uv's
cache when the merge changes dependencies.**

## Performance

- **Duration:** 35 min, the waits at two checkpoints included
- **Started:** 2026-12-23T03:33:07Z
- **Completed:** 2026-12-23T04:08:19Z
- **Tasks:** 2
- **Files modified:** 8, plus this summary

## Accomplishments

- A merge of two branches that each pass alone is refused when the result breaks an import contract.
- A branch that adds a dependency can still be merged.
- The parity test now requires both stages and the whole command.
- `DEVELOPMENT.md` lists the Git operations that run no check.

## Task Commits

1. **Task 1 (RED):** `feee23a` (test)
2. **Task 1 (GREEN), with the draft record:** `516d00b` (fix)
3. **Task 2, the `uv-sync` hook:** `758a282` (fix)
4. **Task 2, the documents:** `3b0c442` (docs)

## Who made which edit

The auto mode classifier gave no verdict on two of this agent's `Edit` calls on `prek.toml`, so both were refused and
execution stopped each time.

1. The first refusal was the Task 1 header comment. After the user switched out of auto mode, this agent made the three
   Task 1 edits.
2. The second refusal was the `uv-sync` hook. **The orchestrator made that edit**, at the user's direction and in manual
   permission mode, with the lines this agent had reported. This agent checked the diff and committed it in `758a282`.

## TDD

- **RED:** `test_a_commit_runs_every_check` failed with `missing == ['lint', 'format', 'types', 'imports', 'test']`, and
  `test_setup_installs_the_hook_for_every_stage` with `{'pre-merge-commit'}` missing.
  `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for both, from pytest's JUnit XML.
- **Semantic assessment:** both tests ran and failed on their planned assertions, with no import or fixture error.
- **GREEN:** `516d00b`. **REFACTOR:** none.
- The RED commit used `SKIP=pytest,ty`, per D-17.

## Verification

All runs that change hooks, dependencies, or branches were in throwaway clones.

| Check | Result |
| --- | --- |
| `uv run poe check` | exit 0, 59 passed |
| `prek run --all-files` | exit 0, no hook Failed |
| Strict knowledge validator and attributes script | nothing reported |
| Setup installs both hooks | `git hook list` shows both |
| Bad merge | refused, `import contracts` Failed (`pytest` Failed too); abort left the tree clean |
| `default_stages` limited to `pre-commit` | only `test_a_commit_runs_every_check` failed |
| `pytest` hook narrowed to `packages/kwatz-core` | the test listed `['test']` |
| Merge that brings `hypothesis` back | went through; `uv.lock` changed, `uv-sync` and `pytest` Passed, package installed |
| Same merge with the `uv-sync` hook removed and committed | **refused**: `pytest` Failed and `ty check` Failed, `No module named 'hypothesis'` |
| Check hook entries | unchanged |

### Git behavior reproduced for the guide (Git 2.56.1, prek 0.6.1)

| Operation | Hooks run |
| --- | --- |
| Clean cherry-pick, revert, rebase, fast-forward merge | none |
| `git cherry-pick --continue`, `git revert --continue` after a conflict | the commit hooks |
| `git rebase --continue` after a conflict | none |
| `git commit` finishing a conflicted merge | the commit hooks; environment not updated |
| Merge without conflicts | every check, without the five file hooks that name their own stages |
| `git merge --no-verify` | none |
| Merge needing a package that is not in uv's cache | refused; `uv sync --locked`, then `git commit`, finished it |
| Setup run in a linked worktree | the main checkout got no merge hook |

A merge made on GitHub was not reproduced; local hooks cannot run there.

## Deviations from Plan

**1. [Rule 1 - Bug] The plan's statement about cherry-pick, revert, and rebase was incomplete**
- **Found during:** Task 2, while reproducing the statements
- **Issue:** After a conflict, `git cherry-pick --continue` and `git revert --continue` run the commit hooks. The plan
  and the Task 1 record text said those operations run no check.
- **Fix:** `DEVELOPMENT.md` and the draft record say which cases run the hooks.
- **Committed in:** `3b0c442`

**2. [Rule 2 - Project rule] Log entry and timestamp for the guardrail record**
- **Found during:** Task 2
- **Issue:** `CLAUDE.md` asks for a log entry, and the OKF rules for a new `generated.at`, when a record changes in
  meaning. The plan said to change nothing else in the record.
- **Fix:** Added an Update entry to `knowledge/log.md` and set `generated.at`.
- **Committed in:** `3b0c442`

**Smaller differences:** the README also links to the list of unchecked operations. `ruff check --fix` rewrote one
comparison in the new test during the first commit attempt.

**Total deviations:** 2 auto-fixed. **Impact:** documentation only; no check is weaker than planned.

## Library documentation

| Library | Context7 ID | Looked up |
| --- | --- | --- |
| prek | `/j178/prek` | `default_stages`, `default_install_hook_types`, `stages`, `prek install` |
| uv | `/astral-sh/uv` | `uv sync --locked` and `--offline` |

No lookup failed. The prek pages describe the current release, not the locked 0.6.1, and the uv answer did not say which
version it served. The behavior relied on was confirmed by running the installed versions.

prek documents that `default_stages` defaults to all stages. The fix suggested in review finding WR-05 assumed
`["pre-commit"]`; the test follows the documentation.

## Decisions

Recorded in `knowledge/decisions/2026-12-23-commit-hooks.md` as a draft. The project owner has not been asked. The index
and log entries are written.

## Issues Encountered

The two refused edits described above.

## Known Stubs

None.

## User Setup Required

None for external services. Each existing clone needs `uv run poe setup` again, in its main checkout.

## Next Phase Readiness

- WORK-03 holds for merge commits in the repository. It does not hold in the main checkout until plan 11 installs the
  hook. This plan did not edit `REQUIREMENTS.md`.
- Not pushed. `STATE.md` and `ROADMAP.md` are unchanged.

## Self-Check: PASSED

Commits `feee23a`, `516d00b`, `758a282`, and `3b0c442` are in HEAD's history, and the eight changed files exist.

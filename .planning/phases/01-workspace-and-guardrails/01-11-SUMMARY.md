---
phase: 01-workspace-and-guardrails
plan: 11
subsystem: infra
tags: [git-hooks, prek, git-lfs, guardrails]
requires:
  - phase: 01-workspace-and-guardrails
    provides: the merge hook in prek.toml (plan 09) and the test guards (plan 10)
provides:
  - "The pre-merge-commit hook installed in the main checkout, and a passing run of it from a linked worktree"
  - "The commit hook of the main checkout running the prek in its .venv"
affects: [every merge into main, gsd-execute-phase]
actuals:
  tokens: 1807
  tasks: 2
  commits: 0
plan_head_before: 92bda33c15a3862a47a6de71a08bbb76c50c01390454d32bc0665fe8374f49f0
plan_head_after: 92bda33c15a3862a47a6de71a08bbb76c50c01390454d32bc0665fe8374f49f0
tech-stack:
  added: []
  patterns: []
key-files:
  created: []
  modified: []
key-decisions: []
requirements-completed: [WORK-03, WORK-04]
coverage:
  - id: D1
    description: "Git finds the merge hook, and a run of it passes the import contracts and the tests"
    requirement: WORK-03
    verification:
      - kind: other
        ref: "git hook list pre-merge-commit && git hook run pre-merge-commit"
        status: pass
    human_judgment: false
  - id: D2
    description: "The four Git LFS hooks are still in place after setup ran again"
    requirement: WORK-04
    verification:
      - kind: other
        ref: "grep 'git lfs' in post-checkout, post-commit, post-merge, pre-push of the common hooks directory"
        status: pass
    human_judgment: false
  - id: D3
    description: "The commit hook of the main checkout runs the prek in its .venv, the version uv.lock names"
    requirement: WORK-03
    verification:
      - kind: other
        ref: "grep PREK= in the pre-commit hook; prek-0.6.1.dist-info in the main .venv against uv.lock"
        status: pass
    human_judgment: false
  - id: D4
    description: "A real merge in the main checkout runs the checks before the merge commit"
    requirement: WORK-03
    verification: []
    human_judgment: true
    rationale: "The first real merge is the merge of this plan's branch, which happens after this summary is written"
duration: 1min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 11: Merge hook in the main checkout Summary

**The main checkout now has the `pre-merge-commit` hook beside its Git LFS hooks, its commit hook runs the locked prek
0.6.1, and a run of the merge hook passed every check it did not skip**

## For the orchestrator

The merge of this plan's own branch is the first real merge that the hook checks. **Look for the hook output in it.** If
the merge is refused, the output names the failing check, and nothing has been added to `main`; `git merge --abort` ends
the merge in progress.

A fast-forward merge makes no commit and runs no check, so the hook output appears only when the merge makes a merge
commit.

## Performance

- **Duration:** about 1 min for Task 2
- **Started:** 2026-12-23T04:24:23Z
- **Completed:** 2026-12-23T04:24:49Z
- **Tasks:** 2
- **Files modified:** 0 tracked files apart from this summary

## Accomplishments

- Setup ran again in the main checkout, after the project owner said so
- Git lists the merge hook, and the commit hook runs the project's prek
- The four Git LFS hooks are still in place
- A run of the merge hook passed the import contracts and the tests

## Task Commits

1. **Task 1: Setup runs again in the main checkout** - no commit. The project owner replied "run it", and the
   orchestrator ran `uv run poe setup` in the main checkout. The orchestrator reports exit 0, with "Registered
   `pre-merge-commit` for this repository" and "Installed Git hook at `.git/hooks/pre-commit`". This executor did not see
   that run; Task 2 checks its result.
2. **Task 2: The installed hooks are the right ones and run the checks** - no commit of its own, only this summary.

## Task 2 output

Both commands were run in a linked worktree, with Git 2.56.1. Both exited 0.

The precondition, `git hook list pre-merge-commit`, exited 0.

First command (hooks listed, Git LFS hooks checked, prek of the commit hook):

```text
hook from hookdir
prek-managed-pre-merge-commit
PREK=/home/spencersr/src/github.com/whardier/kwatz/.venv/bin/prek
```

Second command (`uv sync -q --locked`, then the merge hook):

```text
import contracts.........................................................Passed
pytest...................................................................Passed
```

The whole output of that hook run:

```text
check for merge conflicts............................(no files to check)Skipped
detect private key...................................(no files to check)Skipped
check json...........................................(no files to check)Skipped
check toml...........................................(no files to check)Skipped
check yaml...........................................(no files to check)Skipped
check knowledge attributes...........................(no files to check)Skipped
uv lock --check......................................(no files to check)Skipped
uv sync --locked --offline...........................(no files to check)Skipped
ruff check...............................................................Passed
ruff format..............................................................Passed
import contracts.........................................................Passed
ty check.................................................................Passed
pytest...................................................................Passed
```

The skipped hooks look only at files in a merge, and `git hook run` had none. `git status --porcelain` listed nothing
after the run.

Two more read-only checks:

- `git config` shows `hook.prek-managed-pre-merge-commit` in the main checkout's `.git/config`, for the event
  `pre-merge-commit`
- the main checkout's `.venv` holds `prek-0.6.1`, and `uv.lock` names prek 0.6.1

## What the installed hooks depend on

The merge hook's command in `.git/config` names `.venv/bin/prek` of the main checkout, and falls back to the `prek` on
`PATH` when that file is not executable. On this machine the separately installed one was 0.5.3 when the plan was
written. So if the main checkout's `.venv` is removed, the merge hook runs a prek that `uv.lock` does not name, until
`uv sync --locked` puts the locked one back. Linked worktrees share the hook, and use the same file.

## Library documentation

Nothing was looked up. This plan writes no library setting.

## Decisions Made

None - followed plan as specified.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None. Other clones that exist elsewhere need `uv run poe setup` again, as `DEVELOPMENT.md` says.

## Next Phase Readiness

- Gap 1 is closed in the main checkout once the merge of this plan's branch shows the hook output.
- `REQUIREMENTS.md`, `STATE.md`, and `ROADMAP.md` were not changed. This is a gap-closure plan in a worktree.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

## Self-Check: PASSED

This file exists, and the base commit is an ancestor of HEAD. The plan has no task commit, so `commits: 0` is the measured
count before this summary's own commit.

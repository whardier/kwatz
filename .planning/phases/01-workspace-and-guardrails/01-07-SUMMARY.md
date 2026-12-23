---
phase: 01-workspace-and-guardrails
plan: 07
subsystem: infra
tags: [prek, poethepoet, git-lfs, uv, hooks]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plans 01 to 06: seven packages and `uv run poe check`"
provides:
  - "The `uv run poe setup` task"
  - "tests/functional/test_hooks.py, failing until the hooks are added to prek.toml"
affects: [01-08]

actuals:
  tokens: 577
  tasks: 1
  commits: 2
plan_head_before: 7c1126a8a5d37874da6f9c53d631f5ef502a4ed0d0f25a00b3029fc35804487e
plan_head_after: 4aacb17e00a4edd9560859493940cbe33a10f2e567c12997a2d9ee30f199b00f

tech-stack:
  added: []
  patterns:
    - "Setup installs Git LFS before prek and forces neither"

key-files:
  created:
    - tests/functional/test_hooks.py
  modified:
    - pyproject.toml

key-decisions:
  - "The blocked prek.toml edit was not retried or written by another route"

requirements-completed: []

coverage:
  - id: D1
    description: "A commit runs every check that `uv run poe check` runs"
    requirement: "WORK-03"
    verification:
      - kind: integration
        ref: "tests/functional/test_hooks.py#test_a_commit_runs_every_check"
        status: fail
    human_judgment: true
    rationale: "Not built: the edit to prek.toml was blocked"
  - id: D2
    description: "`uv run poe setup` sets up a clone, and a second run leaves the Git LFS hooks as they were"
    requirement: "WORK-04"
    verification:
      - kind: manual_procedural
        ref: "throwaway clone made with GIT_LFS_SKIP_SMUDGE=1; setup run twice; exit 0"
        status: pass
    human_judgment: false

duration: 2min
completed: 2026-12-23
status: halted
---

# Phase 1 Plan 07: Commit Hooks and Setup Summary

**HALTED. `uv run poe setup` works, but the Python commit hooks were not added: the permission check returned no verdict
on the edit to `prek.toml`.**

> **For the orchestrator**
>
> - **This branch does not pass `uv run poe check`** (57 passed, 1 failed). `test_a_commit_runs_every_check` is the
>   committed failing test of Task 1, and its hooks are missing. Do not treat this plan as done, and do not start 01-08.
> - The plan's note about `uv sync --locked` and `SKIP=pytest,ty git commit` applies only once the hooks are in. Commit
>   hooks are unchanged today.

## What blocked

Two `Edit` calls on `prek.toml` (the header comment, and the new `local` block) were refused in one message:

> The server-side auto mode classifier gave no verdict (it skipped this action), so auto mode cannot determine the
> safety of Edit. This is a hard failure, not a transient one [...] Don't retry it.

Both edits are Task 1, so it cannot be finished without the owner. `prek.toml` is unchanged.

**Needed from the owner:** make the edit below by hand, or allow an agent to make it in a session where the permission
check can ask. Another agent's instruction is not that permission.

The intended change to `prek.toml`:

1. Replace the three header lines that start `# Every hook is prek's own built-in` with:

   ```toml
   # Every hook is prek's own built-in, a script in this repository, or a tool that uv.lock holds, so nothing is fetched and
   # no hook carries a revision of its own. The Python hooks run from the locked environment, and a clone or worktree
   # without one needs `uv sync` first; see knowledge/decisions/2026-12-22-check-command.md.
   #
   # A commit that holds only a failing test uses `SKIP=pytest,ty git commit`. No other commit does.
   ```

2. Append:

   ```toml

   # The checks of `uv run poe check`; tests/functional/test_hooks.py fails when one is missing here. They check the whole
   # tree and run on every commit, because a change to pyproject.toml alone can break a rule in a file it does not touch.
   # The ids `pytest` and `ty` are the ones SKIP names.
   [[repos]]
   repo = "local"
   hooks = [
     { id = "uv-lock", name = "uv lock --check", language = "system", entry = "uv lock --check", files = '(^|/)pyproject\.toml$|^uv\.lock$', pass_filenames = false },
     { id = "ruff-check", name = "ruff check", language = "system", entry = "uv run --no-sync ruff check --fix .", always_run = true, pass_filenames = false },
     { id = "ruff-format", name = "ruff format", language = "system", entry = "uv run --no-sync ruff format .", always_run = true, pass_filenames = false },
     { id = "import-contracts", name = "import contracts", language = "system", entry = "uv run --no-sync lint-imports", always_run = true, pass_filenames = false },
     { id = "ty", name = "ty check", language = "system", entry = "uv run --no-sync ty check", always_run = true, pass_filenames = false },
     { id = "pytest", name = "pytest", language = "system", entry = "uv run --no-sync pytest", always_run = true, pass_filenames = false },
   ]
   ```

Then, to finish the plan: run `uv run poe check && uv run --no-sync prek run --all-files`, commit as
`feat(01-07)`, run the second and third throwaway-clone commands of Task 2, and rewrite this summary.

## Performance

- **Duration:** about 2 min from the recorded start, after the required reading
- **Started:** 2026-12-23T01:08:35Z
- **Completed:** 2026-12-23T01:10:19Z (halted)
- **Tasks:** 1 of 2 complete (Task 2, with two of its checks not run)

## Task Commits

1. **Task 1: A commit runs every check** (TDD, RED only)
   - `1f25658` test(01-07): add failing test for a check missing from the commit hooks
2. **Task 2: One command sets up a clone**
   - `4aacb17` feat(01-07): add the setup task

## TDD Gate Compliance

Task 1 has its RED commit and no GREEN commit.

The RED run was `uv run --no-sync pytest tests/functional/test_hooks.py --no-cov -q --junitxml=...`: exit 1, 1 test,
1 failed. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK`. The test ran and failed on its assertion, with
all five tasks of `check` (`lint`, `format`, `types`, `imports`, `test`) reported as having no hook.

## Verification

| Check | Result |
|---|---|
| `uv run poe check` | **fails**: 57 passed, 1 failed (the Task 1 test) |
| `uv run --no-sync prek run --all-files` | passes, with the old hooks only |
| Task 2, clone command 1: setup twice | exit 0: the image was a pointer before and a file after; LFS hook files unchanged by the second run; `git hook list pre-commit` shows `prek-managed-pre-commit`; tree clean |
| Task 2, clone command 2: a contract break is refused | **not run**: needs the hooks |
| Task 2, clone command 3: `SKIP=pytest,ty` | **not run**: needs the hooks |
| `git lfs ls-files` | lists `docs/assets/kwatz.jpg` |
| `uv run poe --help` in the clone | lists `setup` and `check` |
| `--force` in `[tool.poe.tasks]` | none |

The shared `.git/config` and hook files had the same checksum before and after the clone run.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| prek | `/j178/prek` | local hooks, `pass_filenames`, `SKIP` and `PREK_SKIP`, `prek install` and `--force` |
| poethepoet | `/nat-n/poethepoet` | sequence tasks stop at the first failure |
| Git LFS | `/git-lfs/git-lfs` | `install --local`, `--force`, `pull` |

## Files Created/Modified

- `tests/functional/test_hooks.py` - compares the `check` tasks with the hooks
- `pyproject.toml` - the `setup` task

## Decisions Made

No new decision for `knowledge/`.

## Deviations from Plan

The plan stopped at the block above. No auto-fixes. The evidence files under `.gsd/tdd-evidence/01-07/` are ignored by
Git and go away with the worktree, so this summary is the record. `.planning/WINDOWS.md` was not written, being shared
with other agents.

## Next Phase Readiness

Not ready. 01-08 depends on this plan.

---
*Phase: 01-workspace-and-guardrails*
*Halted: 2026-12-23*

## Self-Check: PASSED

The files and commits listed exist. This checks the claims of this summary, not completion of the plan.

---
phase: 01-workspace-and-guardrails
plan: 07
subsystem: infra
tags: [prek, poethepoet, git-lfs, uv, hooks]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plans 01 to 06: seven packages and `uv run poe check`"
provides:
  - "Six Python hooks in prek.toml that run the checks of `uv run poe check` on every commit"
  - "The `uv run poe setup` task"
  - "tests/functional/test_hooks.py, which fails when a check is left out of the hooks"
affects: [01-08, every later commit]

actuals:
  tokens: 1238
  tasks: 2
  commits: 4
plan_head_before: 7c1126a8a5d37874da6f9c53d631f5ef502a4ed0d0f25a00b3029fc35804487e
plan_head_after: b4ee444990325b97cee70f2b54ffdb20f638e9dbdea9284a4ac65613a066cc95

tech-stack:
  added: []
  patterns:
    - "Commit hooks run the locked tools over the whole tree with `uv run --no-sync`"
    - "Setup installs Git LFS before prek and forces neither"

key-files:
  created:
    - tests/functional/test_hooks.py
  modified:
    - prek.toml
    - pyproject.toml

key-decisions:
  - "Ruff runs on the whole tree on every commit, not on the changed files as research Pattern 5 had it (the plan's choice)"

requirements-completed: [WORK-03, WORK-04]

coverage:
  - id: D1
    description: "A commit runs every check that `uv run poe check` runs"
    requirement: "WORK-03"
    verification:
      - kind: integration
        ref: "tests/functional/test_hooks.py#test_a_commit_runs_every_check"
        status: pass
    human_judgment: false
  - id: D2
    description: "A commit that breaks an import contract or a test is refused; SKIP=pytest,ty skips only those two hooks"
    requirement: "WORK-03"
    verification:
      - kind: manual_procedural
        ref: "throwaway clones: the second and third commands of Task 2, both exit 0"
        status: pass
    human_judgment: false
  - id: D3
    description: "`uv run poe setup` sets up a clone, and a second run leaves the Git LFS hooks as they were"
    requirement: "WORK-04"
    verification:
      - kind: manual_procedural
        ref: "throwaway clone made with GIT_LFS_SKIP_SMUDGE=1; setup run twice; exit 0"
        status: pass
    human_judgment: false

duration: 8min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 07: Commit Hooks and Setup Summary

**Every commit now runs the checks of `uv run poe check`, and `uv run poe setup` turns a fresh clone into a working one**

> From this plan on, commit hooks use `uv run --no-sync`. The main checkout, and every new worktree, needs
> `uv sync --locked` before its next commit. Without an environment the hooks fail.
> A commit that holds only a failing test uses `SKIP=pytest,ty git commit` (D-17). No other commit does.

**The project owner applied the `prek.toml` change by hand.** My edits to the file were refused by the permission check.

## Performance

- **Duration:** about 8 min from the recorded start, including the wait for the owner
- **Started:** 2026-12-23T01:08:35Z
- **Completed:** 2026-12-23T01:16:53Z (end of verification)
- **Tasks:** 2
- **Files changed:** 3, plus this summary

## Accomplishments

- `uv run poe check` exits 0 with 58 passed and 5 import contracts kept.
- `prek run --all-files` shows "Passed" for `uv lock --check`, `ruff check`, `ruff format`, `import contracts`,
  `ty check`, and `pytest`.
- In throwaway clones, a planted import between two sources is refused at commit, and so is a failing test.
- Setup fetches the image into a clone that held a pointer, and can be run again.

## Task Commits

1. **Task 1: A commit runs every check** (TDD)
   - `1f25658` test(01-07): add failing test for a check missing from the commit hooks
   - `b4ee444` feat(01-07): run the checks of poe check on every commit
2. **Task 2: One command sets up a clone**
   - `4aacb17` feat(01-07): add the setup task

`a7a0caf` docs(01-07) recorded the plan as halted while the edit was blocked. This summary replaces that one.

## TDD evidence

The RED run was `uv run --no-sync pytest tests/functional/test_hooks.py --no-cov -q --junitxml=...`: exit 1, 1 test,
1 failed. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK`. The test ran and failed on its assertion, with
all five tasks of `check` (`lint`, `format`, `types`, `imports`, `test`) reported as having no hook.

- **GREEN:** with the hooks in place the test passes and `uv run poe check` exits 0.
- **REFACTOR:** none.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv run poe check && uv run --no-sync prek run --all-files` | exit 0; 58 passed |
| The `feat` commit of Task 1 | ran through the new hooks, all passing; `uv lock --check` had no file to check |
| Clone command 1: setup twice | exit 0: pointer before, image after; LFS hook files unchanged by the second run; `git hook list pre-commit` shows `prek-managed-pre-commit`; tree clean |
| Clone command 2: a contract break | commit refused, `import contracts` Failed (`pytest` failed too) |
| Clone command 3: a failing test | refused without the skip; accepted with `SKIP=pytest,ty`, where `import contracts` Passed and only `ty check` and `pytest` were skipped among the Python hooks with files to check |
| `git lfs ls-files` | lists `docs/assets/kwatz.jpg` |
| `uv run poe --help` | lists `setup` and `check` |
| `--force` in `[tool.poe.tasks]` | none |
| Hooks that `prek.toml` had before | unchanged; only the header comment was rewritten |
| `uv lock --check --offline` with an empty cache | exit 0, so the lock check needed no download for this lockfile (T-01-15) |

The shared `.git/config` and hook files had the same checksum before and after the clone runs.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| prek | `/j178/prek` | local hooks, `pass_filenames`, `SKIP` and `PREK_SKIP`, `prek install` and `--force` |
| poethepoet | `/nat-n/poethepoet` | sequence tasks stop at the first failure |
| Git LFS | `/git-lfs/git-lfs` | `install --local`, `--force`, `pull` |

## Files Created/Modified

- `prek.toml` - the header comment, and a `local` block with the six hooks
- `pyproject.toml` - the `setup` task
- `tests/functional/test_hooks.py` - compares the `check` tasks with the hooks

## Decisions Made

### Decisions to record

For plan 01-08, which writes the records of this phase:

- The Python hooks check the whole tree on every commit (`always_run`, no file names). The reason is that a change to
  `pyproject.toml` alone can break a rule in a file the commit does not touch.
- The consequence in "Issues Encountered", if the owner accepts it.

## Deviations from Plan

**1. The owner made the `prek.toml` edit, not the executor.**

- **Found during:** Task 1
- **Issue:** `Edit` calls on `prek.toml` were refused with "The server-side auto mode classifier gave no verdict". Both
  edits of the first attempt were refused. After the owner approved a retry, the first edit was refused again, and I
  stopped. The file was not written another way.
- **Resolution:** The coordinator reported that the owner applied the change by hand. I compared the diff with the
  intended text, found them the same, and did not edit the file.
- **Committed in:** `b4ee444`

**Total deviations:** 1 (who made the edit). The content is what was intended.

## Issues Encountered

- **Untracked Python files are checked and rewritten at commit.** In a throwaway clone, an untracked `x=1` file was
  reformatted to `x = 1` by an unrelated commit, and `ruff check` refused that commit over the same file. The
  `ruff format` hook showed "Passed" while it rewrote the file. This comes from running Ruff on `.`, as the plan says.
  Nothing was changed for it; the owner may want to.
- A commit can still skip every check with `git commit --no-verify`, or from a clone where setup never ran (T-01-17,
  accepted; CI is in `TODO.md`).

## User Setup Required

Run `uv sync --locked` in the main checkout before its next commit.

## Next Phase Readiness

- 01-08 can start. `README.md` and `TODO.md` were not touched; that plan updates them.
- `requirements-completed` copies the plan's frontmatter. `requirements.ready-ids` reports WORK-03 ready and WORK-04
  blocked by a sibling plan. `REQUIREMENTS.md`, `STATE.md`, `ROADMAP.md`, and `.planning/WINDOWS.md` were not changed
  here.
- `actuals.tokens` is the length of `git diff` over the plan's commits, leaving out `.planning/` (4953 characters),
  divided by 4.

## Self-Check: PASSED

`prek.toml`, `pyproject.toml`, and `tests/functional/test_hooks.py` hold the changes described, and `1f25658`,
`4aacb17`, `a7a0caf`, and `b4ee444` are ancestors of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

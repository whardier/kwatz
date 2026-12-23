---
phase: 01-workspace-and-guardrails
plan: 12
subsystem: testing
tags: [prek, poethepoet, pytest, git-hooks, uv]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "plans 01-09 to 01-11: the merge-commit hooks, the hook parity test, and the draft records"
provides:
  - "A hook test that counts a hook only when nothing on a short list of settings is exceeded"
  - "A documented way out of a merge that was refused after Ruff rewrote a file"
affects: [prek.toml changes, pyproject.toml tool.poe changes]

actuals:
  tokens: 3834
  tasks: 2
  commits: 3
plan_head_before: ff81e11df8ad2f4c6ca705205855fb89847aa90cfd7e95d25a826b0484e6e240
plan_head_after: 1bbc6a5838ac7b138fe88d6bb12f11339ed5d140aa1bc9d955f929646335a683

tech-stack:
  added: []
  patterns: ["A guard lists the settings that are allowed, so that an unknown setting fails it"]

key-files:
  created: []
  modified:
    - tests/functional/test_hooks.py
    - DEVELOPMENT.md
    - knowledge/decisions/2026-12-23-guardrail-self-checks.md
    - knowledge/decisions/2026-12-23-commit-hooks.md
    - knowledge/log.md

key-decisions:
  - "A check hook counts only when it holds no setting but those the test lists, in the hook, in prek.toml, and in [tool.poe] (draft record, the project owner has not been asked)"
  - "The leftover packages of an aborted merge are documented and not controlled (residual risk that nobody has accepted)"

patterns-established:
  - "A new hook setting is added to HOOK_SETTINGS only after someone has checked that it cannot make the hook check less"

requirements-completed: [WORK-03, DOCS-02]

coverage:
  - id: D1
    description: "A setting of a hook, of prek.toml, or of poe that can make a commit check less than `uv run poe check` fails a test, as does a setup task without plain `prek install`"
    requirement: WORK-03
    verification:
      - kind: unit
        ref: "tests/functional/test_hooks.py (9 tests)"
        status: pass
      - kind: other
        ref: "seven one-line edits to the real prek.toml and pyproject.toml in a throwaway clone, each reported by a test (plan Task 1, second verify command)"
        status: pass
    human_judgment: false
  - id: D2
    description: "DEVELOPMENT.md leads out of a refused merge, restores the packages, and lists `git am` among the commands that run no check"
    requirement: DOCS-02
    verification:
      - kind: e2e
        ref: "the documented steps in throwaway clones: a merge refused by Ruff, and an aborted merge that added a package (plan Task 2, second and third verify commands)"
        status: pass
    human_judgment: true
    rationale: "The commands work. Whether a developer can follow the text alone, and whether it warns enough about lost work, is a judgment."
  - id: D3
    description: "Two draft records carry the new facts, limits, and the residual risk"
    requirement: DOCS-02
    verification:
      - kind: other
        ref: "validate.py knowledge --strict and scripts/check-knowledge-attributes.py"
        status: pass
    human_judgment: true
    rationale: "Only the project owner can judge the drafts and accept or reject a limit."

duration: 4min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 12: Weakened hooks and refused merges Summary

**The hook test now counts a hook only when every setting is on a short list, and the guide says how to get out of a
merge that was refused after Ruff rewrote a file.**

## Performance

- **Duration:** about 4 min
- **Started:** 2026-12-23T05:53:14Z
- **Completed:** 2026-12-23T05:57:09Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments

- `unhooked` counts a hook only with `language = "system"`, `always_run`, a written `pass_filenames = false`, both
  stages, and no other setting. A key outside the list at the top of `prek.toml` uncovers every check.
- The test also requires that `[tool.poe]` holds `tasks` only and that `setup` runs plain `prek install`.
- The module docstring says what the comparison cannot see.
- `DEVELOPMENT.md` gives the `git restore <file>` step before `git merge --abort`, the `uv sync --locked` step after it,
  and lists `git am`.

## Task Commits

1. **Task 1, failing tests** - `5225639` (test), with `SKIP=pytest,ty` per D-17
2. **Task 1, fix and draft record** - `a76ecd2` (fix)
3. **Task 2: The guide leads out of a refused merge** - `1bbc6a5` (docs)

## RED and GREEN runs

- **RED:** `uv run --no-sync pytest tests/functional/test_hooks.py --no-cov -q --junitxml=...` gave
  `5 failed, 4 passed`, exit 1. The failures were the `args-added`, `env-added`, `language-pygrep`, and
  `pass-filenames-removed` cases and `test_a_setting_for_every_hook_does_not_count`. Each failed with
  `assert [] == ['lint', 'format', 'types', 'imports', 'test']` (shortened by pytest). The `always-run-removed` and
  `merge-stage-removed` cases passed already, as the plan expected.
- **RED evidence:** `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` (`target_test_failed`) for
  `test_a_setting_for_every_hook_does_not_count`. Semantic assessment: the target ran and failed on its planned
  assertion, with no collection, import, or fixture fault.
- **GREEN:** `9 passed`. `uv run poe check` gave 81 passed, and `prek run --all-files` had no failed hook.
- **Real files:** each of seven edits to `prek.toml` or `pyproject.toml` in a throwaway clone made a test fail, the two
  that the verification report reproduced among them. The unedited files gave `9 passed`.
- **Tracer gate:** the Task 1 verify commands were run again on the committed fix and passed before Task 2.

## Decisions Made

- None beyond the plan. Two drafts that the project owner still has to judge have new text:
  `knowledge/decisions/2026-12-23-guardrail-self-checks.md` and `knowledge/decisions/2026-12-23-commit-hooks.md`
  (human check 2 of the verification report). Both stay `draft`.

## Residual risks that nobody has accepted

- **T-01-32:** after an aborted merge, the checks run with the refused branch's packages and can pass wrongly. The guide
  says to run `uv sync --locked`. Nothing enforces it.
- **T-01-33:** someone stuck in a refused merge can discard their own work to get out. The guide says which files to
  restore and warns against `git restore .`. Nothing enforces it.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] The guide names renamed files too**
- **Found during:** Task 2
- **Issue:** The plan's wording had the guide say that the rewritten files show as `MM` or `AM`. A renamed file that was
  rewritten shows as `RM`.
- **Fix:** Tried it in a scratch repository, with a hand edit standing in for Ruff's rewrite: the abort failed with
  `not uptodate`, and worked after `git restore`. The guide now names `MM`, `AM`, and `RM`.
- **Files modified:** `DEVELOPMENT.md`
- **Committed in:** `1bbc6a5`

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** One more status code in the guide. No other change in scope.

## Issues Encountered

None.

## Known Stubs

None.

## Library documentation

Looked up in Context7 while planning:

- prek, `/j178/prek`
- Git, `/git/htmldocs`
- uv, `/astral-sh/uv`
- poethepoet, `/nat-n/poethepoet`

Added during execution:

- prek, `/j178/prek`: `SKIP` and `PREK_SKIP`, both named in the module docstring.
- pytest, `/pytest-dev/pytest` (version 9): `testpaths` and `PYTEST_ADDOPTS`, named in the docstring and the record.

No lookup failed. The effect of `language = "pygrep"` comes from the planner's run, not from documentation, and the `RM`
status from the scratch run above.

## User Setup Required

None.

## Next Phase Readiness

- Truth 30 of `01-VERIFICATION.md` now has a test for each known way around it.
- The requirement rows for WORK-03 and DOCS-02 were not marked: `requirements.ready-ids` returns none for a gap-closure
  plan.
- The five human verification items of the report are still open.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

## Self-Check: PASSED

The three commits are ancestors of HEAD, and the changed files exist.

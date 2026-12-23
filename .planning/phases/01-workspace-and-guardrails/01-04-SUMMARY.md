---
phase: 01-workspace-and-guardrails
plan: 04
subsystem: infra
tags: [import-linter, uv, hatch-vcs, workspace, jira, confluence]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plan 02: kwatz-ingest-github, the packages layers contract, and the rejected and allowed contract tests"
provides:
  - "kwatz-ingest-jira-cloud and kwatz-ingest-confluence-cloud, versioned from their own tags, on kwatz-core~=0.1"
  - "The three source packages on one layer of the packages contract, unable to import each other"
  - "A rejected contract case for each of the six ordered pairs of sources"
affects: [01-05, 01-06, 01-07, 01-08, phase-10]

actuals:
  tokens: 2747
  tasks: 2
  commits: 4
plan_head_before: 4c6a34a9bb05900e8b39dfcb1e9e53e99e9cf9ffcdf505a9daf4ef2dccca4328
plan_head_after: d3680e1d34e788849659a07460b101ee97b6e6c60d7f17a928810f2df6d5963e

tech-stack:
  added: []
  patterns:
    - "Packages that must stay independent share one layer string, separated by |"
    - "The root lists of import packages are written one name per line"

key-files:
  created:
    - packages/kwatz-ingest-jira-cloud/pyproject.toml
    - packages/kwatz-ingest-jira-cloud/src/kwatz_ingest_jira_cloud/__init__.py
    - packages/kwatz-ingest-jira-cloud/tests/unit/test_package.py
    - packages/kwatz-ingest-confluence-cloud/pyproject.toml
    - packages/kwatz-ingest-confluence-cloud/src/kwatz_ingest_confluence_cloud/__init__.py
    - packages/kwatz-ingest-confluence-cloud/tests/unit/test_package.py
  modified:
    - pyproject.toml
    - uv.lock
    - tests/functional/test_contracts.py

key-decisions:
  - "The packages follow kwatz-ingest-github; no outside package was added and no shared Atlassian package was created"

patterns-established:
  - "A new source package joins the source layer string of the packages contract"

requirements-completed: [WORK-01, WORK-02]

coverage:
  - id: D1
    description: "No source package may import another, in any of the six directions"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[github-imports-jira]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[jira-imports-github]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[jira-imports-confluence]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[confluence-imports-jira]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[github-imports-confluence]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[confluence-imports-github]"
        status: pass
    human_judgment: false
  - id: D2
    description: "uv sync installs all three source packages, each with its own version and a kwatz-core~=0.1 requirement"
    requirement: "WORK-01"
    verification:
      - kind: integration
        ref: "packages/kwatz-ingest-jira-cloud/tests/unit/test_package.py#test_package_imports"
        status: pass
      - kind: integration
        ref: "packages/kwatz-ingest-confluence-cloud/tests/unit/test_package.py#test_package_imports"
        status: pass
      - kind: manual_procedural
        ref: "scratch clone with tags core v0.7.0, github v0.1.0, jira v0.2.0, confluence v0.3.0, and v9.9; uv sync --locked installed those versions; uv pip check passed; both built wheels have Requires-Dist: kwatz-core~=0.1"
        status: pass
    human_judgment: false

duration: 2min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 04: Atlassian Source Packages Summary

**`kwatz-ingest-jira-cloud` and `kwatz-ingest-confluence-cloud` join the workspace, and the three source packages are
now kept apart by the `packages` import contract**

## Performance

- **Duration:** about 2 min from the recorded start, after the required reading
- **Started:** 2026-12-23T00:55:55Z
- **Completed:** 2026-12-23T00:57:40Z
- **Tasks:** 2
- **Files changed:** 15

## Accomplishments

- `uv lock --check && uv run poe check` exits 0 with 26 passed, and `lint-imports` prints
  `Contracts: 4 kept, 0 broken.`
- Each of the six source-to-source imports is rejected.
- The `uv.lock` diff adds the two new members and no other package.

## Task Commits

1. **Task 1: Jira Cloud joins, and GitHub may not import it** (TDD)
   - `66112f9` test(01-04): add failing test for GitHub importing the Jira source
   - `93bff44` feat(01-04): add kwatz-ingest-jira-cloud and keep the sources independent
2. **Task 2: Confluence Cloud joins, and no source may import it** (TDD)
   - `6124086` test(01-04): add failing test for Jira importing the Confluence source
   - `d3680e1` feat(01-04): add kwatz-ingest-confluence-cloud to the independent sources

## TDD evidence

Each RED run was `uv run pytest tests/functional/test_contracts.py --no-cov -q --junitxml=...`.
`gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for both.

| Task | Target case | RED result | Semantic assessment |
|---|---|---|---|
| 1 | `github-imports-jira` | exit 1, 1 failed, 12 passed | The case ran and failed on `returncode == 1`: the `packages` contract was KEPT because it did not know the Jira package |
| 2 | `jira-imports-confluence` | exit 1, 1 failed, 14 passed | The same assertion, with the Confluence package unknown to the contract |

- **GREEN:** after each `feat` commit's change, `uv run poe check` exited 0.
- **REFACTOR:** none.
- The other four cases were added after their packages were registered, so they have no RED run. To show that they
  test the bar, `|` was replaced by `:` for one run: all six source-to-source cases failed (6 failed, 12 passed). The
  file was then restored.
- The `test` commits needed no `SKIP=pytest,ty` (D-17): `prek.toml` has no such hooks yet.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv lock --check && uv run poe check` | exit 0, 26 passed |
| `uv run lint-imports` | 4 kept, 0 broken |
| `git ls-files` on both new `tests/` trees | a file in `unit/`, `integration/`, and `functional/` |
| Each new `pyproject.toml` | its own name in the project name, `tag-pattern`, and `--match`; no copied name |
| `uv.lock` diff | adds the two workspace members only |

## Actuals

`actuals.tokens` is the length of `git diff` over the four commits (10987 characters) divided by 4, the method plans
01 and 02 used.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| import-linter | `/import-linter/import-linter` | independent siblings on one layer (`\|`) and non-independent ones (`:`) |

The ID is the one plan 02 recorded. The pages returned are from the project's main branch; the installed version is
2.18. The new packages use no setting that plans 01 and 02 had not looked up.

## Files Created/Modified

- `packages/kwatz-ingest-jira-cloud/` - metadata, `__init__.py`, `py.typed`, smoke test, `.gitkeep` files
- `packages/kwatz-ingest-confluence-cloud/` - the same
- `pyproject.toml` - both packages in the five root lists; the source layer separated by `|`; a comment saying so
- `uv.lock` - the two new members
- `tests/functional/test_contracts.py` - six rejected cases

## Decisions Made

None beyond the plan. `knowledge/decisions/2026-12-22-project-layout.md` already says capability packages do not import
each other.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] Cases for GitHub and Confluence importing each other**
- **Found during:** Task 2
- **Issue:** The threat register (T-01-09) asks for a rejected case per pair direction. The task behaviors list four of
  the six; neither direction between GitHub and Confluence had one.
- **Fix:** Added `github-imports-confluence` and `confluence-imports-github`.
- **Files modified:** `tests/functional/test_contracts.py`
- **Verification:** Both pass, and both fail when the bar is replaced by `:`.
- **Committed in:** `d3680e1`

---

**Total deviations:** 1 auto-fixed (1 missing critical)
**Impact on plan:** Two more test cases. No change to the packages or the contract.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Four packages are in the workspace. Plans 05 and 06 add to the same root lists, now one name per line. A storage
  package joins the source layer string; `server` and `cli` go on a layer above it.
- `requirements-completed` above copies the plan's frontmatter, as the template asks. `requirements.ready-ids` reports
  WORK-01 and WORK-02 blocked by sibling plans, so neither was marked complete and `REQUIREMENTS.md` is unchanged.

## Self-Check: PASSED

The twelve created files exist, and `66112f9`, `93bff44`, `6124086`, and `d3680e1` are ancestors of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

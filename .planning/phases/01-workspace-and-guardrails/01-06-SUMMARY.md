---
phase: 01-workspace-and-guardrails
plan: 06
subsystem: infra
tags: [import-linter, deptry, uv, hatch-vcs, workspace, cli]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plan 05: six packages, the three-layer packages contract, and the contract tests"
  - phase: 01-workspace-and-guardrails
    provides: "Plan 03: the root conftest.py and the test run guards"
provides:
  - "kwatz-cli, the seventh package, on the top layer beside kwatz-server"
  - "Import contract cli-is-a-client"
  - "tests/functional/test_workspace.py, which fails when a package is left out of the root settings"
  - "tests/functional/test_dependencies.py, which runs deptry once per package"
affects: [01-07, 01-08, phase-04]

actuals:
  tokens: 2985
  tasks: 3
  commits: 6
plan_head_before: 74bbc5cdf040d5ff2d45b9466b0a6db486a0101c693feec6665f50d647c53b69
plan_head_after: 9a7139013dfb47657c9aec97f68c549894608cb8e2bdd51711fc0c9f776ab379

tech-stack:
  added: []
  patterns:
    - "A new package is named in five root lists; a new adapter is also named in cli-is-a-client"
    - "Each package declares what it imports, checked by deptry from a test"

key-files:
  created:
    - packages/kwatz-cli/pyproject.toml
    - packages/kwatz-cli/src/kwatz_cli/__init__.py
    - packages/kwatz-cli/tests/unit/test_package.py
    - tests/functional/test_workspace.py
    - tests/functional/test_dependencies.py
  modified:
    - pyproject.toml
    - uv.lock
    - tests/functional/test_contracts.py

key-decisions:
  - "test_workspace.py also checks the CLI's forbidden list against packages/, so a new adapter cannot be left off it"

patterns-established:
  - "An entry point other than the server reaches the store and the sources only through the server"

requirements-completed: [WORK-01, WORK-02, WORK-05]

coverage:
  - id: D1
    description: "A clean clone and one uv sync install all seven packages, each versioned from its own tags"
    requirement: "WORK-01"
    verification:
      - kind: other
        ref: "scratch clone with one tag per package and a v1.0 tag; uv sync --locked; each of the 7 installed versions matched its own tag; poe check there gave 56 passed"
        status: pass
      - kind: integration
        ref: "tests/functional/test_workspace.py#test_package_is_versioned_from_its_own_tags"
        status: pass
    human_judgment: false
  - id: D2
    description: "A package left out of the root settings fails a test"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_workspace.py#test_root_settings_name_every_package"
        status: pass
      - kind: integration
        ref: "tests/functional/test_workspace.py#test_the_cli_is_barred_from_every_adapter"
        status: pass
    human_judgment: false
  - id: D3
    description: "The CLI may import the core, and may not import the server, a source, or storage"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[cli-imports-storage]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[cli-imports-server]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contracts_allow[cli-imports-core]"
        status: pass
    human_judgment: false
  - id: D4
    description: "A package that imports a Kwatz package or an outside library it does not declare fails a test"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_dependencies.py#test_an_undeclared_import_is_reported"
        status: pass
      - kind: integration
        ref: "tests/functional/test_dependencies.py#test_package_imports_only_what_it_declares"
        status: pass
    human_judgment: false
  - id: D5
    description: "The import of httpx or a fork of it is banned in kwatz-cli too"
    requirement: "WORK-05"
    verification:
      - kind: integration
        ref: "tests/functional/test_workspace.py#test_root_settings_name_every_package"
        status: pass
    human_judgment: false

duration: 5min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 06: CLI Package and Undeclared Imports Summary

**`kwatz-cli` completes the seven packages as a client of the server, and tests now catch a package left out of the
root settings and an import that no package declares**

**WORK-05:** import ban done, aiohttp use deferred to Phase 4.

## Performance

- **Duration:** about 5 min from the recorded start, after the required reading
- **Started:** 2026-12-23T01:01:49Z
- **Completed:** 2026-12-23T01:07:00Z
- **Tasks:** 3
- **Files changed:** 11

## Accomplishments

- `uv lock --check && uv run poe check` exits 0 with 57 passed, and `lint-imports` prints
  `Contracts: 5 kept, 0 broken.`
- A clean clone installs all seven packages, each with the version from its own tags, and `uv pip check` passes there.
- The CLI cannot import storage or a source, and can import the core.
- An undeclared `kwatz_ingest_github` is reported as DEP003 and an undeclared `aiohttp` as DEP001.
- The `uv.lock` diff adds `kwatz-cli` and no other package.

## Task Commits

1. **Task 1: The seventh package, and a test that no package is forgotten** (TDD)
   - `84672d5` test(01-06): add failing test for a package missing from the root settings
   - `c68e040` feat(01-06): register kwatz-cli in the root settings
2. **Task 2: The CLI is a client** (TDD)
   - `eef6ca7` test(01-06): add failing test for the CLI importing storage or a source
   - `9cc5491` feat(01-06): keep the CLI a client of the server
3. **Task 3: An undeclared import fails a test**
   - `e3003f7` test(01-06): fail on an import that a package does not declare

**Deviation:** `9a71390` test(01-06): fail when an adapter is left off the CLI's forbidden list

## TDD evidence

Each RED run was `uv run pytest <file> --no-cov -q --junitxml=...`. `gsd_run check tdd-red-evidence` returned
`RED_EVIDENCE_OK` for both.

| Task | Target case | RED result | Semantic assessment |
|---|---|---|---|
| 1 | `test_root_settings_name_every_package` | exit 1, 1 failed, 7 passed | The test ran and failed on its comparison: `kwatz_cli` was in `packages/` and missing from the root lists |
| 2 | `test_import_contract_rejects[cli-imports-storage]` | exit 1, 4 failed, 24 passed | `lint-imports` reported no contract `cli-is-a-client`, so the planted module was not named. The other three failures are the source cases, for the same reason |

- For Task 2, a separate run of all four contracts with the storage import planted exited 0, so nothing rejected it
  before the new contract.
- **GREEN:** after each `feat` commit's change, `uv run poe check` exited 0.
- **REFACTOR:** none.
- Task 3 has no RED commit, as the plan says: no package broke the rule. The planted imports show the check works.
- `test_the_cli_is_barred_from_every_adapter` passed when written. In a scratch copy with
  `kwatz_storage_filesystem` removed from the forbidden list, it failed.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv lock --check && uv run poe check` | exit 0, 57 passed |
| `uv run lint-imports` | 5 kept, 0 broken |
| Clean-clone command of Task 1 | exit 0 |
| `git ls-files` on each package's `tests/unit`, `integration`, `functional` | all 21 hold a tracked file |
| `tests/functional/test_dependencies.py` alone | 9 passed |
| `deptry` in the root dev group, and in no package | `deptry~=0.25.0`; no match under `packages/` |

## Actuals

`actuals.tokens` is the length of `git diff` over the six commits (11939 characters) divided by 4, the method the
earlier plans of this phase used.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| deptry | `/osprey-oss/deptry` | `--config`, `--ignore`, rules DEP001 to DEP003 |
| import-linter | `/import-linter/import-linter` | the `forbidden` contract's keys and its check of indirect imports |

Context7 served the current documentation for both, not an index of the installed versions (deptry 0.25.1,
import-linter 2.18). The package metadata repeats keys that plans 01 to 05 looked up, so they were not looked up again.

## Files Created/Modified

- `packages/kwatz-cli/` - metadata with no dependencies, `__init__.py`, `py.typed`, smoke test, `.gitkeep` files
- `pyproject.toml` - `kwatz_cli` in the five root lists and on the top layer; the `cli-is-a-client` contract
- `uv.lock` - the new member
- `tests/functional/test_contracts.py` - five rejected cases and one allowed case
- `tests/functional/test_workspace.py` - three tests of the root settings and the package version settings
- `tests/functional/test_dependencies.py` - deptry per package, and two planted imports

## Decisions Made

None that need a new record. `knowledge/decisions/2026-12-23-undeclared-imports.md` and
`knowledge/decisions/2026-12-23-cli-dependencies.md` already hold D-13 and D-14.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] A rejected case for each source imported by the CLI**
- **Found during:** Task 2
- **Issue:** The plan's truths say a CLI import of a source is rejected, and its behaviors plant only storage.
- **Fix:** Added `cli-imports-github`, `cli-imports-jira`, and `cli-imports-confluence`.
- **Files modified:** `tests/functional/test_contracts.py`
- **Verification:** The three failed before the contract and pass with it.
- **Committed in:** `eef6ca7`

**2. [Rule 2 - Missing Critical] A test that the CLI's forbidden list names every adapter**
- **Found during:** after Task 3
- **Issue:** `cli-is-a-client` adds a sixth list kept by hand. The `packages` contract lets the CLI import any adapter,
  so a new adapter left off the list would be open to the CLI with every test passing (T-01-12, T-01-14).
- **Fix:** `test_the_cli_is_barred_from_every_adapter` compares the list with every directory under `packages/` except
  core, server, and CLI. A later package that the CLI is meant to import has to be added to those exceptions.
- **Files modified:** `tests/functional/test_workspace.py`
- **Verification:** Passes on the tree; fails in a scratch copy with one adapter removed from the list.
- **Committed in:** `9a71390`

---

**Total deviations:** 2 auto-fixed (2 missing critical)
**Impact on plan:** Four more test cases. No change to the packages or the contract the plan describes.

## Issues Encountered

- One of my evidence commands began with a stray `cat` that waited on input. I stopped that process, and the rest of
  the command ran. Nothing in the repository was affected.
- deptry writes colour codes even when its output is captured. The planted-import test matches the quoted module name,
  which holds none.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All seven packages of D-01 are in the workspace.
- `kwatz-cli` declares no dependency. The change that first imports `kwatz_core` there adds `kwatz-core~=0.1` and the
  workspace source; `test_dependencies.py` fails if it does not.
- The CLI has no console script. The first command comes in Phase 4.
- `requirements.ready-ids` reports WORK-01, WORK-02, and WORK-05 ready. `REQUIREMENTS.md` was not changed here; the
  orchestrator settles shared requirements on the merged tree. WORK-05 is only half met: see the line at the top.

## Self-Check: PASSED

The five created files with content exist, and `84672d5`, `c68e040`, `eef6ca7`, `9cc5491`, `e3003f7`, and `9a71390` are
ancestors of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

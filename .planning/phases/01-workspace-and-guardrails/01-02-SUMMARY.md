---
phase: 01-workspace-and-guardrails
plan: 02
subsystem: infra
tags: [import-linter, uv, hatch-vcs, hexagonal, workspace]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plan 01: the virtual root, kwatz-core, and the run_contracts test helper"
provides:
  - "kwatz_core.domain and kwatz_core.use_cases, with their unit test directories"
  - "kwatz-ingest-github, the first adapter package, depending on kwatz-core~=0.1 through the workspace"
  - "Import contracts core-layers, core-no-outside-libraries, and packages, each with a rejected case"
  - "test_import_contracts_allow, which runs every contract over an import that must pass"
affects: [01-03, 01-04, 01-05, 01-06, 01-07, 01-08]

actuals:
  tokens: 2195
  tasks: 2
  commits: 4
plan_head_before: ef9b5fa01e5a5553c0c54f96e8b9eed1bf9097106866ee766c5e50df3806dbc5
plan_head_after: 70e1ed3c19978ce6a31ca1250e73aa575f7e47015f45e1318047f0f53177eed4

tech-stack:
  added: []
  patterns:
    - "A new package goes into root_packages, the packages layers contract, no-httpx source_modules, typeguard-packages, and coverage source"
    - "Each new contract gets a rejected case that names its id, and the allowed cases run every contract"

key-files:
  created:
    - packages/kwatz-core/src/kwatz_core/domain/__init__.py
    - packages/kwatz-core/src/kwatz_core/use_cases/__init__.py
    - packages/kwatz-ingest-github/pyproject.toml
    - packages/kwatz-ingest-github/src/kwatz_ingest_github/__init__.py
    - packages/kwatz-ingest-github/tests/unit/test_package.py
  modified:
    - pyproject.toml
    - uv.lock
    - tests/functional/test_contracts.py

key-decisions:
  - "The package and the contracts follow research Patterns 1 and 3; no outside package was added"

patterns-established:
  - "An adapter package sits above kwatz_core in the packages layers contract"

requirements-completed: [WORK-01, WORK-02]

coverage:
  - id: D1
    description: "A domain module importing a use case is rejected, and a use case importing the domain passes"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[domain-imports-use-cases]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contracts_allow[use-cases-import-domain]"
        status: pass
    human_judgment: false
  - id: D2
    description: "kwatz-core importing pydantic is rejected"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[core-imports-pydantic]"
        status: pass
    human_judgment: false
  - id: D3
    description: "kwatz-core importing an adapter package is rejected, under TYPE_CHECKING too, and the adapter may import the core"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[core-imports-adapter]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[core-imports-adapter-for-typing]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contracts_allow[adapter-imports-core]"
        status: pass
    human_judgment: false
  - id: D4
    description: "uv sync installs kwatz-ingest-github beside kwatz-core, each versioned from its own tags, and the built wheel requires kwatz-core~=0.1"
    requirement: "WORK-01"
    verification:
      - kind: integration
        ref: "packages/kwatz-ingest-github/tests/unit/test_package.py#test_package_imports"
        status: pass
      - kind: manual_procedural
        ref: "clone with tags kwatz-ingest-github/v0.1.0, kwatz-core/v0.7.0, v9.9; uv sync --locked installed 0.1.0 and 0.7.0"
        status: pass
      - kind: other
        ref: "uv build --package kwatz-ingest-github --wheel; METADATA has Requires-Dist: kwatz-core~=0.1"
        status: pass
    human_judgment: false

duration: 2min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 02: Core Rules and First Adapter Summary

**The core now rejects an adapter, an outside library, and a reversed layer direction, each with a test, and
`kwatz-ingest-github` installs with the workspace as the first adapter**

## Performance

- **Duration:** about 2 min from the recorded start, after the required reading
- **Started:** 2026-12-23T00:52:17Z
- **Completed:** 2026-12-23T00:54Z
- **Tasks:** 2
- **Files changed:** 13

## Accomplishments

- `lint-imports` prints `Contracts: 4 kept, 0 broken.`
- `uv run poe check` exits 0 with 14 passed, and `uv lock --check` exits 0.
- The `uv.lock` diff adds the `kwatz-ingest-github` member and no other package.

## Task Commits

1. **Task 1: The core's layers and libraries are fenced** (TDD)
   - `cf67916` test(01-02): add failing tests for the core layer and library contracts
   - `3966a70` feat(01-02): fence the core's layers and libraries
2. **Task 2: The first source package, which the core may not import** (TDD)
   - `4af9143` test(01-02): add failing tests for the core importing an adapter
   - `70e1ed3` feat(01-02): add kwatz-ingest-github and stop the core importing it

## TDD evidence

Each RED run was `uv run pytest tests/functional/test_contracts.py --no-cov -q --junitxml=...`.
`gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for all four rejected cases.

| Task | RED result | Semantic assessment |
|---|---|---|
| 1 | exit 1, 2 failed, 7 passed | `domain-imports-use-cases` and `core-imports-pydantic` ran and failed on the assertion for `planted`, with `Could not find contract` for `core-layers` and `core-no-outside-libraries` |
| 2 | exit 1, 2 failed, 9 passed | `core-imports-adapter` and `core-imports-adapter-for-typing` ran and failed on the same assertion, with `Could not find contract 'packages'` |

- **GREEN:** after each `feat` commit's change, `uv run poe check` exited 0.
- **REFACTOR:** none.
- The allowed case `use-cases-import-domain` passed from the start, as the plan expects. `adapter-imports-core` was
  added with the package, so it has no RED run.
- The `test` commits needed no `SKIP=pytest,ty` (D-17): `prek.toml` has no such hooks yet.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv lock --check && uv run poe check` | exit 0, 14 passed |
| `uv run lint-imports` | 4 kept, 0 broken |
| `uv run pytest tests/functional/test_contracts.py --no-cov -q -k "domain or core"` (after Task 1) | 3 passed |
| `git ls-files packages/kwatz-core/tests/unit` | a file in `domain/` and in `use_cases/` |
| `git ls-files packages/kwatz-ingest-github/tests` | a file in `unit/`, `integration/`, and `functional/` |
| `tag-pattern`, `--match`, `dependencies` of the new package | as the plan states |

## Actuals

`actuals.tokens` is the length of `git diff` over the four commits (8779 characters) divided by 4, the method plan 01
used.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| import-linter | `/import-linter/import-linter` | `layers` with `containers`, `forbidden`, external packages |
| uv | `/astral-sh/uv` | workspace sources with `workspace = true` |

The import-linter pages returned were from v2.17; the installed version is 2.18. The other settings of the new
package repeat those of `kwatz-core`, looked up for plan 01.

## Files Created/Modified

- `packages/kwatz-core/src/kwatz_core/domain/`, `use_cases/` - the two layers, a docstring each
- `packages/kwatz-core/tests/unit/domain/`, `use_cases/` - `.gitkeep`
- `packages/kwatz-ingest-github/` - metadata, `__init__.py`, `py.typed`, smoke test, `.gitkeep` files
- `pyproject.toml` - three contracts; the new package in the four lists
- `uv.lock` - the new member
- `tests/functional/test_contracts.py` - four rejected cases and `test_import_contracts_allow`

## Decisions Made

None beyond the plan. `knowledge/decisions/2026-12-23-import-contracts.md` (draft) already covers the contracts.

## Decisions to record

No decision was made here. One point is open for the project owner, from the plan's flagged assumptions: an import
through `importlib.import_module` is caught by neither the package contracts nor the core contracts. The owner
accepted that limit for the `httpx` ban (D-16) and has not been asked about it for these rules.

## Deviations from Plan

None - plan executed as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plans 04 to 06 add their packages to the `packages` contract and the four lists. Siblings go on one layer line,
  separated by `|`.
- The repository has no tags, so a package builds as `0.1.devN`, below `~=0.1`. The plan expects `uv pip check` to
  report that until the core's first tag; it is not one of the checks and was run only in the tagged clone, where it
  passed.

## Self-Check: PASSED

The five created files and this summary exist, and `cf67916`, `3966a70`, `4af9143`, and `70e1ed3` are ancestors of
HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

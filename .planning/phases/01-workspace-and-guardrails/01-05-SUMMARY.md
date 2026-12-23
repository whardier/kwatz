---
phase: 01-workspace-and-guardrails
plan: 05
subsystem: infra
tags: [import-linter, uv, hatch-vcs, workspace, storage, server]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plan 04: the three source packages on one layer of the packages contract, and the contract tests"
provides:
  - "kwatz-storage-filesystem, on the adapter layer, unable to import a source or be imported by one"
  - "kwatz-server, the top layer of the packages contract, declaring core and all four adapters at ~=0.1"
affects: [01-06, 01-07, 01-08, phase-04]

actuals:
  tokens: 2669
  tasks: 2
  commits: 4
plan_head_before: 4d9976bcf07b7b7f8b1d56e0d010a36ba37cd0f515b1fb7a430ec0b92fadeac0
plan_head_after: a4f492e6d3a0425c5471a6e4fdabd74de686b1ef116c74006c4724e39299db36

tech-stack:
  added: []
  patterns:
    - "Adapters of any area share one layer string of the packages contract, so none may import another"
    - "The server is the only layer above the adapters"

key-files:
  created:
    - packages/kwatz-storage-filesystem/pyproject.toml
    - packages/kwatz-storage-filesystem/src/kwatz_storage_filesystem/__init__.py
    - packages/kwatz-storage-filesystem/tests/unit/test_package.py
    - packages/kwatz-server/pyproject.toml
    - packages/kwatz-server/src/kwatz_server/__init__.py
    - packages/kwatz-server/tests/unit/test_package.py
  modified:
    - pyproject.toml
    - uv.lock
    - tests/functional/test_contracts.py

key-decisions:
  - "The packages follow kwatz-ingest-github; no outside package, FastAPI dependency, or console script was added"

patterns-established:
  - "A new adapter package joins the source layer string; a new entry point goes above it"

requirements-completed: [WORK-01, WORK-02]

coverage:
  - id: D1
    description: "Sources and storage cannot import each other, even inside a function"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[source-imports-storage-in-a-function]"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[storage-imports-source]"
        status: pass
    human_judgment: false
  - id: D2
    description: "Nothing below the server may import it"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects[storage-imports-server]"
        status: pass
      - kind: other
        ref: "one-off probe: core, the three sources, and storage importing kwatz_server each exit 1"
        status: pass
    human_judgment: false
  - id: D3
    description: "The server may import every adapter and declares each at ~=0.1"
    requirement: "WORK-02"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contracts_allow[server-imports-adapter]"
        status: pass
      - kind: other
        ref: "one-off probe: kwatz_server importing core and each of the four adapters exits 0"
        status: pass
      - kind: other
        ref: "uv build --package kwatz-server --wheel: five Requires-Dist lines, each ~=0.1"
        status: pass
    human_judgment: false
  - id: D4
    description: "uv sync installs all six packages, each with its own version"
    requirement: "WORK-01"
    verification:
      - kind: integration
        ref: "packages/kwatz-storage-filesystem/tests/unit/test_package.py#test_package_imports"
        status: pass
      - kind: integration
        ref: "packages/kwatz-server/tests/unit/test_package.py#test_package_imports"
        status: pass
      - kind: manual_procedural
        ref: "scratch clone with one tag per package; uv sync --locked installed those versions, uv pip check passed, 6 package tests passed"
        status: pass
    human_judgment: false

duration: 2min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 05: Storage and Server Packages Summary

**`kwatz-storage-filesystem` sits beside the sources and `kwatz-server` above all of them, so sources and storage meet
only in the server**

## Performance

- **Duration:** about 2 min from the recorded start, after the required reading
- **Started:** 2026-12-23T00:58:22Z
- **Completed:** 2026-12-23T01:00:20Z (end of verification)
- **Tasks:** 2
- **Files changed:** 15

## Accomplishments

- `uv lock --check && uv run poe check` exits 0 with 32 passed, and `lint-imports` prints
  `Contracts: 4 kept, 0 broken.`
- A source importing storage inside a function is rejected, and so is storage importing a source or the server.
- The `packages` contract has three layers: `kwatz_server`, then the four adapters, then `kwatz_core`.
- The `uv.lock` diff adds the two new workspace members and no other package.

## Task Commits

1. **Task 1: Storage joins, apart from every source** (TDD)
   - `5ca90d7` test(01-05): add failing test for a source importing storage
   - `35c6609` feat(01-05): add kwatz-storage-filesystem beside the sources
2. **Task 2: The server sits on top and may compose every adapter** (TDD)
   - `aa08930` test(01-05): add failing test for storage importing the server
   - `a4f492e` feat(01-05): add kwatz-server as the top layer over every adapter

## TDD evidence

Each RED run was `uv run pytest tests/functional/test_contracts.py --no-cov -q --junitxml=...`.
`gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for both.

| Task | Target case | RED result | Semantic assessment |
|---|---|---|---|
| 1 | `source-imports-storage-in-a-function` | exit 1, 1 failed, 18 passed | The case ran and failed on `returncode == 1`: the `packages` contract was KEPT because it did not know the storage package |
| 2 | `storage-imports-server` | exit 1, 1 failed, 20 passed | The same assertion, with the server unknown to the contract |

- **GREEN:** after each `feat` commit's change, `uv run poe check` exited 0.
- **REFACTOR:** none.
- `storage-imports-source` and `server-imports-adapter` were added after their packages were registered, so they have
  no RED run. To show that the storage cases test the bar, `|` was replaced by `:` for one run: both storage cases
  that existed then failed. The file was then restored.
- The `test` commits needed no `SKIP=pytest,ty` (D-17): `prek.toml` has no such hooks yet.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv lock --check && uv run poe check` | exit 0, 32 passed |
| `uv run lint-imports` | 4 kept, 0 broken |
| `git ls-files` on both new `tests/` trees | a file in `unit/`, `integration/`, and `functional/` |
| Storage `pyproject.toml` | its own name in the project name, `tag-pattern`, and `--match`; no `kwatz-ingest-github` |
| Server `pyproject.toml` | five dependencies ending in `~=0.1`, the same five names with `workspace = true` |
| `uv.lock` diff | adds the two workspace members only |

## Actuals

`actuals.tokens` is the length of `git diff` over the four commits (10676 characters) divided by 4, the method the
earlier plans of this phase used.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| import-linter | `/import-linter/import-linter` | layer order, and independent siblings on one layer (`\|`) |
| uv | `/astral-sh/uv` | a member depending on other members through `[tool.uv.sources]` with `workspace = true` |

Context7 has no index for import-linter 2.18 and served the current documentation. The new packages use no key that
the earlier plans had not used, so nothing else was looked up.

## Files Created/Modified

- `packages/kwatz-storage-filesystem/` - metadata, `__init__.py`, `py.typed`, smoke test, `.gitkeep` files
- `packages/kwatz-server/` - the same, with five workspace dependencies
- `pyproject.toml` - both packages in the root lists; storage on the adapter layer; the server as the top layer
- `uv.lock` - the two new members
- `tests/functional/test_contracts.py` - three rejected cases and one allowed case

## Decisions Made

None beyond the plan. `knowledge/decisions/2026-12-22-project-layout.md` already records the packages and that the
server holds the composition root.

## Deviations from Plan

None - plan executed as written.

## Issues Encountered

This repository has no version tags, so the members are versioned `0.1.devN`, which is below `0.1` and outside
`~=0.1`. `uv pip check` in the worktree reports those ranges as unmet. `uv sync` does not check them between workspace
members, so nothing fails. In a scratch clone with one tag per package, `uv pip check` passed. This began with the
earlier packages; nothing was changed for it.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Six packages are in the workspace. `kwatz-cli` is the one left of D-01; as an entry point it goes above the adapter
  layer.
- A built wheel of any member needs `kwatz-core` 0.1 or later, so `kwatz-core/v0.1.0` or a later tag has to exist
  before one can be installed outside the workspace.
- `requirements-completed` above copies the plan's frontmatter, as the template asks. It does not by itself mean
  WORK-01 and WORK-02 are complete: `requirements.ready-ids` reports both blocked by sibling plans, so
  `REQUIREMENTS.md` is unchanged.

## Self-Check: PASSED

The six created files with content exist, and `5ca90d7`, `35c6609`, `aa08930`, and `a4f492e` are ancestors of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

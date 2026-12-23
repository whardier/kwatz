---
phase: 01-workspace-and-guardrails
plan: 01
subsystem: infra
tags: [uv, hatch-vcs, import-linter, ruff, ty, pytest, poethepoet, workspace]

requires: []
provides:
  - "Virtual uv workspace root with one lockfile, shared tool settings, and poe tasks"
  - "kwatz-core package, versioned from its own kwatz-core/v tags"
  - "httpx ban: no-httpx import contract in package code, Ruff TID251 everywhere"
  - "tests/functional/test_contracts.py with the run_contracts helper that later plans extend"
  - "`uv run poe check` passing over the whole repository"
affects: [01-02, 01-03, 01-04, 01-05, 01-06, 01-07, 01-08]

actuals:
  tokens: 31502
  tasks: 3
  commits: 4
plan_head_before: 38539d1c0504e4daeec0d6b9ec87d44dee6794dd8ef496e3f9ee4b42501ad59f
plan_head_after: 278d0b602dbfd58c2f623d81394eee6205543f0db0d5e35080769af07b73a046

tech-stack:
  added: [deptry, hypothesis, import-linter, poethepoet, prek, pytest, pytest-asyncio, pytest-cov, pytest-socket, ruff, ty, typeguard, hatchling, hatch-vcs, setuptools-scm]
  patterns:
    - "Each list of import packages in the root settings holds only packages that exist"
    - "A contract case names the contract id it expects to break and runs over a copy of the workspace"
    - "Member tests live in packages/<name>/tests/{unit,integration,functional}, with no __init__.py"

key-files:
  created:
    - pyproject.toml
    - uv.lock
    - .python-version
    - packages/kwatz-core/pyproject.toml
    - packages/kwatz-core/src/kwatz_core/__init__.py
    - packages/kwatz-core/tests/unit/test_package.py
    - tests/functional/test_contracts.py
  modified:
    - scripts/check-knowledge-attributes.py
    - scripts/skill-drift.py

key-decisions:
  - "The settings follow the research patterns, checked against current documentation and by running them; no dependency beyond the owner-approved list was added"

patterns-established:
  - "uv run poe check is the one command for lint, format, type check, import contracts, and tests"

requirements-completed: [WORK-01, WORK-02, WORK-03, WORK-05]

coverage:
  - id: D1
    description: "A clean clone runs uv sync and gets kwatz-core with the version from its own tag, ignoring another package's tag and a plain v tag"
    requirement: "WORK-01"
    verification:
      - kind: integration
        ref: "clean-clone command in 01-01-PLAN.md Task 2 (git clone, three tags, uv sync --locked, version assert, poe imports, poe test)"
        status: pass
    human_judgment: false
  - id: D2
    description: "uv run poe check runs ruff check, ruff format, ty, lint-imports, and pytest over the whole repository and passes"
    requirement: "WORK-03"
    verification:
      - kind: other
        ref: "uv run poe check"
        status: pass
    human_judgment: false
  - id: D3
    description: "An import statement naming httpx, httpx2, or httpxyz is rejected in package code by the contract and in test code by Ruff"
    requirement: "WORK-05"
    verification:
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_import_contract_rejects"
        status: pass
      - kind: integration
        ref: "tests/functional/test_contracts.py#test_ruff_rejects_in_test_code"
        status: pass
    human_judgment: false

duration: 3min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 01: Workspace and First Guardrail Summary

**A virtual uv workspace with `kwatz-core` versioned from its own Git tags, the `httpx` ban enforced by an import
contract and Ruff, and `uv run poe check` passing over the whole repository**

## Owner answers

packages: approved (2026-12-23)

## Performance

- **Duration:** about 3 min from the recorded start, after the required reading
- **Started:** 2026-12-23T00:47:36Z
- **Completed:** 2026-12-23T00:50:31Z
- **Tasks:** 3 (Task 1 was the owner checkpoint)
- **Files changed:** 12

## Accomplishments

- A fresh clone builds `kwatz-core` 0.1.0 from the tag `kwatz-core/v0.1.0`, with `kwatz-cli/v9.9.9` and `v1.0` also
  present.
- `lint-imports` prints `Contracts: 1 kept, 0 broken.`, and a planted `httpx`, `httpx2`, or `httpxyz` import is
  rejected in package code and in test code.
- `uv run poe check` exits 0, and both existing scripts pass Ruff and ty with no suppression.

## Task Commits

1. **Task 1: Owner approves the package list** - no commit. The orchestrator presented the checkpoint to the project
   owner and passed the reply to this executor.
2. **Task 2: One package from clean clone to rejected violation** (tracer, TDD)
   - `c0e7988` feat(01-01): create the uv workspace with kwatz-core
   - `b6b171d` test(01-01): add failing tests for the httpx ban
   - `d9dbd12` feat(01-01): ban httpx and its forks
3. **Task 3: `uv run poe check` passes over the whole repository** - `278d0b6` (refactor)

The tracer gate passed: its verification was run again after the third commit, and both commands exited 0.

## TDD evidence

- **RED:** `uv run pytest tests/functional/test_contracts.py --no-cov -q` with a JUnit report exited 1 with 6 failed
  and 0 passed. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for each of the six cases.
  - Semantic assessment: every case ran and failed on its planned assertion. The three contract cases found
    `No contracts found in the configuration` where `kwatz_core.planted` was expected. The three Ruff cases got
    `F401` only where `TID251` was expected.
- **GREEN:** after `d9dbd12`, `uv run pytest packages tests/functional/test_contracts.py --no-cov -q` gave 7 passed.
- **REFACTOR:** none.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

## Verification

| Check | Result |
|---|---|
| `uv run poe check` | exit 0, 7 passed |
| Clean-clone command of Task 2 | exit 0 |
| `uv lock --check` | exit 0 |
| `python3 scripts/check-knowledge-attributes.py && scripts/skill-drift.py` | exit 0, same skill-drift output as before the edit |
| `git ls-files -s scripts/...` | both 100755 |
| `git status --short` after the checks | empty |

## Actuals

`actuals.tokens` is the length of `git diff` over the four commits divided by 4. Most of it is the generated `uv.lock`
(about 28,000); the added lines of every other file come to about 2,000.

## Deferred

**WORK-05, "outbound HTTP uses aiohttp", is deferred to Phase 4.** This plan delivers the ban on `httpx` and its forks
only. No package makes an HTTP call or depends on aiohttp yet.

`requirements-completed` above copies the plan's frontmatter, as the template asks. It does not mean the four
requirements are met: `requirements.ready-ids` reports all of them blocked by sibling plans, so none was marked
complete and `REQUIREMENTS.md` is unchanged.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID |
|---|---|
| uv | `/astral-sh/uv` |
| hatch-vcs | `/ofek/hatch-vcs` |
| setuptools-scm | `/pypa/setuptools-scm` |
| Hatch (Hatchling) | `/pypa/hatch` |
| import-linter | `/import-linter/import-linter` |
| Ruff | `/astral-sh/ruff` |
| ty | `/websites/astral_sh_ty` |
| pytest | `/websites/pytest_en_stable` |
| pytest-asyncio | `/pytest-dev/pytest-asyncio` |
| pytest-socket | `/miketheman/pytest-socket` |
| typeguard | `/agronholm/typeguard` |
| coverage.py | `/coveragepy/coveragepy` |
| pytest-cov | `/pytest-dev/pytest-cov` |
| poethepoet | `/nat-n/poethepoet` |

Where the documentation and the patterns differed, or the documentation did not say:

- **uv:** a returned source excerpt says project discovery needs a `[project]` table. A virtual root with only
  `[tool.uv.workspace]` synced and installed the member with uv 0.14.0, so the pattern stands.
- **typeguard:** its documentation shows `[tool.pytest.ini_options]`. The native `[tool.pytest]` table works: a probe
  test found the import hook installed for `kwatz_core`.
- **setuptools-scm:** `tag_regex`, which `tag-pattern` becomes, is deprecated in favor of `tag.regex`, and the
  documentation recommends `tag.prefix` for monorepos. The research found that hatch-vcs 0.5.0 cannot pass `tag`;
  that was not retested here.
- **pytest-socket:** the documentation says a blocked call warns with `SocketBlockedWarning`. The installed 0.8.1
  warns with a plain `UserWarning`, which `filterwarnings = ["error"]` raises before the socket error. The connect is
  still blocked. A plan 05 guard test should not expect either socket class by name.
- **import-linter:** with no contract configured, `lint-imports` exits 1. That only affected the two commits before
  the contract was added.
- **uv `cache-keys`:** confirmed in a clone of this repository. After a new tag, `uv sync` kept the old version and
  `uv sync --reinstall-package kwatz-core` picked up the new one.

## Files Created/Modified

- `pyproject.toml` - virtual root: workspace, dev group, tool settings, `no-httpx` contract, poe tasks
- `uv.lock` - one lockfile, 29 packages
- `.python-version` - `3.14`
- `packages/kwatz-core/` - metadata, `__init__.py`, `py.typed`, smoke test, `.gitkeep` files
- `tests/functional/test_contracts.py` - `run_contracts` and the two planted-violation tests
- `scripts/check-knowledge-attributes.py` - docstrings; a local `allowed` for the ty check
- `scripts/skill-drift.py` - a docstring and `ruff format`

## Decisions Made

None beyond the plan. The decisions it implements already have records in `knowledge/decisions/`.

## Deviations from Plan

None - plan executed as written. The documentation differences above needed no change to the plan's settings.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 02 can add packages. Each new one has to be added to `typeguard-packages`, coverage `source`, `root_packages`,
and the `no-httpx` `source_modules`, and needs `uv sync` before its tests run.

## Self-Check: PASSED

The eight created files listed in the check exist, and `c0e7988`, `b6b171d`, `d9dbd12`, and `278d0b6` are ancestors
of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

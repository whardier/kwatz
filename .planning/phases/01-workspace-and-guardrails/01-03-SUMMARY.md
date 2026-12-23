---
phase: 01-workspace-and-guardrails
plan: 03
subsystem: testing
tags: [pytest, pytest-socket, typeguard, conftest, guards]

requires:
  - phase: 01-workspace-and-guardrails (plan 01)
    provides: "The [tool.pytest] table that switches on the network block and the typeguard import hook"
provides:
  - "Root conftest.py that removes KWATZ_ variables from every test under packages/ and tests/"
  - "tests/functional/test_guards.py, one canary for each guard"
affects: [01-04, 01-05, 01-06, 01-07, 01-08, phase-07]

actuals:
  tokens: 786
  tasks: 2
  commits: 3
plan_head_before: ef9b5fa01e5a5553c0c54f96e8b9eed1bf9097106866ee766c5e50df3806dbc5
plan_head_after: da379ab481d8775278b794c2a45a0fec4b1ca1c9cceeb74f601f5b2d12a70eec

tech-stack:
  added: []
  patterns:
    - "The root conftest.py imports no kwatz module, so typeguard's import hook is installed first"
    - "A provider's variable prefix joins AMBIENT_PREFIXES, with fake values, in the change that adopts it"
    - "Each guard has a canary that fails when the guard is switched off"

key-files:
  created:
    - conftest.py
    - tests/functional/test_guards.py
  modified: []

key-decisions:
  - "The typeguard canary asks TypeguardFinder.should_instrument, so an ignore entry that covers kwatz_core also fails it"

patterns-established:
  - "Guards that cover every package live in the root conftest.py"

requirements-completed: [WORK-03]

coverage:
  - id: D1
    description: "A KWATZ_ variable in the developer's environment is not visible inside a test"
    requirement: "WORK-03"
    verification:
      - kind: integration
        ref: "tests/functional/test_guards.py#test_a_planted_setting_is_removed"
        status: pass
    human_judgment: false
  - id: D2
    description: "A test that calls socket.connect on an outside host fails at once, and a canary fails when the block is off"
    requirement: "WORK-03"
    verification:
      - kind: integration
        ref: "tests/functional/test_guards.py#test_network_is_blocked"
        status: pass
      - kind: other
        ref: "pytest -k network --force-enable-socket --allow-hosts=192.0.2.1 reports 1 failed"
        status: pass
    human_judgment: false
  - id: D3
    description: "A canary fails when typeguard no longer instruments kwatz_core"
    requirement: "WORK-03"
    verification:
      - kind: integration
        ref: "tests/functional/test_guards.py#test_typeguard_hook_is_installed"
        status: pass
      - kind: other
        ref: "pytest -k typeguard -o typeguard-packages= reports 1 failed"
        status: pass
    human_judgment: false
  - id: D4
    description: "The paths the network guard does not cover are accepted, or closed by a later plan"
    requirement: "WORK-03"
    verification: []
    human_judgment: true
    rationale: "Accepting a known limit is the project owner's call. See Network guard limits."

duration: 3min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 03: Test Run Guards Summary

**A root `conftest.py` that strips `KWATZ_` variables from every test, and canaries that fail when the variable guard,
the outside-connect block, or typeguard's import hook stops working**

## Performance

- **Duration:** about 3 min from the recorded start
- **Started:** 2026-12-23T00:52:07Z
- **Completed:** 2026-12-23T00:54:30Z (end of verification)
- **Tasks:** 2
- **Files changed:** 2

## Accomplishments

- A developer's own `KWATZ_` variables are removed before each test, in `packages/` and in `tests/`.
- Four guard tests, all marked `functional`. None uses `enable_socket` or `socket_enabled`.
- `uv run poe check` exits 0 with 11 passed. This worktree does not hold plan 02's work.

## Task Commits

1. **Task 1: Ambient settings never reach a test** (TDD)
   - `6eccd35` test(01-03): add failing test for ambient settings reaching a test
   - `345cbd5` feat(01-03): remove the developer's KWATZ_ settings from every test
2. **Task 2: Canaries for the network block and the runtime type checks**
   - `da379ab` test(01-03): add canaries for the network block and the runtime type checks

## TDD evidence

- **RED:** `uv run pytest tests/functional/test_guards.py --no-cov -q` with a JUnit report, before `conftest.py`
  existed, exited 1 with 1 failed and 1 passed. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` for
  `tests.functional.test_guards#test_a_planted_setting_is_removed`.
  - Semantic assessment: the target ran and failed on its planned assertion, `assert result.returncode == 0`. The
    child run had failed with `assert ['KWATZ_PLANTED'] == []`. `test_no_ambient_settings` passed in the outer run
    because the shell held no `KWATZ_` variable, which is why the planted test exists.
- **GREEN:** after `345cbd5`, `KWATZ_PLANTED=1 uv run pytest tests/functional/test_guards.py --no-cov -q` gave 2
  passed.
- **REFACTOR:** none.

The evidence files are ignored by Git and go away with the worktree, so this section is the record.

Task 2 is not test-first, as the plan says: both guards were already on.

## Verification

| Check | Result |
|---|---|
| `uv run poe check` | exit 0, 11 passed |
| `KWATZ_PLANTED=1 uv run pytest tests/functional/test_guards.py --no-cov -q` | 4 passed |
| `-k network --force-enable-socket --allow-hosts=192.0.2.1` | 1 failed, `OSError: [Errno 113] No route to host` |
| `-k typeguard -o typeguard-packages=` | 1 failed, `assert []` |
| `uv run pytest packages --no-cov --setup-show` | `no_ambient_configuration` set up for the package test |

## Network guard limits

Plan 01 set `--disable-socket` and `--allow-hosts=127.0.0.1,::1`. A probe test run under those settings, which opened
no connection, and the installed pytest-socket 0.8.1 source show:

- **Covered:** `socket.socket.connect` to a host outside the list.
- **Not covered:** `connect_ex` and `sendto` are not patched, and `getaddrinfo` is not blocked, so a DNS lookup of an
  outside name still happens.
- **Not covered:** a subprocess, unless it is itself a pytest run with these settings. The patch is in-process.
- **Not covered:** code that runs at collection time. The restrictions are applied per test, at setup.
- **`--disable-socket` has no effect while `--allow-hosts` is set.** Removing it turns no test red: the network
  canary still passed without it. Removing `--allow-hosts` does turn the canary red.

The environment guard is function-scoped in the same way: code that runs at import time, and fixtures with a wider
scope, still see `KWATZ_` variables.

Nothing was changed for these. `pyproject.toml` belongs to plan 02 in this wave, and the plan and the testing record
name pytest-socket as the network guard. Threat T-01-07 is mitigated for `connect` only.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID |
|---|---|
| pytest | `/websites/pytest_en_stable` |
| pytest-socket | `/miketheman/pytest-socket` |
| typeguard | `/agronholm/typeguard` |

- **pytest:** Context7 has no version 9 index and served the current documentation.
- **pytest-socket:** the documentation names a `SocketBlockedWarning`. The installed 0.8.1 source warns with a plain
  `UserWarning`, so the canary expects that.
- **typeguard:** the documentation shows `[tool.pytest.ini_options]` only. The native `[tool.pytest]` table works.
  `TypeguardFinder.should_instrument` was not in the returned documentation and was read from the installed 4.7.0
  source.

## Files Created/Modified

- `conftest.py` - `AMBIENT_PREFIXES` and the autouse fixture `no_ambient_configuration`
- `tests/functional/test_guards.py` - four guard tests

## Decisions Made

The typeguard canary uses `should_instrument("kwatz_core")` where the research pattern read `.packages`.

## Deviations from Plan

None - plan executed as written.

## Issues Encountered

`gsd_run check tdd-red-evidence` rejected the first record as `Malformed XML` because console output followed the
report in `output`. The record was resubmitted with the unchanged report alone.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

WORK-03 is not marked complete: `requirements.ready-ids` reports it blocked by sibling plans. `requirements-completed`
above copies the plan's frontmatter, as the template asks.

Before Phase 7 puts tests next to real credentials and upstreams, the owner should decide whether the network guard
limits above are acceptable.

## Self-Check: PASSED

`conftest.py` and `tests/functional/test_guards.py` exist, and `6eccd35`, `345cbd5`, and `da379ab` are ancestors of
HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

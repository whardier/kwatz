---
phase: 01-workspace-and-guardrails
plan: 10
subsystem: testing
tags: [pytest, pytest-socket, audit-hooks, hermetic-tests, guardrails]
requires:
  - phase: 01-workspace-and-guardrails
    provides: the root conftest.py, the guard canaries, and the draft testing record
provides:
  - "KWATZ_ variables, in either case, removed for the whole test run"
  - "An audit hook that refuses connect, connect_ex, sendto, and sendmsg to a host that --allow-hosts does not list"
  - "A canary for each guard, and a list of what the guards do not stop"
affects: [phase-2-settings, phase-4-http, phase-7-credentials, testing]
actuals:
  tokens: 5318
  tasks: 3
  commits: 6
plan_head_before: 9213bf03c599413ff6b8d47a118401e062406afd720a1fc1597095f6e172509f
plan_head_after: 9223e6a6b1836e2820ed550bf1447c8ce6b29f8553e779957f18f98ed7ee305d
tech-stack:
  added: []
  patterns:
    - "Guards for the whole run are set in pytest_configure of the root conftest.py"
    - "A canary plants what a guard removes, in a child pytest run or a wider fixture"
key-files:
  created: []
  modified:
    - conftest.py
    - tests/functional/test_guards.py
    - DEVELOPMENT.md
    - knowledge/decisions/2026-12-23-python-testing.md
    - knowledge/decisions/2026-12-23-guardrail-self-checks.md
    - knowledge/decisions/index.md
    - knowledge/log.md
key-decisions:
  - "The hook reads the allowed hosts from pytest-socket's --allow-hosts option, so there is one list"
  - "Both testing drafts stay drafts, and every remaining limit is recorded as open"
requirements-completed: [WORK-03, DOCS-01, DOCS-02]
coverage:
  - id: D1
    description: "A KWATZ_ variable in either case is not seen by a test, a test module at import, or a module fixture"
    requirement: WORK-03
    verification:
      - kind: functional
        ref: "tests/functional/test_guards.py#test_a_planted_setting_is_removed"
        status: pass
      - kind: functional
        ref: "tests/functional/test_guards.py#test_a_setting_made_during_the_run_is_removed"
        status: pass
    human_judgment: false
  - id: D2
    description: "connect, connect_ex, sendto, and sendmsg reach only the allowed hosts, during collection and teardown too"
    requirement: WORK-03
    verification:
      - kind: functional
        ref: "tests/functional/test_guards.py#test_other_ways_to_an_outside_host_are_blocked"
        status: pass
      - kind: functional
        ref: "tests/functional/test_guards.py#test_an_outside_host_is_blocked_during_collection"
        status: pass
      - kind: functional
        ref: "tests/functional/test_guards.py#test_an_outside_host_is_blocked_in_a_teardown"
        status: pass
      - kind: functional
        ref: "tests/functional/test_guards.py#test_the_local_host_stays_reachable"
        status: pass
    human_judgment: false
  - id: D3
    description: "The guide and the draft records state what the guards stop and what they do not"
    requirement: DOCS-02
    verification:
      - kind: other
        ref: "okf validate.py knowledge --strict and scripts/check-knowledge-attributes.py"
        status: pass
    human_judgment: true
    rationale: "Only the project owner can accept or close the remaining limits"
duration: 6min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 10: Test guards for the whole run Summary

**Developer settings are removed before any test module is imported, and an audit hook refuses `connect`, `connect_ex`,
`sendto`, and `sendmsg` to an outside host for the whole run**

## Open for the project owner

Each limit below is open. None has been accepted. The draft record
`knowledge/decisions/2026-12-23-python-testing.md` lists the same limits under "Not stopped".

1. A test can still look up an outside name in DNS, also the one that Python makes when a send or `connect_ex` is given
   a name. The plan reports that the same hook can stop most lookups with three more events. That was not tried again
   here, and a name given directly to a send would still be looked up. Accept this, or close it before the phase ends?
   Not answered yet.
2. A test can still start a subprocess, or a `multiprocessing` child with `spawn`, that reaches any host, unless it is
   itself a pytest run with these settings. Accept this, or close it before the phase ends? Not answered yet.
3. A test can still use a library that opens connections without Python's `socket` module. Accept this, or close it
   before the phase ends? Not answered yet.
4. A test can still pass although a call was refused, when a library swallows the error, as asyncio's datagram transport
   does. Nothing is sent. Accept this, or close it before the phase ends? Not answered yet.
5. A `conftest.py` that pytest imports before the guards are set can still see the developer's variables and reach any
   host, at import and in its own `pytest_configure`. **This is wider than the plan described:** it includes
   `tests/conftest.py` and `packages/conftest.py` on a plain `uv run pytest`, not only a directory named on the command
   line. Neither file exists today. Accept this, or close it before the phase ends? Not answered yet.
6. A test can still use a Unix socket: `sendto` at any time, and `connect` during collection. A local service behind
   such a socket may itself reach the network. Accept this, or close it before the phase ends? Not answered yet.

The adopted testing record says that tests "can never reach the network". That is still more than the guard does, and
closing or accepting the difference is open.

## Performance

- **Duration:** 6 min
- **Started:** 2026-12-23T04:10:28Z
- **Completed:** 2026-12-23T04:16:08Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- `pytest_configure` removes `KWATZ_` variables, comparing the upper-cased name, and keeps the autouse fixture
- One audit hook covers the four socket calls, collection and teardown included
- Every new guard has a canary, and the canaries fail when the guard is disabled for them
- The guide and both testing drafts describe the guards and their limits

## Task Commits

1. **Task 1: Settings from the shell are invisible to the whole test run** - `58f72e0` (test), `ba4eeed` (fix)
2. **Task 2: The network guard covers every connect and send** - `07ce34c` (test), `1c81667` (fix)
3. **Task 3: The guide and the draft records state the guards as they are** - `9223e6a` (docs)

Added outside the tasks: `c4929de` (test), see Deviations.

## RED and GREEN runs

Both RED records returned `RED_EVIDENCE_OK` from `gsd_run check tdd-red-evidence`, on JUnit XML from the actual run.
The failing-test commits used `SKIP=pytest,ty` (D-17). Every other commit ran all hooks.

**Task 1, RED:** `5 failed, 6 passed`. All five failures are in `test_a_planted_setting_is_removed`, each on the
assertion about the child run (`assert 1 == 0` on its return code). The upper-case case read inside a test passed before
the fix too. Semantic assessment: the target ran and failed because the planted variable was visible.

**Task 1, GREEN:** `uv run poe check` passed with 66 tests. With `KWATZ_PLANTED=1 kwatz_planted=1` set, the guard tests
gave `11 passed`.

**Task 2, RED:** `5 failed, 13 passed, 1 error`. The four cases failed with `DID NOT RAISE`, the collection test failed
on its assertion, and `test_an_outside_host_is_blocked_in_a_teardown` passed and then had an error in its teardown.
`test_the_local_host_stays_reachable` passed. Semantic assessment: each failure shows a call that was not stopped.

**Task 2, GREEN:** `uv run poe check` passed with 73 tests. With `--allow-hosts=127.0.0.2`, all six canaries the plan
names failed or errored again. In a clone, a test planted in `kwatz-ingest-github` with `KWATZ_A=1 kwatz_b=1` saw no
variable, and its `connect_ex` failed with the guard's message.

**Final:** `uv run poe check` passed with 74 tests, and `prek run --all-files` passed every hook. No REFACTOR commit.

## Library documentation

All lookups were made through Context7. None failed.

| Library | Context7 ID | Looked up |
| --- | --- | --- |
| pytest-socket | `/miketheman/pytest-socket` | `--allow-hosts`, and when restrictions apply |
| Python (`sys.addaudithook`, socket audit events) | `/python/cpython` (3.14) | the events `socket.connect`, `socket.sendto`, `socket.sendmsg`, and hooks |
| pytest | `/websites/pytest_en_stable` | `MonkeyPatch()` with `config.add_cleanup` |
| pydantic-settings | `/pydantic/pydantic-settings` | environment names are case-insensitive by default |

The pytest-socket README says that a fixture tears down under the restrictions it was set up with. The installed 0.8.1
removes them in `pytest_runtest_teardown`, so the installed source was followed, as the plan says.

## Decisions Made

No new decision record. The two testing drafts were rewritten in place and stay `draft`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] A canary for the removal before each test**
- **Found during:** after Task 2
- **Issue:** with the removal in `pytest_configure`, no test noticed when the autouse fixture was gone, although the
  module says each guard has a test that fails without it.
- **Fix:** added `test_a_setting_made_during_the_run_is_removed` and its fixture `planted_during_the_run`.
- **Files modified:** `tests/functional/test_guards.py`
- **Verification:** in a clone without `autouse=True`, only this test failed.
- **Committed in:** `c4929de`

### Differences in what was written

- The draft record's limit about a nested `conftest.py` is wider than the plan's wording (question 5). Probes in a
  throwaway clone showed it for `tests/`, `packages/`, a `test*` directory under them, and paths named on the command
  line.
- The draft record lists Unix sockets under "Not stopped" as well, because a probe sent over one.
- The plan's third verify command ran with its temporary clone in the session scratchpad instead of the default
  temporary directory. The check itself is unchanged.

**Total deviations:** 1 auto-fixed (Rule 2).
**Impact on plan:** one added test. No change to dependencies or settings.

## Issues Encountered

None.

## User Setup Required

None.

## Next Phase Readiness

- Phase 2's settings class must turn off `.env` reading in tests, in the change that adds it.
- The six questions above need the project owner's answers before the phase closes.
- `REQUIREMENTS.md`, `STATE.md`, and `ROADMAP.md` were not changed. This is a gap-closure plan in a worktree.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

## Self-Check: PASSED

The six task commits are ancestors of HEAD, and the listed files exist.

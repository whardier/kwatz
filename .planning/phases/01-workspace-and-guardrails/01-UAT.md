---
status: diagnosed
phase: 01-workspace-and-guardrails
source: [01-VERIFICATION.md]
started: 2026-12-23T07:47:04Z
updated: 2026-12-29T20:31:41.884Z
---

## Current Test

[testing complete]

## Tests

### 1. Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
expected: The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
result: pass

### 2. Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
expected: Each record says what you decided, and carries the status you gave it.
result: pass

### 3. Confirm the five rows of the Prohibitions table in this report.
expected: All five hold.
result: pass

### 4. Confirm that you approved the 15 direct packages, deptry included, before the first lock.
expected: Yes.
result: pass

### 5. Read "Consequences" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up.
expected: You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, "ok", or "pass" accepts nothing: a limit you did not name stays open.
result: issue
reported: "I agree"
severity: major

## Summary

total: 5
passed: 4
issues: 1
pending: 0
skipped: 0
blocked: 0

## Gaps

- gap_id: G-01-5
  truth: "The test run cannot reach an external system, even when a test forgets a mock."
  status: failed
  reason: >-
    User reported: "I don't really want tests to rely on external systems and all of that should be mocked." and, to
    the recommendation to close every limit but Unix sockets, with bwrap isolation included: "I agree"
  severity: major
  test: 5
  root_cause: >-
    The guard works inside the Python process. It does not hook name lookups, does not remember a refusal that a library
    swallowed, is set in pytest_configure, which runs after the initial conftest.py files are imported, and cannot see a
    subprocess or native code. Known from 01-VERIFICATION.md and the testing record; no debug agent was run.
  artifacts:
    - path: "conftest.py"
      issue: "No lookup events, no record of refusals, guards set late"
    - path: "pyproject.toml"
      issue: "The test tasks and commit hook run pytest with networking on"
  missing:
    - "Close: DNS lookups, with the socket.getaddrinfo, socket.gethostbyname and socket.gethostbyaddr audit events"
    - "Close: a swallowed refusal, so that a refused call fails the run"
    - "Close: an early conftest.py, by setting the guards sooner (not yet tried)"
    - "Close: subprocesses and native libraries, by running tests under bwrap --unshare-net (Linux; suite not yet tried)"
    - "Accepted, no work: Unix sockets"
  debug_session: ""

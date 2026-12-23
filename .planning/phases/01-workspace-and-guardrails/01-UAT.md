---
status: testing
phase: 01-workspace-and-guardrails
source: [01-VERIFICATION.md]
started: 2026-12-23T07:47:04Z
updated: 2026-12-23T16:18:57Z
---

## Current Test

number: 5
name: Read "Consequences" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up.
expected: |
  You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, "ok", or "pass" accepts nothing: a limit you did not name stays open.
awaiting: user response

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
result: [pending]

## Summary

total: 5
passed: 4
issues: 0
pending: 1
skipped: 0
blocked: 0

## Gaps

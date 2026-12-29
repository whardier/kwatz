---
type: Decision
title: No socket guards in tests. Mock, and constrain the environment when needed
description: >-
  Tests mock external systems and nothing blocks their sockets; a full lockdown, when needed, comes from the environment
  the tests run in.
status: draft
x-adr-status: draft
tags: [python, testing]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-29T21:43:55Z" }
---

# No socket guards in tests. Mock, and constrain the environment when needed

## Builds on

- [Python testing](2026-12-22-python-testing.md) says that tests can never reach the network and that pytest-socket
  allows only localhost. This record replaces those two points. The rest of it stands.

## Context

**Derivation.** Origin: the project owner's own statement, on 2026-12-29, after the agent proposed keeping pytest-socket
and removing only the custom hook. The owner chose otherwise: "I would rather focus on constraining the test environment
that it runs in, rather than constraining the sockets and using mocking where we need to. Let's not go overboard here,
and just assume that once we need to fully lock down testing for any reason, we will use something like Docker with no
network permissions (or something like that) for those specific tests. For now, I think you are going to be able to
identify when tests are making live calls or replacing DNS just fine based on logs." Then: "I really don't think we need
pytest-socket." Sources: the session of 2026-12-29 and
`.planning/phases/01-workspace-and-guardrails/01-UAT.md`.

## Decision

- Tests mock what they need from an external system.
- No socket guard: neither pytest-socket nor a hook of the project's own.
- When a full lockdown is needed for some tests, they run in an environment with no network, such as Docker.
- Until then, live calls and DNS lookups are found by reading logs.
- The root `conftest.py` still removes `KWATZ_` variables from the test run.

## Alternatives considered

- **pytest-socket alone.** The agent's recommendation, so that a refused connection shows as a failure. Not taken.
- **pytest-socket and an audit hook.** What Phase 1 had built. It was more than the owner wants to maintain.
- **Running every test under `bwrap --unshare-net`.** Planned earlier the same day and dropped by the owner.

## Consequences

- A test that forgets a mock can reach a real service, with whatever credentials it finds outside `KWATZ_` variables,
  such as those in a `.env` file.
- A live call that succeeds and logs nothing is not noticed. The owner accepts this: "I'm completely okay with you
  missing things during tests. We will catch things later on when we limit things in the testing environment itself."

---
type: Decision
title: No socket guards in tests
description: >-
  Tests do not block socket access; the python-testing skill leaves out network guards.
status: draft
x-adr-status: draft
tags: [python, testing]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-29T21:53:55Z" }
---

# No socket guards in tests

## Builds on

- [Python testing](2026-12-22-python-testing.md) sets how tests are written. It once required a network guard, which
  was removed from it at the owner's direction on 2026-12-29.

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-29 the owner said: "I would rather focus on
constraining the test environment that it runs in, rather than constraining the sockets and using mocking where we need
to." Then: "I really don't think we need pytest-socket." The owner asked for this record so that a skill sync leaves the
guard out. Sources: the session of 2026-12-29.

## Decision

- Tests do not block socket access, with pytest-socket or with a hook of the project's own.
- Tests mock what they need from an external system.
- The `python-testing` skill, and any skill that points at it, leaves network guards out.

## Alternatives considered

- **pytest-socket, with or without an audit hook.** Phase 1 built both. The owner dropped them.

## Consequences

- A test that forgets a mock can reach a real service. The owner accepts missing this during tests, until the test
  environment itself is limited.

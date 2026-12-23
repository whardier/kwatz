---
type: Decision
title: Python testing in the workspace. Test paths and the reach of the network guard
description: pytest collects packages/ and tests/, and the network guard stops socket.connect only, which is less than the testing record says.
status: draft
x-adr-status: draft
tags: [python, testing]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T01:23:44Z" }
---

# Python testing in the workspace. Test paths and the reach of the network guard

## Builds on

- [Python testing](2026-12-22-python-testing.md) sets `testpaths = ["src", "tests"]` and says that tests can never
  reach the network. This record says how both stand in the workspace.

## Context

The workspace has no `src/` at its root. The guard settings were proposed while roadmap Phase 1 was planned
(`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). Probing the built guard showed that it covers less than
the testing record says (`.planning/phases/01-workspace-and-guardrails/01-03-SUMMARY.md`). The project owner has not
been asked, and has not accepted the gaps below.

## Decision

- pytest collects `packages/` and `tests/`.
- The network guard is pytest-socket with `--disable-socket` and `--allow-hosts=127.0.0.1,::1`. It stops
  `socket.socket.connect` to any other host, and nothing else.

## Alternatives considered

- None has been weighed. Whether to close the gaps or to accept them is not decided.

## Consequences

- Not stopped: `connect_ex`, `sendto`, a DNS lookup, a subprocess unless it is itself a pytest run with these settings,
  and code that runs while tests are collected.
- `--disable-socket` has no effect while `--allow-hosts` is set, so the network canary depends on `--allow-hosts`.
- The removal of `KWATZ_` variables lasts for one test. Code that runs at import time, and fixtures with a wider scope,
  still see them.

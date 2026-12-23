---
type: Decision
title: Async tests. pytest-asyncio in strict mode
description: Async tests run under pytest-asyncio in strict mode, which settles the plugin the testing record left open.
x-adr-status: adopted
tags: [python, testing, async]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T06:25:24Z" }
---

# Async tests. pytest-asyncio in strict mode

## Builds on

[Python testing](2026-12-22-python-testing.md) left one point open: "An async test plugin is not: which one, and in
which mode, is not decided." This record settles it and changes nothing else in that record.

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. While a skill sync was planned
(2026-12-22, 06:25 UTC) the agent asked what to do about the undecided async test plugin. The owner answered:
"pytest-asyncio.. we will be testing more than just fastapi async." Strict mode is what the `python-testing` skill
already taught. Sources: the Claude Code session of 2026-12-22; the `python-testing` skill.

The project is [async first](2026-12-22-python-service-runtime.md), so most tests are coroutines and need a plugin to
run them. The `python-testing` skill already taught pytest-asyncio in strict mode, without a decision behind it. The
question came up while planning the skill sync of 2026-12-22.

## Decision

- Async tests run under `pytest-asyncio`.
- It runs in strict mode: an async test is marked `@pytest.mark.asyncio`, and an async fixture is declared with
  `@pytest_asyncio.fixture`.
- pytest-asyncio 1 is the version target.

The project owner chose this on 2026-12-22 and gave the reason: "we will be testing more than just fastapi async."

## Alternatives considered

- **AnyIO's pytest plugin.** FastAPI builds on AnyIO, and the plugin ships with it. Not chosen, for the reason above.
- **Leaving it undecided,** with the skill saying so. Not chosen.
- **pytest-asyncio in auto mode,** where every `async def` test runs without a marker. Not discussed.

## Consequences

- Whether project code is written to asyncio directly or to AnyIO is still open in the
  [service runtime record](2026-12-22-python-service-runtime.md). This record is about how tests run, and does not
  settle that.
- pytest-asyncio is added to the [version targets](../standards/version-targets.md).
- The loop scope settings the `python-testing` skill shows (function scope for tests and fixtures) were not discussed
  and stay the skill's choice.

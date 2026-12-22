---
name: python-anti-patterns
description: >
  Load when reviewing Python code before a merge, finalizing an implementation, or tracing a bug to a known bad
  practice. Covers a one-line-per-item checklist that names the skill owning each fix. Not for designing new code
  (python-design-patterns) or for lint and formatting rules (python-code-style).
sources:
  - path: .reference/skills.sh/.agents/skills/python-anti-patterns
    date: 2026-12-22
    hash: 9a98a1ddf7517582a43d9d27e3c84c3e3763791bb1f38926f1fe9bf49ad8e33a
---

# Python anti-patterns checklist

Targets Python 3.14. Check each line against the diff. For a hit, load the skill in parentheses and apply its fix;
this skill holds no fixes of its own.

## Infrastructure

- [ ] Timeout or retry logic repeated at call sites instead of one client wrapper or decorator
  (`python-resilience`).
- [ ] The same call retried at more than one layer: client, decorator, and queue (`python-resilience`).
- [ ] A host, credential, or other setting written in code instead of typed settings (`python-configuration`).

## Architecture

- [ ] An ORM model or other storage type returned across an API boundary (`python-design-patterns`).
- [ ] Queries or network calls inside business logic, so it cannot run without them (`python-design-patterns`;
  `python-architecture-patterns` for ports and adapters).

## Errors

- [ ] `except Exception: pass`, or any handler that neither handles, logs, nor re-raises
  (`python-error-handling`).
- [ ] A batch that stops at the first failure and loses which items succeeded (`python-error-handling`).
- [ ] External input used before it is validated at the boundary (`python-error-handling`).

## Resources and async

- [ ] A file, connection, or client opened without `with` or `async with`.
- [ ] A blocking call inside `async def`: `time.sleep`, a synchronous HTTP client, blocking file or database I/O
  (`python-async`).

## Types

- [ ] A public function without parameter and return annotations (`python-type-safety`).
- [ ] A bare `list`, `dict`, or `set` annotation with no type parameters (`python-type-safety`).

## Tests

- [ ] Only the success path is tested: no invalid input, no conflict, no edge case (`python-testing`).
- [ ] Every collaborator is a mock, so the test checks calls and not behavior. Mock only external services
  (`python-testing`).

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-resilience` (`.claude/skills/python-resilience/`): load when fixing a retry or timeout item.
- `python-configuration` (`.claude/skills/python-configuration/`): load when moving a setting out of code.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when fixing a layering item.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when the fix is a port.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when fixing an errors item.
- `python-async` (`.claude/skills/python-async/`): load when removing a blocking call from async code.
- `python-type-safety` (`.claude/skills/python-type-safety/`): load when fixing a types item.
- `python-testing` (`.claude/skills/python-testing/`): load when fixing a tests item.
- `python-code-style` (`.claude/skills/python-code-style/`): load when the finding is a lint or naming rule.

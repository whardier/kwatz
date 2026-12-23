---
type: Decision
title: Failing-test commits skip the test and type hooks
description: A commit that adds a failing test uses SKIP=pytest,ty, and every other hook still runs.
x-adr-status: provisional
tags: [tooling, hooks, testing]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Failing-test commits skip the test and type hooks

## Builds on

- [Check command](2026-12-22-check-command.md) runs the type check and tests on every commit. This record narrows that
  for one kind of commit.

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. While Phase 1 was planned (2026-12-23,
00:15 UTC) the agent asked how a commit with a failing test should be made. The owner chose `SKIP=pytest,ty`, the option
the agent recommended. Sources: the Claude Code session of 2026-12-23; D-17 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

Test-driven work commits a failing test first, which the hooks would refuse. The project owner answered this on
2026-12-23 while roadmap Phase 1 was planned (D-17 in `.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`;
findings in `.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The reasons for the choice were not stated.

## Decision

Use `SKIP=pytest,ty git commit` for failing-test commits only.

## Alternatives considered

- **No failing-test commits.** Not chosen.
- **Decide later.** Not chosen.

## Consequences

- Such a commit does not pass the full check, so history holds commits that fail tests.

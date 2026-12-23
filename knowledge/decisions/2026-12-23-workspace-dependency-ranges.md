---
type: Decision
title: Dependencies between Kwatz packages use ~= ranges
description: >-
  A dependency of one Kwatz package on another is written with a compatible-release range, although uv does not check it
  in the workspace.
x-adr-status: provisional
tags: [python, dependencies, packaging]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Dependencies between Kwatz packages use ~= ranges

## Builds on

- [Dependencies and pinning](2026-12-22-dependencies-and-pinning.md) requires `~=` ranges. This record says it also
  holds between workspace members and records what that does not check.

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. While Phase 1 was planned (2026-12-23,
00:14 UTC) the agent asked how a dependency between two Kwatz packages is written. The owner chose "~= range". The agent
had marked no option as recommended. Sources: the Claude Code session of 2026-12-23; D-15 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

uv does not check a range between workspace members, but publishes it in the built wheel. The project owner answered
this on 2026-12-23 while roadmap Phase 1 was planned (D-15 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`; findings in
`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The reasons for the choice were not stated.

## Decision

A dependency between Kwatz packages is written with `~=`; Phase 1 uses `~=0.1`.

## Alternatives considered

- **Bare names, as an exception to the dependencies record.** Recommended by the research; not chosen.

## Consequences

- `uv sync` and `uv lock --check` do not notice a mismatch, and `uv.lock` does not show the range.
- Before its first tag a package builds as `0.1.devN`, which is below `~=0.1`, so `uv pip check` reports a mismatch.

---
type: Decision
title: CLI dependencies. kwatz-cli may depend on kwatz-core
description: kwatz-cli may depend on kwatz-core, and declares it when it imports it.
x-adr-status: provisional
tags: [architecture, packaging]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# CLI dependencies. kwatz-cli may depend on kwatz-core

## Builds on

- [Project layout](2026-12-22-project-layout.md) lists the packages.

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. While Phase 1 was planned (2026-12-23,
00:14 UTC) the agent asked whether `kwatz-cli` may depend on `kwatz-core`. The owner chose "Allow it". The agent had
marked no option as recommended. Sources: the Claude Code session of 2026-12-23; D-14 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

The CLI is a client of the server, and it was not said whether it may import the core package. The project owner
answered this on 2026-12-23 while roadmap Phase 1 was planned (D-14 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`; findings in
`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The reasons for the choice were not stated.

## Decision

`kwatz-cli` may import `kwatz_core`, and declares `kwatz-core` when it does.

## Alternatives considered

- **No dependency yet.** Recommended by the research; the project owner chose to allow it.

## Consequences

- The import contracts must not forbid `kwatz_core` in `kwatz-cli`.

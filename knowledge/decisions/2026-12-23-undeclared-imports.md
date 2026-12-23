---
type: Decision
title: Undeclared imports. deptry runs once per package
description: >-
  deptry, run from a test once for each package, catches a package importing a Kwatz package it does not declare.
x-adr-status: provisional
tags: [python, tooling, dependencies]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Undeclared imports. deptry runs once per package

## Builds on

- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) uses import-linter for the layer rules.

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. While Phase 1 was planned (2026-12-23,
00:14 UTC) the agent asked how an undeclared import between packages should be caught. The owner chose deptry, the
option the agent recommended. Sources: the Claude Code session of 2026-12-23; D-13 in
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

import-linter checks the contracts it is given, not what each package declares, and a workspace installs every member
together, so an undeclared import works locally. The project owner answered this on 2026-12-23 while roadmap Phase 1 was
planned (D-13 in `.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`; findings in
`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The reasons for the choice were not stated.

## Decision

deptry runs once per package, from a test.

## Alternatives considered

- **A hand-written `ast` test.** Not chosen.
- **Contracts only.** Not chosen.

## Consequences

- A new development tool, which needs a row in the [version targets](../standards/version-targets.md).

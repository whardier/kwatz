---
type: Decision
title: Package rules as import-linter layers and narrow contracts
description: One layers contract across the packages, plus contracts for the CLI, the core layers, core libraries, and httpx.
status: draft
x-adr-status: draft
tags: [architecture, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Package rules as import-linter layers and narrow contracts

## Builds on

- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) names import-linter as the enforcement.

## Context

Seven packages need rules that stay readable. Proposed while roadmap Phase 1 was planned (`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The project owner has not been asked.

## Decision

import-linter holds one `layers` contract across the packages, with separate CLI, core-layer, core-library, and `httpx` contracts.

## Alternatives considered

- **Many `forbidden` contracts.** Longer to maintain.

## Consequences

- A new package must be added to the contracts.
- Dynamic imports are not seen.

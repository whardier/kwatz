---
type: Decision
title: Package rules as import-linter layers and narrow contracts
description: >-
  One layers contract across the packages, plus contracts for the CLI, the core layers, and the core's libraries.
status: draft
x-adr-status: draft
tags: [architecture, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T01:23:44Z" }
---

# Package rules as import-linter layers and narrow contracts

## Builds on

- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) names import-linter as the enforcement.
- [Project layout](2026-12-22-project-layout.md) puts the adapters in packages of their own.

## Context

**Derivation.** Origin: an agent proposal; the project owner has not been asked. The contract shapes were proposed in
the Phase 1 research and built in that phase. The rules they enforce come from the hexagonal architecture and project
layout records. Sources: `.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`.

Seven packages need rules that stay readable. Proposed while roadmap Phase 1 was planned
(`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`) and built in that phase. The project owner has not been
asked.

## Decision

import-linter holds four contracts in the root `pyproject.toml`, with `include_external_packages = true` so that an
import of a library that is not installed is still seen:

- `packages`, a `layers` contract: `kwatz-server` and `kwatz-cli` on top, the three ingest packages and storage below
  them, `kwatz-core` at the bottom. Packages on one level may not import each other.
- `cli-is-a-client`, `forbidden`: `kwatz-cli` imports no ingest or storage package. It may import `kwatz-core`. A
  layers contract lets a higher level import any lower one, so this rule needs a contract of its own.
- `core-layers`, `layers`: inside `kwatz-core`, `use_cases` is above `domain`.
- `core-no-outside-libraries`, `forbidden`: `kwatz-core` imports none of a listed set of outside libraries.

Tests plant violations in a copy of the workspace and require each to be rejected.

## Alternatives considered

- **Separate `forbidden` and `independence` contracts instead of one `layers` contract for the packages.** More text
  for the same checks, and the layers contract also reports indirect chains.

## Consequences

- A new package must be added to the contracts, and a new ingest or storage package to the CLI's forbidden list too.
  A test fails when one is left out.
- An import inside a function or under `TYPE_CHECKING` is seen.
- A dynamic import through `importlib` is seen by no contract. The project owner has not been asked about that.
- import-linter checks the packages, not the tests.

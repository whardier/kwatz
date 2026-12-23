---
type: Decision
title: Enforcing the httpx ban with Ruff and an import contract
description: Ruff TID251 bans httpx, httpx2, and httpxyz everywhere and an import contract covers the packages, with dynamic imports an accepted limit.
status: draft
x-adr-status: draft
tags: [python, http, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Enforcing the httpx ban with Ruff and an import contract

## Builds on

- [HTTP client](2026-12-22-http-client.md) bans `httpx` and its forks.

## Context

import-linter cannot see test files, and the HTTP client record asks for an import contract that covers tests. Proposed while roadmap Phase 1 was planned (`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The project owner has not been asked. The one exception: the owner accepted the dynamic-import limit (D-16 in `.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`).

## Decision

Ruff `TID251` bans `httpx`, `httpx2`, and `httpxyz` in all project code, and an import contract bans them in the packages. `importlib.import_module` of a banned name is not caught, which the owner accepted.

## Alternatives considered

- **A contract only.** It cannot see tests.
- **A lockfile search.** A banned library may appear there as a dependency of something else.

## Consequences

- Test code is covered by Ruff alone.

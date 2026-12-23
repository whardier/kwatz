---
type: Decision
title: Tests that keep the checks complete
description: Tests require every check to have a commit hook and every package to be listed, clear KWATZ_ variables, and Ruff hooks read the whole tree.
status: draft
x-adr-status: draft
tags: [testing, tooling, hooks]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Tests that keep the checks complete

## Builds on

- [Testing](2026-12-22-python-testing.md) sets the guards.

## Context

A check can silently stop covering something. Proposed while roadmap Phase 1 was planned (`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The project owner has not been asked.

## Decision

The root `conftest.py` removes `KWATZ_` variables before every test. One test requires a commit hook for every check in `uv run poe check`, another that every package is listed in the root settings. Ruff hooks check the whole tree.

## Alternatives considered

- **Ruff hooks on changed files only.** A change to `pyproject.toml` alone can break a rule elsewhere.

## Consequences

- Commits take longer as the tree grows.

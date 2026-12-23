---
type: Decision
title: Ruff does not format Markdown
description: Ruff excludes Markdown files so it cannot rewrite knowledge and planning documents.
status: draft
x-adr-status: draft
tags: [python, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Ruff does not format Markdown

## Builds on

- [Code style and checks](2026-12-22-python-code-style-and-checks.md) makes Ruff the formatter.

## Context

Ruff formats Python blocks in Markdown by default. Proposed while roadmap Phase 1 was planned (`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The project owner has not been asked.

## Decision

Ruff excludes `*.md`.

## Alternatives considered

- **Format Markdown code blocks.** It would rewrite `knowledge/` and `.planning/`.

## Consequences

- Python examples in Markdown are not checked.

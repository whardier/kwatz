---
type: Decision
title: Package versions from per-package Git tags
description: Each package reads its version from <package>/v tags through tag-pattern and a matching git describe command.
status: draft
x-adr-status: draft
tags: [python, packaging, versioning]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T00:34:33Z" }
---

# Package versions from per-package Git tags

## Builds on

- [One uv workspace](2026-12-22-uv-workspace.md) gives each package its own tags.

## Context

hatch-vcs needs extra settings for tags with a `/` prefix. Proposed while roadmap Phase 1 was planned (`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The project owner has not been asked.

## Decision

Each package sets `tag-pattern` and `scm.git.describe_command` with its own `--match`, requires `setuptools-scm~=10.0` to build, and sets its own `cache-keys`.

## Alternatives considered

- **`tag.prefix`.** hatch-vcs cannot pass it.
- **`fallback-version`.** It hides a broken checkout.

## Consequences

- `tag-pattern` emits a deprecation warning and may be removed by a later setuptools-scm major.
- This repository uses SHA-256 object names, which uv 0.14.0 cannot read for `cache-keys`. After a new tag, run `uv sync --reinstall-package <name>`.

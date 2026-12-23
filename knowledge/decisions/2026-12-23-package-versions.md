---
type: Decision
title: Package versions from per-package Git tags
description: >-
  Each package reads its version from <package>/v tags through tag-pattern and a matching git describe command.
status: draft
x-adr-status: draft
tags: [python, packaging, versioning]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T01:23:44Z" }
---

# Package versions from per-package Git tags

## Builds on

- [One uv workspace](2026-12-22-uv-workspace.md) gives each package its own tags.
- [Dependencies between Kwatz packages use ~= ranges](2026-12-23-workspace-dependency-ranges.md) sets the ranges that
  these versions have to satisfy.

## Context

**Derivation.** Origin: the project owner's answers for the scheme, and an agent proposal for the settings. In the Phase
1 discussion (2026-12-22, 23:25 to 23:26 UTC) the owner chose a version per package and the tag form
`<package>/v<version>`. The hatch-vcs settings that make it work were proposed in the Phase 1 research, and the owner
has not been asked about them. Sources: the Claude Code session of 2026-12-22;
`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`.

hatch-vcs needs extra settings for tags with a `/` prefix. Proposed while roadmap Phase 1 was planned
(`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`) and built in that phase. The project owner has not been
asked.

## Decision

Each package sets `tag-pattern` and `scm.git.describe_command` with a `--match` on its own tag name, requires
`setuptools-scm~=10.0` to build, and sets its own `cache-keys`.

## Alternatives considered

- **`tag.prefix`.** hatch-vcs cannot pass it.
- **`fallback-version`.** It hides a broken checkout.

## Consequences

- `tag-pattern` emits a deprecation warning and may be removed by a later setuptools-scm major.
- The package name appears in the project name, `tag-pattern`, and `--match`. A test fails when they disagree.
- This repository uses SHA-256 object names, which uv 0.14.0 cannot read for `cache-keys`. An existing environment
  shows a new tag only after `uv sync --reinstall-package <name>`.
- A package with no tag of its own builds as `0.1.devN`, which is outside `~=0.1`. A built wheel installs outside the
  workspace only when the Kwatz packages it needs have version tags.

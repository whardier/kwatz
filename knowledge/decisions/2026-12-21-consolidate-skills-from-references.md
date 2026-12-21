---
type: Decision
title: Vendor skills as references and consolidate them
description: Upstream skills are vendored under .reference/ and reach agents only after a planned, verified consolidation into .claude/skills/.
tags: [skills, process]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-21T23:11:53Z" }
---

# Vendor skills as references and consolidate them

## Context

The project first installed 24 upstream skills straight into `.claude/skills/`. Installed that way, an agent loads them
as written: with whatever versions, tools, and defaults their authors chose, overlapping each other, and at full size.
The project owner had already built a process in another project that treats upstream skills as raw material instead,
and asked for it to be carried over.

## Decision

- `scripts/sync-reference-skills.sh` vendors upstream skills into `.reference/skills.sh/`, where no agent loads them.
  Project-specific preference skills go in `.reference/local/`.
- Three skills, run on purpose and in order, turn references into active skills in `.claude/skills/`:
  `/skill-sync-plan`, `/skill-sync-write`, and `/skill-sync-review`.
- The rules are in `.claude/skill-sync/consolidation-rules.md`, and each run is logged in
  `.claude/skill-sync/sync-log.md`.
- The standards and decisions in this bundle override what a reference recommends. Version and security claims are
  verified against current documentation before they are written.
- The official Open Knowledge Format skills are the exception: they are copied through unchanged.

## Consequences

- A newly vendored skill does nothing until a sync run consolidates it.
- Reference roots use `.agents/skills`, because Claude Code would load a nested `.claude/skills` directory.
- Version targets do not exist yet. The first sync run sets them with the project owner, in
  `knowledge/standards/version-targets.md`.
- Context7 is the preferred source for verification and was not configured when this was written.

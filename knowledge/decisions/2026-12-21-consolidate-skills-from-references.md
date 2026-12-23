---
type: Decision
title: Vendor skills as references and consolidate them
description: >-
  Upstream skills are vendored under .reference/ and reach agents only after a planned, verified consolidation into
  .claude/skills/.
x-adr-status: adopted
tags: [skills, process]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T19:17:43Z" }
---

# Vendor skills as references and consolidate them

## Context

**Derivation.** Origin: the project owner's request. On 2026-12-21 (23:05 UTC) they asked for a process they had built
in another project to be carried over, with its steering files and sync skills. On 2026-12-22 (00:00 to 00:06 UTC) they
corrected the first result: `.reference/` holds only what is synced in, every relevant skill is installed after
refinement, and a copied skill names its source. The agent wrote the rules from that material. Sources: the Claude Code
session of 2026-12-21 and 2026-12-22; `.claude/skill-sync/consolidation-rules.md`; `.claude/skill-sync/sync-log.md`.

The project first installed upstream skills straight into `.claude/skills/`. Installed that way, an agent loads them
as written: with whatever versions, tools, and defaults their authors chose, overlapping each other, and at full size.
The project owner had already built a process in another project that treats upstream skills as raw material instead,
and asked for it to be carried over.

## Decision

- `scripts/sync-reference-skills.sh` vendors upstream skills into `.reference/skills.sh/`, where no agent loads them.
  That directory holds exactly what the script downloaded and is never edited. Project-specific preference skills go
  in `.reference/local/`.
- Every vendored skill becomes an active skill. Skills are merged only where they are redundant or contradict each
  other. A skill that is not wanted is removed from the ingest script, not left behind as a reference.
- Three skills, run on purpose and in order, turn references into active skills in `.claude/skills/`:
  `/skill-sync-plan`, `/skill-sync-write`, and `/skill-sync-review`.
- The rules are in `.claude/skill-sync/consolidation-rules.md`, and each run is logged in
  `.claude/skill-sync/sync-log.md`.
- The standards and decisions in this bundle override what a reference recommends. Version and security claims are
  verified against current documentation before they are written.
- The official Open Knowledge Format skills are the exception: they are copied through whole, not consolidated.
  They are still adapted to the project's local requirements, by one recorded patch that the drift check verifies,
  and they carry the provenance block.
- Every active skill names its source and that source's content hash in its frontmatter. `scripts/skill-drift.py`
  compares those hashes with the vendored lock file, so a reference that changed upstream is reported until the skill
  is synced again.

## Alternatives considered

- **Installing upstream skills directly into `.claude/skills/`.** This is what the project did first, and the reason
  for the decision.
- **Activating only the skills relevant today.** The first sync run did this. The project owner corrected it on
  2026-12-22: the skills were vendored because the project will care about them.

## Consequences

- A newly vendored skill does nothing until a sync run consolidates it.
- Reference roots use `.agents/skills`, because Claude Code would load a nested `.claude/skills` directory.
- Skills state versions only from `knowledge/standards/version-targets.md`. Until a thing has a row there, a skill
  may teach it but states no version for it.
- Verification depends on current documentation being reachable. Context7 is the preferred source.

# Local preference reference root

A reference root for **this project's own skills**: house preferences that no upstream catalog covers. It sits alongside
`.reference/skills.sh/` (the upstream skills that `scripts/sync-reference-skills.sh` vendors) and feeds the same
consolidation process.

There are no skills here yet. This README is the standing guidance for when you add them.

## How local skills work here

- **Layout.** A skill is a directory with a `SKILL.md`, under `.reference/local/.agents/skills/<name>/`. Mirror the
  `skills.sh` layout exactly so the sync process discovers skills in both roots identically. `<name>` is kebab-case and
  must match the `name` field in the file's frontmatter.
- **This is a source root, not an active skill.** Skills here are consolidated into `.claude/skills/` by
  `/skill-sync-plan`, then `/skill-sync-write`, then `/skill-sync-review`, the same path as upstream skills. Editing a
  file here does not change agent behavior until it is consolidated. The rules live in
  `.claude/skill-sync/consolidation-rules.md`, which treats reference roots as a list, so this root needs no rule
  change, only content.
- **Not `.claude/skills`.** Claude Code would load a nested `.claude/skills` directory as active skills, which is what
  a reference root must not be.
- **Frontmatter.** Each `SKILL.md` needs a `name` (matching the directory) and a `description` that reads as a routing
  rule: when to load the skill, and a `Not for ...` clause where it would otherwise collide with a neighbor.

## What belongs here

House decisions that are ours, not an upstream project's: naming and layout conventions, default library choices where
the ecosystem offers several, review habits, and anything the project wants applied consistently that no external skill
covers.

When a local skill and an upstream skill disagree, the local one is the house preference. Record the resolution in the
plan like any other conflict.

## What does not belong here

- **Anything `CLAUDE.md` or `knowledge/` already owns.** Those are the source of truth. A skill points at the decision
  or instruction rather than restating it, or the two drift.
- **Restated upstream skills.** If `skills.sh` already covers a topic, consolidation handles it; don't shadow it with a
  local copy.

## Adding the first skill

1. Create `.reference/local/.agents/skills/<name>/SKILL.md` with `name` and `description` frontmatter and the
   preference written out.
2. Run `/skill-sync-plan`. It inventories this root alongside `skills.sh`, resolves any routing collision, and records
   the plan.
3. Run `/skill-sync-write`, then `/skill-sync-review`, to consolidate it into `.claude/skills/` and log the run.

# Plan template

Copy this into this run's plan file at step 10, with status DRAFT. "Records" in
`.claude/skill-sync/consolidation-rules.md` gives the path. Write a fresh file in a new namespace rather than editing an
earlier run's plan.

```markdown
# Skill sync plan

Status: DRAFT
Run date: YYYY-MM-DD
Roots: .reference/skills.sh/.agents/skills (N skills), .reference/local/.agents/skills (N skills)
Active skills before sync: N (last run YYYY-MM-DD) | none
Standards targets verified: YYYY-MM-DD against <sources>
Context7: available | unavailable
Baseline (estimated tokens): always-on A, activation B, on demand C

## Summary

What this run will do, in a few lines per heading, naming the skills. "None." when a heading is empty.

- **Factored out:** <topics dropped, tools ruled out, slices moved to a single owner>
- **Updated:** <skills changing because a decision or version target moved>
- **Refreshed:** <skills changing because their reference changed upstream>
- **Gaps filled:** <new skills, and material no reference supplied or a decision requires>

## Standards review

Every row needs a verdict before any batch is written. `unset`, `behind`, and `security floor` are questions for the
user, not changes to make.

| Target | Standards say | Current reality | Verdict | Source |
| ------ | ------------- | --------------- | ------- | ------ |

## Standards delta

One row per target, tool, or decision that moved, whichever direction it came from.

| Moved | From -> to | Origin | Skills affected | Change |
| ----- | ---------- | ------ | --------------- | ------ |

## Targets

### 1. <name> (NEW | SLIGHT | SUBSTANTIAL), batch <b>

- Sources: <path> (<slice, if partial>)
- Targets: <thing> <version from the standards>
- Owns: <what this skill decides and teaches>
- Drops: <what goes, and why>
- Verify: <item> -> <fix> (<source>)
- Budget: default | <override and reason>
- Related: <name>, <name>

## Resolutions

| ID  | Conflict | Resolution | Decided by |
| --- | -------- | ---------- | ---------- |

## Questions

## User answers

## Progress

- [ ] Batch 1: <name>, <name>

## Corrections

| Skill | Change | Reason | Source |
| ----- | ------ | ------ | ------ |

## Open items
```

## Column notes

- **Verdict** is one of `current` (the standards match reality), `unset` (the standards name no target for this yet, so
  the row carries a proposal), `behind` (a newer stable exists, so the target is a decision the user may want to
  revisit), or `security floor` (an advisory puts our pinned patch below a safe one).
- **Origin** is `standards` when the version targets or a decision was edited, `upstream` when the user moved a target
  after a `behind` or `security floor` row, or `reference` when a vendored reference changed under a skill already
  built from it.

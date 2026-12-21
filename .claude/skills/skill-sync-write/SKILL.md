---
name: skill-sync-write
description: >
  Write one batch of consolidated skills into .claude/skills from the approved sync plan, with verified, secure,
  condensed content. Phase 2 of 3. Run only when the user invokes /skill-sync-write or explicitly asks to write
  skills from the approved sync plan. Not for ordinary coding work.
disable-model-invocation: true
---

# Skill sync: write

Phase 2 of 3. The input is the newest plan, located as "Records" in the rules describes. If it is missing or not
APPROVED, stop and point the user to `/skill-sync-plan`.

Scope is the batch or target the user names. Otherwise it is the first unchecked batch in the plan's Progress list.
Write one batch per run unless the user asks for more.

## Before writing

- Reread `.claude/skill-sync/consolidation-rules.md`, especially "Technology standards," "Writing for tokens," and
  "Currency and security." Then read each target's plan entry and the Resolutions table.
- Reread `knowledge/standards/version-targets.md` and `knowledge/decisions/` for every target in this batch. The
  version a skill states comes from the standards, never from the reference or from recall. If the plan's "Standards
  review" has an unanswered `unset`, `behind`, or `security floor` row for a target in this batch, stop and raise it
  before writing.
- Check whether Context7 tools are available. If that changed since the plan was written, update the plan.

## For each target

1. **Read the sources in full**: `SKILL.md` and every listed `references/` file. For a partial source, read only the
   slice the plan assigns. Then get leads by running the "Security and staleness" greps from the rules' "Checks"
   section against the source directory under `.reference/`.
2. **Decide what survives.** Keep what the model would get wrong or can't know: our decisions, version deltas, gotchas,
   security fixes, and procedure. Apply every resolution that touches this target. Drop the rest. When the reference
   targets a different version than the standards do, the standards win: rewrite to the target rather than carrying
   the reference's version forward, and drop what only the old one needed.
3. **Verify** every flagged item and every version or API claim you keep, using the verification chain. Apply the
   source's current, secure equivalent and add a Corrections row for each change. If no source confirms a
   security-sensitive item, leave it out and add it to Open items.
4. **State the target** once near the top, so a reader knows which API surface applies.
5. **Write `.claude/skills/<name>/SKILL.md`** with this shape:

   ```markdown
   ---
   name: <name>
   description: >
     Load when <triggers>. Covers <scope>. Not for <neighbor> (<other-skill>).
   sources:
     - path: .reference/skills.sh/.agents/skills/<source>
       date: YYYY-MM-DD
   ---

   # <Title>

   <Rules and procedure. Established methods by name plus our delta. Examples only where the exact shape matters.>

   ## Related skills

   When the task touches one of these areas, load that skill by name instead of guessing.

   - `<name>` (`.claude/skills/<name>/`): load when <trigger>.
   ```

   - Use today's date for each source. When re-syncing an existing skill, keep its earlier `sources` entries.
   - Add `references/` only as the rules allow, and give each file a "read when" line in `SKILL.md`.
   - Copy the Open Knowledge Format skills through as the rules describe: the whole directory, unchanged, with no
     `sources` or "Related skills" added. Then run the validator on `knowledge/`.

6. **Check the result.** Run "Integrity" and "Security and staleness" from "Checks", scoped to
   `.claude/skills/<name>`.
   - Fix every integrity hit, and run the budget screen. Over the 12,000 ceiling needs a fix or a recorded reason;
     over the 6,000 target is only worth a second look at what the body is carrying.
   - A security or staleness hit can stay only if it's intentional, such as a "don't do this" example.
   - A dangling link to a skill a later batch will write is expected; note it and move on.
   - Check the Markdown rules in "Writing for tokens" on every file you wrote.

7. **Record progress.** In the plan's Progress list, check off the target and note its characters before and after,
   measured with the "Measure" commands run on the sources and then on the new skill.

## Existing skills

Apply SLIGHT changes directly. Make a SUBSTANTIAL change only if the approved plan covers it. Otherwise add it to Open
items and ask the user.

## Finish the batch

Report in a few lines:

- The targets you wrote.
- Estimated tokens before and after.
- The number of corrections, naming each security fix.
- Open items.

Then name the next step: the next batch, or `/skill-sync-review` once every batch is checked. After the pilot batch,
ask whether any rule should change before continuing. Don't commit. Review proposes the commits.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `skill-sync-plan` (`.claude/skills/skill-sync-plan/`): load when there's no approved plan, or when a conflict needs
  re-planning.
- `skill-sync-review` (`.claude/skills/skill-sync-review/`): load when every batch is written and the user asks to
  finish the sync.

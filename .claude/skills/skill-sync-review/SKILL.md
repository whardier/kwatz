---
name: skill-sync-review
description: >
  Finish a reference-skill sync: validate the active skills, compare token cost to the plan's baseline, log the run,
  and propose commits. Phase 3 of 3. Run only when the user invokes /skill-sync-review or explicitly asks to review
  or finish a reference-skill sync. Not for code review.
disable-model-invocation: true
---

# Skill sync: review

Phase 3 of 3. The input is the newest plan, located as "Records" in the rules describes. If any batch is still
unchecked, name it and offer to review what exists so far. A partial review doesn't log the run or mark the plan DONE.

Read `.claude/skill-sync/consolidation-rules.md` before starting.

## Steps

1. **Validate.** Run "Integrity", "Security and staleness", and the budget screen from the rules' "Checks" section over
   all of `.claude/skills`.

   By this phase there are no expected hits: fix each one, or record in the plan why it stays. Over the ceiling is an
   error and stays only if the plan gave that target a budget with a reason. Over target is not: list those skills in
   the plan so the next run can see which bodies are growing, and move on.

2. **Routing.** Run "Routes" over `.claude/skills`.
   - Check each pair of skills that could load on the same prompt against the plan's Resolutions. Tighten any
     descriptions that still collide.
   - Confirm that every planned target exists and that nothing unplanned was added.
   - Run `scripts/skill-drift.py`. It must pass: every reference skill is the source of a current active skill.
3. **Standards conformance.** Read `knowledge/standards/version-targets.md` and `knowledge/decisions/` again, and for
   every skill confirm that the version it states matches the standards, that no guidance for an older or unreleased
   major survived, and that a stale name appears only as a named correction. A skill that targets something the
   standards don't name goes back to `skill-sync-write`. Every "Standards review" row in the plan must carry a verdict
   and, where the verdict was `unset`, `behind`, or `security floor`, the user's answer.
4. **Content spot check.** For each skill, confirm that:
   - It follows its resolutions, the standards, and the project constraints in the rules. No tool that a decision
     ruled out, and no pre-release target, appears unless the plan allows it.
   - Established methods are named with our delta, not re-described.
   - Siblings split from one topic link to each other.
   - It's in American English and follows the Markdown rules in "Writing for tokens".
5. **Measure.** Run the "Measure" commands over `.claude/skills`. Compare each loading level with the plan's baseline,
   using the same commands the plan recorded, and write the result into the plan. If a level grew, say why.
6. **Log the run** in this run's dated section of `.claude/skill-sync/sync-log.md`. This is the only record a later run
   reads, so anything it needs has to land here. Keep it short even so; the plan holds the detail:
   - Summary: rewrite "Summary (planned)" at the top of the section as what happened, under the four headings
     "Records" in the rules defines, and rename it "Summary". Add a last line for anything planned and not done.
   - Standards: the date the targets were verified, the sources used, and any target the user moved during the run. A
     later run reads this to know how stale the targets are.
   - Results: the targets written, and estimated tokens before and after.
   - Corrections: the count, plus one line per security fix.
   - Open items, including follow-up work. Remove the open items this run finished.

   Confirm that every user decision from the run that set or moved a standard has its record in
   `knowledge/decisions/`, and run the validator on `knowledge/` as `CLAUDE.md` describes. Then set the plan's status
   to `DONE (YYYY-MM-DD)`.

7. **Propose commits** in Conventional Commits form, staging explicit paths. For example:
   - `feat(skills): add consolidated skills from reference sync` (`.claude/skills/`)
   - `docs(skills): log YYYY-MM-DD reference skill sync` (`.claude/skill-sync/sync-log.md`)
   - `docs(knowledge): record version targets` (`knowledge/`)

   The plan is never one of them: it is gitignored scratch. Commit only when the user says yes.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `skill-sync-write` (`.claude/skills/skill-sync-write/`): load when review finds a target that needs rewriting, not
  just a small fix.
- `skill-sync-plan` (`.claude/skills/skill-sync-plan/`): load when review finds a conflict the plan didn't resolve.

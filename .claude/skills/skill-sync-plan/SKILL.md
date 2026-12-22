---
name: skill-sync-plan
description: >
  Plan a reference-skill sync: inventory .reference/* skills against .claude/skills, resolve conflicts, and get a
  consolidation plan approved. Phase 1 of 3. Run only when the user invokes /skill-sync-plan or explicitly asks to
  plan a reference-skill sync. Not for ordinary coding work.
disable-model-invocation: true
---

# Skill sync: plan

Phase 1 of 3: plan, then `skill-sync-write`, then `skill-sync-review`. The output is an APPROVED plan in this run's own
dated `tmp/` namespace, created per "Records" in the rules. This phase never writes under `.claude/skills/`.

## Read first

- `.claude/skill-sync/consolidation-rules.md`: the rules. Every step below applies them, especially "Goals," "Conflict
  precedence," and "Grouping."
- `.claude/skill-sync/sync-log.md`: prior resolutions and user decisions. They stand, so don't ask about them again.
- The standards, in full, every run: every file in `knowledge/decisions/`, and
  `knowledge/standards/version-targets.md` if it exists. No skill may target a version the standards don't name.
- `CLAUDE.md`, for the rules on recording decisions.

If the newest plan isn't DONE, resume it in place unless the user asked for a fresh one. If it is DONE, this is a
re-sync: start a new namespace and let steps 1 and 2 decide what, if anything, changed. Never edit a DONE plan.

## Steps

1. **Review the standards against reality**, as "Technology standards" in the rules requires. Check whether Context7
   tools are available and record the answer.
   - If `knowledge/standards/version-targets.md` exists, re-verify every target a skill in scope states or depends on,
     record the date and sources in the plan header, and write one "Standards review" row per target with a verdict.
     Carry every `behind` and `security floor` row into step 11 as a question.
   - If it does not exist, list the runtimes, libraries, and tools the reference skills in scope depend on, verify the
     current stable version of each, and write one "Standards review" row per target with the verdict `unset` and a
     proposed target. Carry the proposal into step 11 as a question. Nothing is a standard until the user approves it.

2. **Standards delta.** When `.claude/skills` already holds consolidated skills, the run starts from them, not from the
   references. Take the newest run date from the sync log, then:
   - `git log -p --since=<date> -- knowledge/standards knowledge/decisions` and list every version target, tool, or
     decision that moved.
   - `scripts/skill-drift.py` and list every skill it reports as anything but `current`: its reference changed after
     the skill was built from it. For a source under `.reference/local/`, which has no hash, use
     `git log --since=<date> --name-only -- .reference/local/`.
   - For each moved item, name the skills whose stated target, config snippet, or Related entry depends on it, and mark
     each SLIGHT or SUBSTANTIAL. A moved target puts every skill that depends on it in scope even when its reference
     didn't change.

   Record all of it under "Standards delta". Stop and say there is nothing to sync only when that table is empty, every
   "Standards review" verdict is `current`, and every skill's stated target already matches the standards.

3. **Baseline.** Run the "Measure" commands from the rules' "Checks" section against each `.reference/*` root and
   against `.claude/skills`. Record the totals for each loading level in the plan, naming the commands used so the
   review phase compares like with like.
4. **Route from frontmatter.** Run "Routes" over both. Using only that output, list the prompt shapes that would load
   two or more skills. Each one is a routing collision to resolve.
5. **Read.** Read every source `SKILL.md` in full. For `references/`, read the headings (`rg -uun '^#'`) and the
   "Security and staleness" hits, and read a file in full only when a decision depends on it. The write phase reads
   each target's sources in full.
6. **Decide targets** with the grouping rules. The default is one target per source. Map every source to a target. A
   source with no target, or a whole topic area dropped from one, is a question for the user in step 11, not a
   decision to record.
7. **Resolve every conflict**, both routing collisions and contradictory guidance, using the precedence order. Write
   one row per conflict: the conflict, the resolution, and the rule that decided it. New rows take the next free R
   (routing) or C (contradiction) ID after those in the sync log.
8. **Verification list.** For each target, list every flagged item: what it is, the fix if known, and where to verify
   it (Context7 library, MCP server, or URL).
9. **Batches.** Number them 1 to N with no gaps, and put each target in exactly one.
10. **Write the plan** with status DRAFT, into a namespace you create for this run
    (`mkdir -p tmp/$(date +%F)-skill-sync`). Read `references/plan-template.md` for the shape and what each column
    means. Fill in its Summary last, from the targets and the Standards delta, so the user can see what the run will
    factor out, update, refresh, and fill before approving it.
11. **Ask the user.** Ask only what precedence can't settle, at most three questions per round, then stop and wait.
12. **Apply the answers.**
    - Record them under "User answers" and update the affected targets and batches.
    - Write approved version targets to `knowledge/standards/version-targets.md`, and record each decision that sets or
      moves a standard or rules a tool in or out in `knowledge/decisions/`, both as `CLAUDE.md` describes. Add a
      pattern to the rules' "Security and staleness" greps for each tool ruled out.
    - Set the status to `APPROVED (YYYY-MM-DD)`.
    - Add a dated section for this run to the sync log, newest first. Open it with "Summary (planned)", the four
      headings "Records" in the rules defines, copied from the plan's Summary. Then: roots, the date the standards
      targets were verified, new resolution rows, user decisions, and open items.
    - Tell the user the next step: `/skill-sync-write` for batch 1.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `skill-sync-write` (`.claude/skills/skill-sync-write/`): load when the plan is APPROVED and the user asks to write a
  batch.
- `skill-sync-review` (`.claude/skills/skill-sync-review/`): load when every batch is written and the user asks to
  finish the sync.

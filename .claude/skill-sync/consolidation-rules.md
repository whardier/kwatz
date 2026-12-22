# Skill consolidation rules

These rules govern turning reference skills under `.reference/*` into active skills under `.claude/skills/`. The rules
live here; the procedure lives in three skills that are run on purpose, in order:

1. `/skill-sync-plan`: inventory, resolve conflicts, write the plan, get it approved.
2. `/skill-sync-write`: write every approved batch, verifying as it goes and recording progress after each.
3. `/skill-sync-review`: validate, measure, log the run, and propose commits.

All three run the checks in "Checks" below. The commands are the procedure; the one helper is `scripts/skill-drift.py`,
which compares active skills with the reference lock file.

`.reference/skills.sh/` holds exactly what `scripts/sync-reference-skills.sh` downloaded. Nothing in this process, and
no agent, edits a file under it. Refined skills are new files under `.claude/skills/`.

This file is not loaded automatically. The three skills read it, and nothing else needs it.

## Goals, in priority order

When two goals pull against each other, the earlier one wins.

1. **Everything vendored becomes active.** A reference skill is vendored because the project will care about it, so
   the default outcome for every one is an active skill under `.claude/skills/` that covers the same ground. A sync is
   not finished while a reference skill has no active skill built from it, and `scripts/skill-drift.py` fails until
   each one does. A skill the project no longer wants is removed from `scripts/sync-reference-skills.sh`, not skipped.
   Dropping a whole topic area from one needs the user's approval in the plan, not just a reason.
2. **Fit our requirements.** The standards and recorded user decisions override whatever a reference recommends. Every
   run re-reads them and re-verifies their targets first, as "Technology standards" describes.
3. **Secure and current.** No insecure default, deprecated API, or pre-release target survives consolidation.
4. **Settle conflicts before writing.** Every routing collision and contradiction gets a resolution in the plan, so
   writing needs no back and forth.
5. **Fewer tokens** at all three loading levels: always-on (name and description, paid every session), activation
   (`SKILL.md`), and on demand (`references/`). This shapes how a skill is written. It is never a reason to leave a
   skill out.
6. **Actionable.** A skill tells the agent what to do in this repo, not what a topic is.

## Conflict precedence

Resolve each conflict with the first rule that decides it. Ask the user only when none does, or when the answer trades
away security, drops a capability, or changes scope.

1. An explicit user decision: from this run, recorded in `knowledge/decisions/`, or recorded in the sync log.
2. Project instructions: `CLAUDE.md`, then the standards (see "Technology standards").
3. A prior resolution in the sync log. Reopen it only if its premise changed.
4. The tool's current official docs, verified as described under "Currency and security."
5. The reference text.

## Grouping

The default is one active skill for each reference skill, refined in place: same subject, our targets, corrected and
condensed. Combine or divide only where the list below calls for it.

- **Merge** only sources that are redundant (they load on the same prompts and teach the same thing) or that
  contradict each other so directly that two skills could not both be followed.
- **Move a slice** to a single owner when several sources teach the same sub-topic (for example README templates go to
  `documentation-and-adrs`). The donor keeps at most a one-line pointer.
- **Keep separate** when the triggers differ, even if the topics are adjacent. Two lean skills beat one that loads for
  both.
- **Split** only a large source whose parts load on clearly different triggers.
- **Drop** content, not skills: what a standard or decision rules out, what a configured MCP server serves on demand,
  or what a capable model already knows. A reference skill is never left out; one the project no longer
  wants is removed from the ingest script.
- Don't merge to reach a target count, and don't create umbrella skills.

Batches are units of progress and review, not ownership. Put siblings that cross-link or share sources in the same
batch, and keep Open Knowledge Format in a batch of its own. The write phase works through every batch in one run.

## Writing for tokens

- **One version target, no migration content.** A skill states its target version from the standards once, near the
  top, and carries guidance for that version only. Drop porting guides from older majors and previews of unreleased
  ones, however close. The exception is a one-line correction where the current API name differs from what a model is
  likely to recall: name the current one and the stale one once, so the stale one is recognized and rejected. That
  belongs in the body, not a reference file.
- **Say where to look.** When a tool's canonical docs describe a version we do not run, the skill names the right
  source and the version to pin.
- **Cut what the model already knows.** Keep what it would get wrong or can't know: our decisions, version deltas,
  gotchas, security fixes, and procedure. Generic tutorials, API tours, and "what is X" sections go.
- **Name it, then give the delta.** When a source re-describes an established, attributable method (Repository,
  Conventional Commits, Dead Letter Channel), name the method and write only what we do differently. Never compress
  deterministic, tool-checked content this way, such as lint rule IDs or exact YAML, JSON, or TOML shapes.
- **The description is a routing rule.** It says when to load the skill and names only this skill's aspect. It may end
  with a "Not for ... (other-skill)" clause when that prevents a collision. It is paid every session, so keep it short.
- **Budgets.** These are the defaults, in characters, for the whole file including frontmatter. "Checks" measures them
  with `wc -m`. Each body budget is a range: write to the target, treat the ceiling as the hard limit. Between the two
  needs no justification; over the ceiling is an error unless the plan gave that target a budget with a reason.
  - Description: 350, flat. This one does not scale with the others, because it is the only level paid every session
    whether the skill loads or not.
  - `SKILL.md`: target 6,000, ceiling 12,000.
  - Each `references/` file: target 6,000, ceiling 12,000.
  - All `references/` files for one skill: target 16,000, ceiling 32,000.
  - Above target is not a defect, but it is a prompt to ask whether the body is carrying something a `references/` file
    or a neighboring skill should own.
- **`references/` are condensed, never copied.** Use one only for a distinct sub-task that not every activation needs,
  and name it in `SKILL.md` with a "read when" line. Drop restated code, duplicate examples, and anything another skill
  owns. The Open Knowledge Format copy-through is the only exemption.
- **No plan IDs** (`C10`, `R5`) in skills. They mean nothing to a reader later; write the rule itself.
- Prose is American English. Markdown ends with exactly one trailing newline, has no consecutive blank lines, and has
  blank lines around lists and fenced blocks.

## Naming

- Every skill name is kebab-case (for example `python-testing`), and the directory name matches the `SKILL.md` `name`
  field exactly.
- Convert non-kebab source names when renaming or merging.
- **Ecosystem prefix.** A skill whose guidance only applies to one language or ecosystem carries that ecosystem's
  prefix, even when the tool's own name doesn't need the disambiguation: `python-uv`, `python-fastapi`,
  `python-architecture-patterns`. This keeps a stack's skills adjacent in listings and makes the routing boundary
  obvious from the name alone. A new ecosystem gets its own prefix when its first skill arrives.
- Skills that apply across ecosystems take no prefix: `git-commit`, `documentation-and-adrs`, `agentic-eval`.
- The prefix is for the ecosystem a skill _advises on_, not the runtime it happens to execute under.
- **A rename has four places to update, not one.** The `.claude/skills/<name>/` paths, the bare names inside a
  description's "Not for ... (`<name>`)" clause, the "Related skills" entries, and any mention in `CLAUDE.md`, the
  scripts and hooks, or the sync log's open items. "Checks" catches the first two. The rest need a read, because a
  grep for a bare name mostly returns the package of the same name. Historical sync log rows keep their original
  names; the newest section carries the mapping.

## Open Knowledge Format skills are copied through

- **Copy them through under their upstream names, then adapt them to the project's local requirements with the
  one recorded patch.** `okf-generate` and `okf-consume` are the official skills from the Open Knowledge Format
  repository. `CLAUDE.md` and `scripts/okf-validate-hook.sh` call `.claude/skills/okf-generate/scripts/validate.py`
  and `.claude/skills/okf-consume/scripts/scan.py`, so the names, the scripts, and the upstream frontmatter keys
  stay as upstream ships them.
- **The patch is `.claude/skill-sync/patches/okf-local.patch`.** It holds every difference from the reference.
  Today that is one requirement: the validator and the scan script accept the project's decision statuses
  (`provisional`, `adopted`, `divesting`), and the lines of skill text that list valid statuses name them. The
  reason is in `knowledge/decisions/2026-12-22-decision-status.md`. Each changed script carries a notice that the
  project modified it, as its Apache-2.0 license asks. A further local requirement is planned as SUBSTANTIAL in a
  sync run and goes into the patch, never into the active copy alone.
- **The other addition is provenance.** Every active skill says where it came from, so the copy's `SKILL.md` gains
  the same `sources` block "Provenance" describes: path, date, and lock-file hash.
- **Never merge them** into another skill, pull other guidance into them, or condense them. Budgets and the "Related
  skills" section do not apply.
- **`scripts/skill-drift.py` checks both things**: that the recorded hash still matches the lock file, and that every
  file matches its reference with the patch applied, apart from the `sources` block. `CHANGED` means the reference
  moved: copy the directory through again, apply the patch (`patch --strip=1` from `.claude/skills`), restore the
  block with the new date and hash, and run the validator on `knowledge/`. If the patch no longer applies, stop and
  ask. `EDITED` means the active copy holds a change the patch does not: restore it, or move the change into the
  patch through a sync run.
- **Project-specific Open Knowledge Format rules belong in `CLAUDE.md`**, not in these skills. The decision
  statuses in the patch are the one exception.
- Anything about the Open Knowledge Format, its bundles, or its tooling counts as Open Knowledge Format material.

## Reference sources

- Two roots exist: `.reference/skills.sh/.agents/skills/`, populated by `scripts/sync-reference-skills.sh` from
  upstream catalogs and pinned in `.reference/skills.sh/skills-lock.json`, and `.reference/local/.agents/skills/`, the
  project's own house-preference skills (see `.reference/local/README.md`).
- Treat roots as a list; the same rules apply across all of them.
- Never edit a file under `.reference/skills.sh/`. It is vendored and hash-pinned; rerun the script to change it.
- Reference roots use `.agents/skills`, not `.claude/skills`, on purpose: Claude Code would load a nested
  `.claude/skills` directory as active skills.

## Technology standards

The standards are the authority for what every skill targets. They are:

- the decisions in `knowledge/decisions/` whose `status` is `provisional`, `adopted`, or `divesting`. A skill built
  on a `divesting` decision adds nothing new on it and says the project is moving away. A `draft` record is listed
  in the plan as pending and changes no skill, and a `deprecated` one is taken out of skills; and
- the version targets in `knowledge/standards/version-targets.md`: which major, minor, or patch floor applies to each
  runtime, library, and tool, and the date each was last checked.

**The version targets file does not exist until the first sync run creates it.** While it is missing, no target has
been set: `skill-sync-plan` proposes the targets that the skills in scope need, verified against the chain below, and
asks the user. What the user approves is written as an Open Knowledge Format concept following `CLAUDE.md`, and
significant choices also get a decision record.

- **Read them every run, and never target from memory or from a reference.** A reference was written against whatever
  was current when its author wrote it, and a model recalls something older still. The standards win over both. A skill
  never names a version the standards don't.
- **Re-verify the targets themselves.** Confirm every target a skill in scope states or depends on against the
  verification chain below, and record the date and the sources in the plan. A target nobody has checked in months is
  an assumption, not a standard.
- **Standards lead, skills follow, never the reverse.** When reality has moved past the standards (a new stable major,
  or an advisory above our patch floor), that is a question for the user, not a change to make. Record it with a
  verdict, ask, and let the user decide whether the standards move. Retargeting a skill on your own initiative silently
  forks the standard. Raise a security floor as soon as it is found rather than waiting for the batch it affects.
- **A moved target pulls its dependents into scope.** When a target changes, every skill that states that version,
  configures against it, or relies on its behavior is in scope for the run, even when its reference didn't change. Bump
  the stated version, apply the real deltas, and delete what the old version made necessary, all in the same change.
- **Adapt, don't accumulate.** Retargeting replaces guidance; it never layers a new version beside the old one. The
  older major's instructions come out.
- **One value, many copies.** A floor such as the Python version appears in `requires-python`, type-checker settings,
  Docker base images, and typing notes. When it moves, change every copy in one change.

## Currency and security

- **The plan flags; writing verifies.** The plan lists each version-, security-, or staleness-sensitive item per
  target, with the source to check it against. Start from the "Security and staleness" greps in "Checks". Writing
  verifies every flagged item and any other version or API claim it keeps.
- **Verification chain.** Use the first source that covers the item:
  1. Context7: resolve the library ID, then query the specific API. Check whether its tools are available at the start
     of each phase and record the answer in the plan; subagents may not be able to reach it.
  2. An MCP server configured for that tool in `.mcp.json`, if there is one.
  3. The tool's canonical docs, its package registry, or an official security advisory, named by URL.

  Never verify from memory, from the reference's own claims, or from an unnamed web search.

- **Verify the construct, not just the version.** When a skill tells the reader to use a named thing (a config key, a
  template section, a diagram type, a documented practice), confirm that thing is still current, not merely that the
  version number around it is. A reference can be perfectly in-date and still instruct you to build on something its
  upstream has retired.
- **Correct, don't just flag.** Apply the current, secure equivalent that the source specifies. Never invent a fix.
- **Log every correction** in the plan's Corrections table: skill, change, reason, and source. Review summarizes them
  into the sync log.
- **Fail closed.** If no source confirms a security-sensitive item, don't write it. Record it under the plan's open
  items and raise it with the user.

## Checks

Run these from the repo root. Swap `.claude/skills` for a reference root or a single skill directory to scope any of
them. Every `rg` here passes `-uu` on purpose: without it an ignore file silently drops a subtree and the check reports
a clean zero. Before trusting any empty result, rerun the same command against a path you know matches.

The `skill-sync-*` skills are excluded from the measurements because they are not consolidated output. The Open
Knowledge Format skills are measured, since they cost tokens, but are exempt from the budgets and the content greps.

### Measure

Characters, not tokens; divide by 4 for a token estimate. Record the baseline and the final numbers with the same
commands, since the comparison only holds against itself.

```bash
# activation: every SKILL.md, paid when a skill loads
find .claude/skills -name SKILL.md -not -path '*/skill-sync-*/*' -exec cat {} + | wc -m
# on demand: every references/ file
find .claude/skills -path '*/references/*.md' -not -path '*/skill-sync-*/*' -exec cat {} + | wc -m
# always-on: name and description, paid every session
find .claude/skills -name SKILL.md -not -path '*/skill-sync-*/*' -exec awk \
  'FNR==1{d=0} /^---[ \t]*$/{d++; next} d==1 && !/^sources:/ && !/^ *- path:/ && !/^ *date:/ && !/^ *hash:/' \
  {} + | wc -m
```

### Routes

Dump every skill's routing frontmatter, then read it for prompt shapes that would load two or more skills. Each one is
a routing collision to resolve.

```bash
find .claude/skills -name SKILL.md | sort | xargs awk \
  'FNR==1{d=0; printf "\n== %s\n", FILENAME} /^---[ \t]*$/{d++; next} d==1'
```

### Integrity

Each block prints nothing when the tree is clean. A hit is an error, not a warning.

```bash
# names match directories, and required keys exist
mkdir -p tmp/skill-sync
find .claude/skills -name SKILL.md | sort > tmp/skill-sync/skills.txt
while IFS= read -r file; do
  dir=$(basename "$(dirname "$file")")
  nm=$(awk '/^name:[ \t]*/{sub(/^name:[ \t]*/,""); print; exit}' "$file")
  [ "$dir" = "$nm" ] || printf 'name mismatch: %s declares %s\n' "$file" "$nm"
  grep -q '^description:' "$file" || printf 'no description: %s\n' "$file"
done < tmp/skill-sync/skills.txt

# cross-links resolve to a skill that exists
sed 's#/SKILL\.md$##; s#.*/##' tmp/skill-sync/skills.txt | sort -u > tmp/skill-sync/have.txt
rg -uuoN --no-filename '\.claude/skills/([a-z0-9-]+)/' -r '$1' .claude/skills --glob '*.md' \
  | sort -u > tmp/skill-sync/linked.txt
comm -23 tmp/skill-sync/linked.txt tmp/skill-sync/have.txt   # dangling links

# every references/ file is linked from a SKILL.md
find .claude/skills -path '*/references/*.md' | sort > tmp/skill-sync/reffiles.txt
awk -F/ '{print "references/" $NF}' tmp/skill-sync/reffiles.txt | sort -u > tmp/skill-sync/refhave.txt
rg -uuoN --no-filename 'references/[A-Za-z0-9._-]+\.md' .claude/skills --glob '*.md' \
  | sort -u > tmp/skill-sync/reflinked.txt
comm -23 tmp/skill-sync/refhave.txt tmp/skill-sync/reflinked.txt   # orphans

# a skill named in a description's "Not for ... (<name>)" clause exists; the cross-link
# check above misses these because they are bare names, not .claude/skills/<name>/ paths
find .claude/skills -name SKILL.md -exec awk \
  'FNR==1{d=0} /^---[ \t]*$/{d++; next} d==1' {} + \
  | rg -oN '\(([a-z][a-z0-9-]*)\)' -r '$1' | sort -u > tmp/skill-sync/named.txt
comm -23 tmp/skill-sync/named.txt tmp/skill-sync/have.txt   # names no skill has

# every reference skill has a current active skill, and the copied-through skills match their reference plus
# the recorded patch
scripts/skill-drift.py
```

Then check the budgets in "Writing for tokens". Report both thresholds, since only the ceiling is an error:

```bash
# over the 12,000 ceiling: an error unless the plan recorded a reason
find .claude/skills \( -name SKILL.md -o -path '*/references/*.md' \) -not -path '*/okf-*/*' -size +12000c
# over the 6,000 target: worth a look, not a failure
find .claude/skills \( -name SKILL.md -o -path '*/references/*.md' \) -not -path '*/okf-*/*' -size +6000c
# all of one skill's references together: target 16,000, ceiling 32,000
find .claude/skills/<name> -path '*/references/*.md' -exec cat {} + | wc -m
```

`-size +Nc` counts bytes, not characters, so it over-reports slightly on multibyte text. That is the safe direction for
a screen: `wc -m` the files it returns to get the real number before calling anything an overrun.

### Security and staleness

Leads, not verdicts: triage every hit. Prose that names a banned tool to forbid it, and a deliberate "don't do this"
example, both match and both stay.

```bash
# unmaintained or insecure libraries, and tools a decision or standard has ruled out
rg -uun -i -e '\bpython-jose\b' -e '\bfrom jose\b' -e '\bpasslib\b' -e '\bmemory_profiler\b' \
  -e '\btwine\b' -e '\bsetup\.py\b' -e '\bsetuptools\b' -e '\bmypy\b' -e '\bpyright\b' \
  -e '\bblack\b' -e '\bisort\b' -e '\bflake8\b' -e '\bpip3? install\b' -e '\brequirements[\w-]*\.txt\b' \
  -e '\bpoetry\b' -e '\bpipenv\b' .claude/skills --glob '!**/okf-*/**'

# stale APIs
rg -uun -e '\bclass Config:' -e '\.from_orm\(' -e '\.parse_obj\(' -e '@(root_)?validator\b' \
  -e '\bget_event_loop\(\)' -e 'AsyncClient\(\s*app\s*=' \
  -e '\bfrom typing import\b.*\b(List|Dict|Set|Tuple|Optional|Union)\b' \
  -e '\bdatetime\.(now|utcnow)\(' -e '\b(Magic|Async)Mock\b' -e '\buv-pre-commit\b' \
  .claude/skills --glob '!**/okf-*/**'

# insecure defaults
rg -uun -e 'allow_origins\s*=\s*\[\s*."\*".\s*\]' -e '\bcors:\s*true\b' \
  -e 'jwt\.(decode|verify)\(' \
  -e '(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*."[^"\s]{8,}"' .claude/skills --glob '!**/okf-*/**'

# unpinned supply chain and pre-release targets
rg -uun 'uses:\s*\S+/\S+@' .claude/skills | rg -v '@[0-9a-f]{40}|@<'
rg -uun '^\s*FROM\s+\S*[:/]\S*' .claude/skills | rg -v '@sha256:|@<'
rg -uun '\b[0-9]+\.[0-9]+\.[0-9]+-(0|alpha|beta|rc)\b' .claude/skills
```

`jwt.decode(` matches every call, pinned or not, because the `algorithms` argument often sits on a later line. Open
each hit and confirm the argument is present.

The first block is a starting list. When a decision or a version target rules a tool out (a package manager, a linter,
a logging library), add its pattern there in the same change, so later runs catch references that still teach it.

## Project constraints every skill honors

These come from `knowledge/decisions/`. Reread that directory each run; this list is a reminder, not the source.

- **Docker is the primary target, on `linux/amd64` and `linux/arm64`, published to the GitHub container registry.** Examples that build or run containers must work on both
  architectures. Don't keep guidance that depends on an amd64-only image or wheel without saying so.
- Container images are pinned by digest and CI actions by commit SHA wherever a skill shows them.

## Cross-skill discovery

- Every consolidated skill ends with a "Related skills" section. Each entry gives the kebab name, the
  `.claude/skills/<name>/` path, and a one-line "load when" note.
- The section says: "When the task touches one of these areas, load that skill by name instead of guessing."
- Siblings split from one topic link to each other.

## Provenance

- Frontmatter carries a `sources` list. Each entry is the reference skill's path from the project root, the date it
  was used (ISO `YYYY-MM-DD`), and its `hash`: the `computedHash` that `.reference/skills.sh/skills-lock.json` held for
  that skill on that date. A source under `.reference/local/` has no lock entry and so no `hash`. There are no upstream
  or license fields, and source `license` and `allowed-tools` keys are dropped.
- **The hash is how drift is found.** `scripts/skill-drift.py` compares each recorded hash with the lock file and
  names every active skill whose reference changed upstream. `scripts/sync-reference-skills.sh` runs it after
  vendoring, and `skill-sync-plan` runs it at step 2. A skill it reports as `CHANGED` is in scope for the next run.
- A skill built from several references lists every one. The plan records which slice a partial source contributed.
- On a re-sync, keep the earlier entries and add an entry with the new date.

```yaml
sources:
  - path: .reference/skills.sh/.agents/skills/python-testing-patterns
    date: 2026-12-21
    hash: 1f0c...e9a2
```

## Records

- **Plan:** the working record of one run: status, targets, resolutions, verification list, questions and answers,
  progress, corrections, and open items. A run resumes from it across sessions.
  - It is scratch, so it lives under the gitignored `tmp/` directory in a dated namespace,
    `tmp/<YYYY-MM-DD>-skill-sync/plan.md`, because sync runs recur and need telling apart. A second run on one day adds
    a letter (`2026-12-21b-skill-sync`). Each run creates its own; none is overwritten, moved, or cleaned up.
  - "The plan" always means the newest of those. Find it, don't assume it:

    ```bash
    find tmp -maxdepth 2 -name plan.md -path '*-skill-sync/*' | sort | tail -1
    ```

    Empty output means there is no plan. Key the search on the file, not the directory: a glob plus `ls` prints the
    current directory when nothing matches, which reads as a result, and an abandoned empty namespace would otherwise
    look like a plan.

  - Being under `tmp/` means it is never committed, and that searching it needs `rg -uu` or the search returns a silent
    zero.
  - The sync log, not the plan, is what a later run reads. Anything it needs goes there before the plan is marked DONE.
    Earlier plans stay on disk as evidence of how a run went, not as an input.

- **Sync log:** `.claude/skill-sync/sync-log.md` is the durable record. Newest run first, it holds resolutions, user
  decisions, a corrections summary, and open items, including follow-up work. Earlier sections stay intact.
- **Each run's section opens with a Summary** that a reader can take in without the tables below it. It has four
  fixed headings, each a short list naming the skills involved, or "None." when empty:
  - **Factored out:** topics dropped, tools ruled out, and slices moved to another skill as their single owner.
  - **Updated:** skills changed because a decision or a version target moved.
  - **Refreshed:** skills changed because their vendored reference changed upstream.
  - **Gaps filled:** new skills, and material added that no reference supplied or that a decision required.

  The plan phase writes it as intent, under "Summary (planned)". The review phase rewrites it as what happened,
  renames it "Summary", and adds a last line for anything planned and not done.
- **Decisions:** a user decision that sets or moves a standard, rules a tool in or out, or changes these rules is also
  recorded in `knowledge/decisions/` as `CLAUDE.md` describes. The sync log links to the record instead of restating
  it.
- **A contradiction can expose a project decision.** When resolving one settles how project code is written or built
  (where tests live, the import style, how images are pinned), it is a project decision that the sync happened to
  surface, not a sync artifact. Record it as `CLAUDE.md` describes: one record per subject, named for the subject,
  with `status: draft` until the user agrees. The sync log row links to it. Resolutions about what a skill covers or
  how it is worded stay in the sync log only.
- **Nothing durable lives only in the plan.** The write phase copies each batch's Corrections rows and the batch's
  before and after sizes into the run's sync log section as it finishes the batch, because the plan is gitignored and
  a run can stop before review.
- **Existing active skills:** apply slight updates in place. A substantial change needs the user's approval in the
  plan first.
- **Re-sync:** when `.claude/skills` already holds consolidated skills, `skill-sync-plan` starts by diffing the
  standards and the reference roots since the last logged run, and the plan's "Standards delta" table drives which
  skills change. Nothing in a skill records the standards it was built against; the sync log's run date is that record.

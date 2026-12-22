# Developing Kwatz

This page explains two things that shape how work is done in this repository: how agent skills are brought in and
refined, and how the project's knowledge base is kept. `CLAUDE.md` holds the rules agents follow. This page is the
explanation for people. Work that is planned and not yet done is in [TODO.md](TODO.md).

## Claude Code setup

`.claude/settings.json` enables the Context7 plugin for this repository, so agents look up current library
documentation here whether or not the plugin is turned on in your own settings. Enabling does not install it. Run
this once in each clone:

```bash
claude plugin install context7@claude-plugins-official --scope project
```

Until then the plugin does not load, and `/plugin` lists it under Errors as not installed here.

If you already have Context7 from Anthropic's directory, the install is refused, because one plugin cannot come
from two sources. Add `--replace` to switch the source:

```bash
claude plugin install context7@claude-plugins-official --replace --scope project
```

With `--scope project` this removes your global copy, so Context7 then loads only in repositories that enable it.
Use `--scope user` to keep it everywhere.

## Agent skills

### Why skills are refined instead of installed

Skills published upstream are written for everyone. Installed as they come, an agent loads them as written: with
whatever versions, tools, and defaults their authors chose, overlapping each other, and at full size. This project
treats them as raw material and rewrites each one for itself. Four things drive that.

- **Less context.** Every skill's name and description is loaded in every session, its `SKILL.md` when it activates,
  and its reference files on demand. Upstream skills restate what a model already knows and repeat each other. A
  refined skill keeps what the model would get wrong or cannot know: our decisions, version differences, gotchas, and
  procedure.
- **Better security.** Upstream examples carry insecure defaults that an agent will copy. Every security-sensitive
  claim is checked against current documentation before it is written, and what cannot be confirmed is left out.
- **Staying current.** Upstream skills target whatever was current when they were written. Each run re-verifies the
  project's version targets first, then rewrites every skill to those targets.
- **One answer per question.** Two upstream skills often disagree, or both answer the same prompt. Conflicts are
  resolved once, in a plan, before anything is written.

### How it works

```text
scripts/sync-reference-skills.sh      upstream skills  ->  .reference/skills.sh/   (never loaded, never edited)
/skill-sync-plan                      references + knowledge base  ->  an approved plan
/skill-sync-write                     plan  ->  .claude/skills/   (what agents actually load)
/skill-sync-review                    final checks, measurements, proposed commits
```

- **`.reference/skills.sh/`** holds exactly what the script downloaded. Nothing edits it, and a hook blocks agents
  from writing there. To change it, change the script and run it again.
- **`.reference/local/`** is for preference skills the project writes itself. It is empty today.
- **`.claude/skills/`** holds the active skills. Each one names its source and that source's content hash in its
  frontmatter.
- **Every vendored skill becomes an active skill.** Skills are merged only where they are redundant or contradict
  each other. A skill that is not wanted is removed from the ingest script, not left behind.
- **The knowledge base wins.** Adopted decisions and version targets override whatever a reference recommends.
- **The Open Knowledge Format skills** are the exception. They are copied through with the source block added and
  adapted to local requirements by one recorded patch. Today it makes their validator accept the project's five
  decision statuses.

The rules are in `.claude/skill-sync/consolidation-rules.md`. Each run is logged in `.claude/skill-sync/sync-log.md`:
a summary of what was factored out, updated, refreshed, and filled in, then every decision, correction, and open item.

### Knowing when a skill is out of date

```bash
scripts/skill-drift.py
```

It compares the hash each active skill recorded with the vendored lock file, and fails when a reference changed
upstream after its skill was built, or when a reference has no active skill at all. The ingest script runs it at the
end and prints which references moved.

A skill can also go out of date from the other side: a decision or version target changes. The plan phase checks for
that by reading what moved in `knowledge/` since the last run.

### What the first run showed

The first run, on 2026-12-21 and 2026-12-22, turned 24 reference skills into 25 active ones. The details are in the
sync log. What stood out:

- **Size moved to where it is cheapest.** Reference files, loaded only on demand, went from about 634,000 characters
  to about 116,000. Descriptions, paid in every session, went from 10,682 to 10,033. `SKILL.md` bodies grew, from
  about 174,000 to about 190,000, because many skills folded short reference files into the body. 19 of the 23
  refined skills are over the 6,000-character target; none is over the 12,000 ceiling.
- **Upstream guidance was often stale.** The run recorded 87 corrections. Examples: a LangChain agent constructor and
  memory classes that no longer exist, an OpenTelemetry Collector processor and component names that are deprecated,
  a packaging metadata form that is deprecated, an unmaintained profiler, and Python floors from 3.7 to 3.12.
- **Insecure defaults were common.** Eighteen of the corrections were security fixes. Among them: API keys and
  passwords written into examples, a stored publishing token where trusted publishing is available, JWT decoding with
  no required claims or fixed algorithm list, a login that revealed which users exist through timing, receivers bound
  to every interface, `:latest` images, a privileged container where a read-only mount does the job, and validation
  errors that echo the input into logs.
- **The references disagreed on basics.** pip or uv, Black or Ruff, mypy or pyright, setuptools or Hatchling. None of
  it could be consolidated until the project had [version targets](knowledge/standards/version-targets.md).
- **Some contradictions were really project decisions.** Where two skills disagreed about how code should be written,
  the answer belonged in the knowledge base, not in a skill. Those became decision records.
- **Examples are worth running.** Where it was practical, examples were executed against the targeted versions
  instead of trusted. That is how a wrong claim about FastAPI sub-application lifespans was caught later.
- **Completeness has to be enforced.** The first attempt activated only the skills that looked relevant that day. The
  drift check now fails until every reference has an active skill.

Still open from that run: no security advisory source is checked. Context7 was not available during the first
run, so it verified against canonical documentation by URL; later runs use Context7 first when the session has it.
Decisions adopted after the skills were written left several skills behind them; the sync log lists each one under
"Standards delta for the next run", and a second run picks them up.

## Knowledge base

`knowledge/` is the project's durable memory. It is an
[Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle: Markdown files
with YAML frontmatter, tracked in Git, read and written directly with no server.

| Directory | Holds | Changes how |
| --------- | ----- | ----------- |
| `knowledge/decisions/` | Decision records. These are the project's ADRs | New dated records. Adopted ones stay as is |
| `knowledge/standards/` | Version targets for the runtime and tools | Edited in place when a target moves |
| `knowledge/architecture/` | arc42 chapters, one file per chapter. None is written yet | Edited in place |
| `knowledge/integrations/` | Integration control registrations (ICRs). None is registered yet | Edited in place |
| `knowledge/log.md` | What changed in the bundle, newest first | Appended |

### Decisions

- **Check before deciding.** Start at `knowledge/decisions/index.md`. Every line ends with the record's status.
- **A decision file is named by date and area of work,** such as `2026-12-22-python-testing.md`. The name does not
  state the answer, so it still fits when the answer grows.
- **A record is a draft until the project owner agrees to it.** A draft may be rewritten freely.
- **An adopted record is not edited again.** An adjustment is a new dated record that links back to the one it builds
  on and says what changed, so the trajectory can be followed. A replacement marks the old record deprecated and
  leaves its reasoning as written.
- **Nothing is invented.** If the reason for a decision was not given, the record says so.
- **Adopted records do not link to drafts,** and do not describe passing state. That belongs in the log.

### Integration control registrations

An ICR registers one interface that something outside its owner depends on: who owns it, who subscribes to it, how
open it is, and its status. The idea comes from the VA's VistA ICR process. Kwatz is the custodian of what it
publishes (an MCP tool, an HTTP route group, a command with stable output, a data format) and a subscriber to what it
consumes. Unlike a decision, a registration is kept current in place.

### Validating

```bash
uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict
uv run --no-project --with pyyaml .claude/skills/okf-consume/scripts/scan.py knowledge --grep <word>
```

The first checks the whole bundle. A hook runs it whenever an agent writes a file under `knowledge/`, and every error
and warning is fixed before the work is finished. The second searches the bundle and shows each record's type and
status.

Do not run mdformat on `knowledge/`. It breaks footnote citations.

### How the two fit together

The knowledge base is the input to skill refinement, not the other way round. A decision is adopted, and the next
sync run rewrites the skills that touch it. A skill never states a version or a convention that the knowledge base
does not hold. A draft decision changes no skill.

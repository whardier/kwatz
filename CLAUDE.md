# Kwatz

Local CLI and MCP for ingest, retrieval, and synthesis.

## Project knowledge (OKF)

`knowledge/` is the project's durable memory: an Open Knowledge Format (OKF) v0.3 bundle, tracked in Git. These rules
apply to every agent, including GSD agents and other subagents.

### Before deciding

Check for an existing decision before making or changing a significant one. Start at `knowledge/decisions/index.md`, or
search the bundle:

```bash
uv run --no-project --with pyyaml .claude/skills/okf-consume/scripts/scan.py knowledge --grep sqlite
```

Follow what is recorded. If you think a decision is wrong, say so instead of quietly working around it.

### Where context goes

Decision records are few. Most of what is learned or settled while working goes into context that is refined in place:

| What it is | Where it goes |
|---|---|
| A rule every agent follows in every session | `CLAUDE.md` |
| How to work on the code: tools, settings, commands, workflow, known limits | `DEVELOPMENT.md`, and a comment beside the setting |
| Planned work, an open question, a risk nobody has accepted yet | `TODO.md` |
| How to write code in an area that a skill covers | the skill, changed only through a skill sync |
| The working record of a phase | `.planning/` |
| An architectural decision of the project owner | `knowledge/decisions/` |

Refine these files instead of adding to them. Edit the section that already covers the subject, replace what is no
longer true, and remove a `TODO.md` item when it is done. Do not append dated notes. Change `CLAUDE.md` only when the
project owner asks; otherwise propose the change.

### When a decision record is warranted

Only for an architectural decision that the project owner made or confirmed:

- the structure of the system, and the boundaries between its packages
- a public interface, a storage or data format, or a protocol
- the scope of the project, including what it will not use, build, or do
- an accepted risk to security or data

These are not decision records:

- a tool setting, a lint or test rule, a hook, or how a check is built
- a workflow rule, such as how a commit or a merge is made
- a deviation from a plan, or a limit found while building
- anything a refined skill already teaches (see [Skills](#skills))

Do not write a decision record on your own initiative. When you think one is warranted, say so and ask. Write it when
the project owner agrees, or when they state the decision themselves. Before proposing a new record, check whether the
subject belongs in one of the files above instead.

Never invent rationale, alternatives, or approval. If the reason is unknown, write that it is unknown.

### How to record

The `okf-generate` skill has the full format rules. Load it for anything beyond a simple decision.

1. Create `knowledge/decisions/YYYY-MM-DD-short-slug.md`, one decision per file:

   ```markdown
   ---
   type: Decision
   title: Use SQLite for the local index
   description: One sentence that makes sense in a list.
   status: draft
   x-adr-status: draft
   tags: [storage]
   generated: { by: "claude-code/<model-id>", at: "2026-01-31T14:00:00Z" }
   ---

   # Use SQLite for the local index

   ## Context

   **Derivation.** Origin: <who or what the decision came from>. <How it was reached.> Sources: <where to check it>.

   ## Decision
   ## Alternatives considered
   ## Consequences
   ```

   Context opens with the Derivation paragraph. It says how the content was derived, so the owner can tell what they
   decided from what an agent filled in:

   - **Origin** is one of: the project owner's own statement; the project owner's answer to a question from the agent;
     an agent proposal that the project owner adopted; an agent proposal the project owner has not been asked about;
     research. Combine them when a record has several parts, and say which part is which.
   - For an answer to a question, say whether the owner took the option the agent recommended or chose otherwise.
   - **Sources** name what supports it: the session and its date, a `.planning/` file, a skill, outside
     documentation. Do not name a codebase the owner asked to keep out of the records.
   - Write only what the session, the files, or the owner shows. When the origin of a part is not known, say so.

   Every decision file states its ADR status in the frontmatter as `x-adr-status`. Never leave it out. It takes five
   values, after the usual ADR statuses:

   | `x-adr-status` | Meaning | OKF `status` |
   |---|---|---|
   | `draft` | Proposed, not yet agreed by the user | `draft` |
   | `provisional` | Agreed, but not yet validated in working code | left out |
   | `adopted` | Agreed and in force | left out |
   | `divesting` | Still in force, but the project intends to move away; build nothing new on it | left out |
   | `deprecated` | No longer in force | `deprecated` |

   `status` is OKF's own field and keeps OKF's values: `draft`, `stable`, and `deprecated`, where a missing line
   means `stable`. Set it from the ADR status as the last column shows, and never give it another value. Keep a decision
   at `draft` until the user has agreed to it. Only the user moves a decision to another ADR status; ask which one when
   it is not clear. Use the real UTC time. Add `verified` only when
   the user confirms the written record and tells you which `human:<id>` to use.
2. Add it to `knowledge/decisions/index.md`, and add an entry under today's date at the top of `knowledge/log.md`.
   End the index line with the ADR status in bold, such as `**ADR status: adopted.**`, the same word as the file's
   `x-adr-status`. Update it whenever that changes. `scripts/check-knowledge-attributes.py` checks that the ADR status,
   the `status`, and the index line agree.
3. Validate, and fix every error and warning:

   ```bash
   uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict
   ```

4. Commit the record with the change it explains.

In the body, link to other concepts with paths relative to the file. In frontmatter, start bundle paths with `/`.

Name the file for the area of work (`python-testing`, `timestamps`), not for the answer or its finality. The title can
state the answer. The exception is a decision not to use, build, or do something: name it `no-<thing>`, such as
`no-authentication` or `no-mcp-sdk`, so the file name says what is left out.

A draft may be rewritten. Once a decision leaves `draft`, its file is not edited again, apart from a change of ADR
status and the `status` line that follows from it. To adjust or extend it, write a new dated record that links to
the earlier one under a "Builds on" heading and says what changed, so the trajectory can be followed from record to
record. An adopted record does not link to a draft and does not describe passing state; that belongs in
`knowledge/log.md`.

To replace a decision outright, write a new one that links to the old one. Then set the old one to
`x-adr-status: deprecated` and `status: deprecated` with `superseded_by: /decisions/<new-file>.md`, and keep its
reasoning as written.

Do not run mdformat on `knowledge/`. It breaks footnote citations.

### Subagents

- A subagent does not create a decision record. It puts what it thinks is an architectural decision under a
  "Decisions to consider" heading in its final report, with who made it and where.
- It updates `DEVELOPMENT.md`, `TODO.md`, or a comment beside a setting when that is within what it may write.
  Otherwise it lists the change under "Context to update" in its final report.
- The orchestrator applies the reported context updates, and raises the decisions to consider with the project owner
  before the step ends.

### GSD

`.planning/` stays GSD's working record, in GSD's own formats. What outlives a phase goes to the place the table in
[Where context goes](#where-context-goes) names, which is rarely a decision record:

| Step | What outlives it | Where it goes |
|---|---|---|
| new project, new milestone | Key Decisions in `PROJECT.md` that the owner stated about architecture or scope | ask, then a decision record |
| discuss phase | the owner's answers in the phase `CONTEXT.md` | `DEVELOPMENT.md`; a decision record only for architecture, after asking |
| research, plan phase | tool choices, settings, and rejected options | `DEVELOPMENT.md` and comments beside the settings |
| execute phase | deviations from the plan, and how things were built | `DEVELOPMENT.md` |
| verify, complete milestone | open gaps and risks | `TODO.md` until the owner accepts or closes them |

A decision record that comes from GSD names the `.planning/` file it came from in its Derivation paragraph.

### ADRs and arc42

The `documentation-and-adrs` and `arc42-documentation` skills supply the method. This section overrides where they put
their output and how they number it.

- ADRs are the decision files above, not `docs/decisions/` or `docs/adr/`. Extra sections, such as a Pugh matrix, are
  welcome. Record the "Accepted (inferred)" status from the arc42 skill as `x-adr-status: draft`, and say it is
  inferred.
- arc42 chapters go in `knowledge/architecture/`, not `src/docs/`, one Markdown file per chapter such as
  `05-building-block-view.md`, with `type: Architecture Chapter`. Put PlantUML in fenced `plantuml` blocks.
- Chapter 9 links to the decision files instead of repeating them. Decisions refer to Chapter 11 risks by ID (`R-001`).
- The project's own frontmatter attributes are `x-adr-*` on decisions and `x-arc42-*` on architecture chapters.
  Use only those registered in `knowledge/standards/frontmatter-attributes.md`. To add one, follow the steps in
  that file; never change an OKF field's values or meaning instead.
- Chapter 3 (context and scope) lists the registrations in `knowledge/integrations/` as the external interfaces.

### Integration control registrations (ICRs)

`knowledge/integrations/` registers every interface that something outside its owner depends on, after the VA's VistA
ICR process. The rules are in `knowledge/decisions/2026-12-22-integration-control-registrations.md`.

Register an interface when Kwatz publishes it for others (an MCP tool, an HTTP route group, a command with stable
output, a file or data format) or depends on one owned elsewhere (a provider's API, a store's protocol). A port
inside the code is not a registration.

Create `knowledge/integrations/<interface-slug>.md`, with no date in the name:

```markdown
---
type: Integration Control Registration
title: Search tool for MCP clients
description: One sentence that makes sense in a list.
x-custodian: kwatz
x-subscribers:
  - { name: "MCP clients", details: "Call the tool and read its result.", since: "2026-01-31" }
x-usage: supported        # supported | controlled | private
x-interface: mcp-tool     # mcp-tool | http | cli | data-format | service | ...
x-registration: pending   # pending | active | retired | withdrawn
x-duration: until otherwise agreed
tags: [mcp]
generated: { by: "claude-code/<model-id>", at: "2026-01-31T14:00:00Z" }
---

# Search tool for MCP clients

## General description
## Components
## Related
```

Under Components, give each entry point its inputs, outputs, and errors. Under Related, link the decision that
explains the interface. Add the file to `knowledge/integrations/index.md`, ending the line with custodian, usage, and
registration, add a log entry, and validate.

Unlike a decision, a registration is edited in place when a subscriber is added or its registration status changes.
A breaking change is a new registration that links to the old one, which becomes `retired`.

## Line length

Break lines at 120 columns in every file you write or edit: code, comments, docstrings, configuration, and Markdown
prose. This applies to every agent, including GSD agents and other subagents.

- Ruff enforces it for Python through the commit hooks, comments and docstrings included. Fix a reported line by
  rewrapping it, not with `noqa`.
- Everywhere else it is best effort and nothing checks it. Do not report a long line outside Python as a verification
  gap or a review finding.
- In `knowledge/`, wrap index and log entries too, with the continuation lines indented under the entry, and write a
  long frontmatter value as a folded scalar (`description: >-`). Wrap by hand: mdformat breaks footnote citations there.
- Leave a line long when it cannot break: a table row, a URL or a link that is longer than the line, or a TOML inline
  table.
- Do not rewrap files the project does not own (`.reference/`, GSD's files under `.claude/` and `.planning/`,
  `uv.lock`).

## Library documentation (Context7)

`.claude/settings.json` enables the Context7 plugin for this repository. These rules apply to every agent, including
GSD agents and other subagents.

- Look a library, framework, SDK, API, CLI tool, or cloud service up in Context7 before writing code or
  configuration that uses it, and before stating a fact about it: its API, options, defaults, versions, or
  supported features. Do this even for a well-known library. Recall can be out of date.
- Resolve the library ID first, then query one concept per call. The tools are named
  `mcp__plugin_context7_context7__resolve-library-id` and `mcp__plugin_context7_context7__query-docs`. If they are
  listed as deferred, load them.
- Skip it for general programming concepts, for changes that use only the library APIs already in the code, and for
  documentation that is already in the conversation.
- **Warn when Context7 is not in use.** If its tools are not available, or a call fails, say so plainly at the top
  of your reply or final report: that Context7 was not used, why, and which claims were therefore not checked
  against current documentation. Do not go on silently from recall. When the plugin is not installed, give the
  fix: `claude plugin install context7@claude-plugins-official --scope project`.
- Without Context7, check the library's own documentation by URL where you can, and name the source.
- A subagent that could not reach Context7 says so in its final report, and the orchestrator passes the warning on
  to the user.

## Skills

Upstream skills are vendored under `.reference/` as raw material and are not loaded from there. They become active
skills in `.claude/skills/` only through `/skill-sync-plan`, `/skill-sync-write`, and `/skill-sync-review`.

- Do not edit `.reference/skills.sh/`. Rerun `scripts/sync-reference-skills.sh` to change it.
- Do not copy a reference skill into `.claude/skills/` by hand, and change a consolidated skill only through a sync
  run. The rules are in `.claude/skill-sync/consolidation-rules.md`; read them only when running a sync.
- A refined skill in `.claude/skills/` is the project's guidance for its area. Do not restate it in a decision record,
  in `DEVELOPMENT.md`, or here. Point to the skill instead.
- A decision record on a subject a skill covers is written only when the project owner asks for that rule to be fixed
  and enforced. The skill then follows the record at the next sync.
- `okf-generate` and `okf-consume` are copied through from the reference and match it today, with a `sources` block
  added to their frontmatter. A local requirement, if one arises, goes into a recorded patch under
  `.claude/skill-sync/patches/`. Do not edit them outside a sync run.

---
name: documentation-and-adrs
description: >
  Load when deciding whether a choice needs a decision record (ADR), writing a README, changelog, comments, or
  API docs, or checking whether a doc is stale against its code. Covers what to record, README and changelog shape,
  prose review, and the drift check. Not for the decision file format (okf-generate) or arc42 chapters
  (arc42-documentation).
sources:
  - path: .reference/skills.sh/.agents/skills/documentation-and-adrs
    date: 2026-12-22
    hash: 893023c3ae9f2092950fdf39344a43bfb245f86018af312c86b0db0d8878762d
  - path: .reference/skills.sh/.agents/skills/python-code-style
    date: 2026-12-22
    hash: ac7538b1ccb0e4b1cbcccfe883ff3d5e004e138af1b6830359a81a0400abc71c
  - path: .reference/skills.sh/.agents/skills/python-packaging
    date: 2026-12-22
    hash: 4e9803c12a046de6aebda1ce337779affb69fb9cc9233fee8c944c3659ae2b0a
---

# Documentation and decision records

Document the why: context, constraints, trade-offs, and rejected alternatives. Code already shows the what. Do not
document obvious code or throwaway prototypes.

## Decision records (ADRs)

In this project an ADR is a decision file under `knowledge/decisions/`. The "Project knowledge (OKF)" and "ADRs and
arc42" sections of `CLAUDE.md` set its location, name, status rules, and the steps to record it. The `okf-generate`
skill owns the file format. Do not create `docs/decisions/` or `docs/adr/`, and do not number files `ADR-001`.

Before deciding, check `knowledge/decisions/index.md` for an existing decision and follow it. If the repository
evidence conflicts (a stray ADR directory, a second naming scheme), report the conflict; do not add another scheme.

Write a record when the choice would be expensive to reverse or someone will later ask why:

- a framework, library, or major dependency; a build tool, hosting platform, or infrastructure
- a data model or schema, a storage or data format, a protocol
- an authentication strategy or an API style
- a public interface or a project-wide convention
- a rejected reasonable alternative, or an accepted risk or limitation

Content rules:

- State the requirements that drove the choice in Context. In Alternatives considered, give each option its
  advantages, its drawbacks, and the reason it was rejected.
- Consequences list what the decision costs as well as what it gains. Refer to architecture risks by ID (`R-001`).
- Never invent rationale, alternatives, or approval. Write "unknown" when the reason is unknown.
- Every record states `x-adr-status`: `draft` (ADR "Proposed"), `provisional` (agreed, not validated in code),
  `adopted`, `divesting` (in force, moving away), or `deprecated` ("Superseded", with `superseded_by`). The middle
  three are ADR "Accepted" and omit OKF `status`; the other two repeat it. Any other `x-adr-*` key must
  be in `knowledge/standards/frontmatter-attributes.md`.
- Only the user moves it. A record starts at `draft`; on agreement, ask: `provisional` or `adopted`?
- Before building on a decision: a `draft` is not authority, a `divesting` one takes nothing new, and a
  `deprecated` one leads to its replacement.
- A record is not edited once it leaves `draft`, apart from its ADR status. To adjust or extend it, write a new
  dated record with a "Builds on" link. To replace it, write a new one and set the old one to `deprecated`.
  See `CLAUDE.md`.
- Name the file for the area of work (`python-testing`), not for the answer.

An interface that something outside its owner depends on also needs an integration control registration in
`knowledge/integrations/`: one Kwatz publishes (an MCP tool, an HTTP route group, a command with stable output, a
file or data format) or one it consumes from elsewhere (a provider's API, a store's protocol). A port inside the code
does not. The decision says why the interface is as it is; the registration says who owns it, who depends on it, and
what they were promised. `CLAUDE.md` has the template and the rules.

## Comments

- Comment why, not what: non-obvious intent, a known gap, a constraint the code cannot show.
- Document a gotcha where it bites (call order, a required precondition), and link the decision record that explains
  the design.
- Do not restate self-explanatory code. Do not leave commented-out code; Git has the history. Do not leave a `TODO`
  for something you can do now.

```python
# Fixed window: it opens on the first request after the previous one expires, not on a clock schedule.
# Known gap: a client can spend the full limit just before a reset and again just after.
if now - window_start > WINDOW_SECONDS:
    count, window_start = 0, now
```

## API documentation

- Every public function, class, and module states its parameters, return value, the errors it raises, and one usage
  example where the call is not obvious. Docstring style belongs to `python-code-style`.
- Keep the documentation beside the types it describes, so the two change in one commit.
- For an HTTP API the contract is an OpenAPI document. Generate it from the code where the framework does so, and
  document every response status, including the error ones.

## README

Every project has a README that says what it is and how to run it. Commands use uv; never `pip` or `npm`.

````markdown
# Project name

One paragraph: what it does and who it is for.

## Installation

```bash
uv tool install project-name   # a command-line tool
uv add project-name            # a library, into the current project
```

## Quick start

The shortest working example: one command or a few lines of code, with its output.

## Configuration

Each environment variable and option: name, default, effect.

## Development

```bash
git clone <repository-url>
cd project-name
uv sync
uv run pytest
```

| Command | Purpose |
| --- | --- |
| `uv run pytest` | Run the tests |
| `uv run ruff check` | Lint |
| `uv run ruff format` | Format |
| `uv run ty check` | Type check |

## Architecture

A short overview that links to `knowledge/architecture/` and `knowledge/decisions/`.

## License
````

- Every command in a README must run as written. Run each one before you finish.
- Add badges (package index version, supported Python versions, CI status) only for services the project uses.
- List only commands the project has. Drop a table row whose tool is not configured.

## Changelog

`CHANGELOG.md` follows [Keep a Changelog 2.0.0](https://keepachangelog.com/en/2.0.0/). Write entries for users, not
as a commit list: a generated or drafted list is raw material that a person curates.

```markdown
# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **Breaking:** `search` returns a result object instead of raising.

## [1.2.0] - 2026-01-20

### Fixed

- Duplicate tasks on double submit.

[Unreleased]: https://github.com/your/project/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/your/project/compare/v1.1.0...v1.2.0
```

- Section names are `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, and `Security`, with ISO dates and the
  newest release first. New entries go under `Unreleased` and move to a version heading at release.
- `Fixed` is for behavior that was wrong; `Changed` is for intended behavior that now differs. A `Security` entry
  leads with its CVE identifier. Each version heading resolves to a comparison link at the bottom of the file.
- Mark a breaking change `**Breaking:**` inside its own type, and link to long upgrade steps. Mark a thing
  `Deprecated` in one release, naming the version that removes it, and `Removed` in a later one.
- The version heading matches the Git tag, because the package version comes from the tag.
- Append only. When you correct a document that keeps a change log, add a dated entry that says why. Never rewrite
  or collapse earlier entries: Git keeps the old text, but the log is the only record of the reasons.

## Documentation for agents

`CLAUDE.md` holds project conventions, `knowledge/` holds decisions and standards, and inline gotchas guard known
traps. Update them in the change that makes them untrue. A spec an agent builds from must be current first.

## Prose review

Review the prose after the technical content is right. Clearer wording must not change a decision or its limits.

1. Mark what must survive the edit: names, numbers and units, commands, paths, links, conditions, trade-offs, and
   stated uncertainty. Check each against the code and the decision context, and flag what you cannot substantiate.
2. Replace stock introductions, promotional adjectives, and repeated summaries with the information the reader needs.
   Never replace an unsupported claim with an invented example or a stronger guarantee. Keep the project's terms.
3. Compare the result with the original and its sources. Restore any lost qualifier, rerun the command and code
   examples, and state an unresolved factual question instead of polishing it away.

## Documentation drift

A document reads as authoritative after its code has moved on. Decide staleness from version control, not from how
confident the document sounds. Run this from the repository with the two paths set:

```bash
code_path=src/kwatz/index.py
doc_path=knowledge/architecture/05-building-block-view.md
code=$(git log -1 --format=%H -- "$code_path")
doc=$(git log -1 --format=%H -- "$doc_path")
shallow=$(git rev-parse --git-path shallow)
if [ -z "$code" ] || [ -z "$doc" ]; then echo "can't tell: no commit touches one of the paths"
elif [ -f "$shallow" ] && grep -qx -e "$code" -e "$doc" "$shallow"; then
  echo "can't tell: shallow boundary commit, older history was not fetched"
elif [ "$code" = "$doc" ]; then echo "current: changed together"
elif git merge-base --is-ancestor "$doc" "$code"; then echo "stale: code changed after the doc"
elif git merge-base --is-ancestor "$code" "$doc"; then echo "current: doc changed after the code"
else echo "can't tell"; fi
```

- "can't tell" is an answer. Report it as such, never as current. Divergent branches and rebased history give it.
- An empty result means a renamed path, a typo, or an untracked file. It is not evidence of a shared change.
- In a shallow clone, every path last changed at or below the boundary resolves to the boundary commit, so two
  unrelated paths would compare equal. The script reports that case as "can't tell". When both commits are newer
  than the boundary the normal answer stands, so do not refuse merely because the clone is shallow.
- CI checkouts are shallow by default. Run `git fetch --unshallow` first when the answer matters.
- "stale" means review the document against the code change; the commit order alone does not prove it is wrong.

## Before finishing

- Every significant decision in the change has a record, and no rationale was invented.
- Each README command was run. Public APIs document parameters, returns, and errors.
- No commented-out code or stale `TODO` remains, and `CLAUDE.md` and `knowledge/` still describe the code.
- Change logs were appended to, not rewritten. Prose edits kept every qualifier and added no guarantee.
- A document whose order against its code could not be determined is reported as "can't tell".

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `okf-generate` (`.claude/skills/okf-generate/`): load when writing or validating a decision file or any other
  file under `knowledge/`.
- `arc42-documentation` (`.claude/skills/arc42-documentation/`): load when writing or auditing architecture chapters.
- `git-commit` (`.claude/skills/git-commit/`): load when committing a record together with the change it explains.
- `python-code-style` (`.claude/skills/python-code-style/`): load when writing docstrings.
- `python-packaging` (`.claude/skills/python-packaging/`): load when the README is package metadata for a release.

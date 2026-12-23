---
type: Decision
title: Project scope. One project, a Mirror milestone and then an Access milestone
description: >-
  Kwatz is one project with ingest from GitHub, Jira Cloud, and Confluence Cloud built first as a Mirror milestone,
  followed by an Access milestone for reading. Analysis and Ummon are outside it.
status: draft
x-adr-status: draft
tags: [scope, planning]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Project scope. One project, a Mirror milestone and then an Access milestone

## Context

**Derivation.** Origin: the project owner's own statements and answers to questions from the agent. On 2026-12-22 they
described the project (20:00 UTC), put summarization and trajectory analysis outside the first milestone (20:14 UTC,
"Both out, no spike"), agreed to a split in two in answer to point 8 of the architectural review (20:35 UTC), and chose
"Write side, then read side", the option the agent recommended (20:37 UTC). Sources: the Claude Code session of
2026-12-22; `.planning/PROJECT.md`, Key Decisions.

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being
defined on 2026-12-22. The project owner asked whether the work should be several projects, and described ingest,
retrieval, and synthesis module families with Jira, Confluence, and GitHub as the first sources.

An architectural review on the same day found the first milestone too large. The project owner answered: "if you
can separate it to TWO while retaining concepts we are adopting as part of the project that will end up in next
milestones - then I'm fine breaking it up", and noted that making many considerations in the first milestone has
given a better success rate.

## Decision

1. Kwatz is one project. Ummon, a possible follow-up harness, is a separate project.
2. The first milestone, Mirror, is the write side, and ingests all three sources. The second, Access, is the read
   side. The split is written in `.planning/REQUIREMENTS.md` and `.planning/ROADMAP.md`.
3. Summarization windows, trajectory analysis, synthesis agents, and indexing are outside both milestones. Until
   an indexer exists, the mirrored content is searched on disk with ripgrep.
4. Jira and Confluence are supported on Atlassian Cloud. Data Center adapters are planned for the second milestone
   and will be untested, because the project owner has no Data Center to test against.
5. Work is committed straight to `main`, without pull requests, until a CI/CD process exists.

## Alternatives considered

- **One milestone with everything.** Offered and not chosen.
- **One source end to end first, then the others.** Offered and not chosen.
- **Several projects.** Not chosen; the stated reason in `.planning/PROJECT.md` is that the module families share
  one core and one change model.

## Consequences

- The first milestone ends with nothing to query except files on disk.
- The read side's needs (two times per record, a cursor, rebuildable records) are designed in the first milestone
  and are not exercised by a reader until the second.

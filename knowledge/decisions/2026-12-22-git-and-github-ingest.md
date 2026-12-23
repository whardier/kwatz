---
type: Decision
title: Git and GitHub ingest. Every branch checked out, REST only
description: >-
  Every branch of each repository is mirrored and kept as a working copy, commit records are written per branch with the
  code change, and GitHub is read through REST only with either a token or a GitHub App.
status: draft
x-adr-status: draft
tags: [git, github, ingest]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Git and GitHub ingest. Every branch checked out, REST only

## Context

**Derivation.** Origin: the project owner's answers to questions from the agent. While requirements were scoped
(2026-12-22, 20:58 and 21:01 UTC) they gave the answers quoted below, in their own words and not from the options
offered. Sources: the Claude Code session of 2026-12-22; `.planning/REQUIREMENTS.md` (`GIT-05`, `GIT-06`, `GH-05`,
`GH-06`).

`.planning/REQUIREMENTS.md` holds these as `GIT-05`, `GIT-06`, `GH-05`, and `GH-06`. The project owner chose them
on 2026-12-22 while requirements were being scoped.

Asked how repository content should be searchable on disk, they answered "check out and maintain a local copy of
all branches and keep them up to date.. commit records need broken out as well per branch so that they can be
grepped.. and need to contain the code change", and, offered a cheaper form, kept the choice: "every branch checked
out.. we want to ultimately look at trajectory of implementation and warn early before features complete." On the
API they said: "we can probably avoid graphql? stick to the rest apis if possible." On credentials they chose to
support both kinds.

## Decision

1. Every branch of every configured repository is checked out as a working copy and kept current.
2. Commit records are written per branch, as plain text, and include the code change.
3. GitHub is read through its REST API only.
4. Kwatz authenticates to GitHub with either a personal access token or a GitHub App.

## Alternatives considered

- **Each commit recorded once, a list of commits per branch, and one working copy of the default branch.**
  Recommended to the project owner for its lower disk use and not chosen.
- **GraphQL.** Not chosen. The research found the edit history of text and GitHub Discussions are available only
  through it, so both are deferred.

## Consequences

- Disk use grows with the number of branches, and a commit on many branches is written once per branch. The
  size has not been measured; the roadmap flags a test at the start of the Git phase.
- REST cannot read whether a review thread is resolved, by the roadmapper's reading of GitHub's API description.

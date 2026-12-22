---
type: Decision
title: Record durable knowledge in an OKF bundle
description: Decisions, ADRs, and arc42 documentation live in knowledge/ as Open Knowledge Format concepts.
tags: [documentation, process]
sources:
  - id: okf-spec
    resource: https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
    title: Open Knowledge Format v0.3 specification
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-21T22:55:38Z" }
---

# Record durable knowledge in an OKF bundle

## Context

Decisions get made in several places: GSD phases, ADRs, arc42 documents, and ordinary sessions. The project owner wants
all of them to feed one knowledge base that agents contribute to as they work, using the standard Open Knowledge Format
and nothing tied to openknowledge.com.

## Decision

Keep durable knowledge in `knowledge/`, an OKF v0.3 bundle tracked in Git. ADRs go in `knowledge/decisions/` and arc42
chapters in `knowledge/architecture/`. GSD keeps its working files in `.planning/`, and decisions that outlive a phase
are copied into the bundle.

Agents read and write the files directly, using the official `okf-consume` and `okf-generate` skills. The rules are in
`CLAUDE.md`.

How records are kept:

- A decision file is named by date and area of work, not by number and not by the answer.
- A record is `status: draft` until the project owner agrees to it. A draft may be rewritten.
- An adopted record is not edited again. An adjustment is a new dated record that links back to the one it builds
  on, so the trajectory can be followed.
- The decisions index shows each record's status at the end of its line.

## Alternatives considered

- **OpenKnowledge (Inkeep) MCP server and skill.** Rejected by the project owner, who does not want a dependency on
  openknowledge.com. Its v1 release had also removed its OKF checks.
- **A reference MCP server.** The OKF repository did not provide one when this was written. The specification allows a
  bundle to be a subdirectory of a larger repository, so plain file access is enough.[^okf-spec]

## Consequences

- Any agent that can read and write files can contribute, including GSD subagents, whose tool lists are fixed.
- The bundle works in every Git worktree, with no server or per-machine setup.
- Files are named by date and slug, not number, so agents working in parallel do not claim the same number.

[^okf-spec]: Open Knowledge Format v0.3 specification

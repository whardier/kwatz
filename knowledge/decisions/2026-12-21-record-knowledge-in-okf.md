---
type: Decision
title: Record durable knowledge in an OKF bundle
description: Decisions, ADRs, and arc42 documentation live in knowledge/ as Open Knowledge Format concepts.
x-adr-status: adopted
tags: [documentation, process]
sources:
  - id: okf-spec
    resource: https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
    title: Open Knowledge Format v0.3 specification
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-22T19:17:43Z" }
---

# Record durable knowledge in an OKF bundle

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-21 (22:48 and 22:53 UTC) they asked for
documentation, ADR, arc42, and GSD decisions to feed one OKF bundle, steered from `CLAUDE.md`, using "the standard OKF
from google". The rule on file names is theirs, from 2026-12-22 (01:11 UTC). The agent wrote the remaining rules from
the OKF specification. Sources: the Claude Code session of those dates; the OKF v0.3 specification.

Decisions get made in several places: GSD phases, ADRs, arc42 documents, and ordinary sessions. The project owner wants
all of them to feed one knowledge base that agents contribute to as they work, using the standard Open Knowledge Format
and nothing tied to openknowledge.com.

## Decision

Keep durable knowledge in `knowledge/`, an OKF v0.3 bundle tracked in Git. ADRs go in `knowledge/decisions/` and arc42
chapters in `knowledge/architecture/`. GSD keeps its working files in `.planning/`, and decisions that outlive a phase
are copied into the bundle.

Agents read and write the files directly, using the `okf-consume` and `okf-generate` skills. Those start from the
official skills in the OKF repository and are adapted to the project's local requirements: they are not kept
byte for byte. Where a local requirement and the official skill disagree, the project's copy changes, through the
skill sync process, and the difference from upstream is recorded so it can be reapplied. The rules are in
`CLAUDE.md`.

How records are kept:

- A decision file is named by date and area of work, not by number and not by the answer.
- A record is `status: draft` until the project owner agrees to it. A draft may be rewritten.
- A record that has left `draft` is not edited again, apart from its status. An adjustment is a new dated record that
  links back to the one it builds on, so the trajectory can be followed.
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

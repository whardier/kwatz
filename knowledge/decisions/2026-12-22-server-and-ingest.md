---
type: Decision
title: Server and ingest. An always-on server is the single writer
description: >-
  One server process runs at all times in Docker and is the only writer to the store. Ingest is coordinated in the core
  with one library per upstream, by scheduled polling, and the CLI works through the server.
status: draft
x-adr-status: draft
tags: [architecture, server, ingest]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Server and ingest. An always-on server is the single writer

## Context

**Derivation.** Origin: the project owner's own statements, with the polling rule from research. On 2026-12-22 they were
undecided at first (20:00 and 20:14 UTC), put ingest coordination in the core (20:19 UTC), and concluded that a server
has to run at all times in answer to point 3 of the architectural review, which raised two writers on flat files (20:35
UTC). The wording was tentative: "it's starting to feel like". Polling instead of webhooks comes from research. Sources:
the Claude Code session of 2026-12-22; `.planning/PROJECT.md`, Key Decisions; `.planning/research/`.

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being
defined on 2026-12-22. The project owner had not decided whether ingest should go through a running server or be
journaled elsewhere and picked up. They said: "ingest coordination needs to be in core somehow.. and ingest modules for
upstreams should be distinct libraries." When the review raised two writers on a flat-file store, they answered that
this "necessitates the server handling parts of the ingest process (and ultimately triggering indexing as needed).. it's
starting to feel like a server needs to be running at all times (and that's fairly supportable via docker.. and even the
CLI tools can be exposed via docker)".

## Decision

1. A server runs at all times and is the only writer to the store. It coordinates ingest and will later trigger
   indexing.
2. Ingest coordination lives in the core. Each upstream is a distinct library.
3. The CLI works through the server and does not write to the store. It can be run through Docker.
4. Sources are kept current by polling on a schedule, with a periodic comparison of inventories to find removals.
   Webhooks are not used.

## Alternatives considered

- **Ingest libraries writing directly to the store**, with a serverless CLI reading in-flight data. Considered by
  the project owner and set aside because of the two-writer problem.
- **Webhooks.** The research found they need a reachable URL, which a local service does not have, and still need
  polling behind them.

## Consequences

- Nothing is ingested unless the server is running.
- This extends the [project layout](2026-12-22-project-layout.md) draft, which names no server package and no
  storage packages, and the [service runtime](2026-12-22-python-service-runtime.md) record.
- How a second writer is prevented is a requirement (`SRV-01`) and is not designed yet.

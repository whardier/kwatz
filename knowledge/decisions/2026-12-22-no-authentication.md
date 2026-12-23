---
type: Decision
title: Security posture. No authentication, local use only
description: >-
  Kwatz has no authentication and is meant to run locally in Docker for specific individuals. This is an accepted risk.
x-adr-status: provisional
tags: [security, risk]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Security posture. No authentication, local use only

## Context

**Derivation.** Origin: the project owner's own statements. They said it in the project description (2026-12-22, 20:00
UTC) and again in answer to point 10 of the architectural review (20:35 UTC). They moved the record to provisional on
2026-12-23. Sources: the Claude Code session of 2026-12-22; `.planning/PROJECT.md`, Key Decisions.

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being
defined on 2026-12-22. The project owner said at the start: "It is meant to be run locally without any authentication
for now.. but may one day need to support general authentication." When the review raised an unauthenticated server
holding an organization's private content, they answered: "this is fine.. no auth and local only (in a docker container)
for specific individuals that care.. we will rework the entire project if we need to make this enterprise."

## Decision

1. Kwatz has no authentication and no authorization.
2. It is run locally, in a Docker container, by specific individuals.
3. If it has to serve an organization, the project is reworked.

## Alternatives considered

- **Authentication from the start.** Not chosen by the project owner.

## Consequences

- Anyone who can reach the server's port can read everything it mirrors, which includes private content from
  Jira, Confluence, and GitHub. The requirements ask the server to publish on the loopback interface only and to
  reject unexpected hosts and origins (`SRV-02`).
- Credentials for the upstream services are held by the server.

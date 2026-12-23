---
type: Decision
title: Container testing. arm64 is not tested in the first milestone
description: >-
  arm64 images are assumed to work and are not tested until CI/CD exists. This is an accepted gap against the container
  platforms record.
x-adr-status: adopted
tags: [docker, testing, risk]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Container testing. arm64 is not tested in the first milestone

## Builds on

This record is a temporary exception to [Container platforms](2026-12-21-container-platforms.md), which expects
tests to run on both architectures. That record is otherwise unchanged.

## Context

**Derivation.** Origin: the project owner's own statement. They said it on 2026-12-22 (20:35 UTC), unprompted, at the
end of their answer to the architectural review. They adopted the record on 2026-12-23. Sources: the Claude Code session
of 2026-12-22; `.planning/PROJECT.md`, Key Decisions.

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being
defined on 2026-12-22. The project owner said: "Do not test arm64 work as part of this initial milestone..it should be
implied it will 'just work' untilw e can set up ci/cd to do the testing."

## Decision

arm64 is not tested in the first milestone. It becomes tested when a CI/CD process exists.

## Alternatives considered

- **Testing on both architectures now**, as the container record asks. Set aside by the project owner for this
  milestone.

## Consequences

- An arm64 fault can go unnoticed until CI/CD exists.

---
type: Decision
title: Container platforms. Docker as the primary target, on amd64 and arm64, from the GitHub registry
description: >-
  Docker is the primary supported way to run and distribute Kwatz, images target amd64 and arm64, and they are published
  to the GitHub container registry.
x-adr-status: adopted
tags: [docker, platforms, testing, distribution]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:37:47Z" }
---

# Container platforms. Docker as the primary target, on amd64 and arm64, from the GitHub registry

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-21 (23:01 UTC) they asked for a record that
everything tests well in Docker on Intel and ARM. On 2026-12-22 (01:37 UTC) they narrowed it: Docker is the primary
target, on amd64 and arm64, from the GitHub registry, to ease early development and distribution. Sources: the Claude
Code session of those dates.

Kwatz is meant to run on multiple systems. The project owner set Docker as the primary target on 2026-12-21 and
clarified the decision and its reason on 2026-12-22: Docker eases early development and distribution, because an
image can be shipped without having to provide GitHub releases.

## Decision

- Docker is the primary supported way to run Kwatz.
- Images target Intel and ARM. This record reads that as the Docker platforms `linux/amd64` and `linux/arm64`.
- Images are published to the GitHub container registry.
- Everything built in this project must test well in Docker. A change that works only outside Docker is not finished.

## Alternatives considered

- **Native binaries published as GitHub releases.** Not the primary path. The project owner said on 2026-12-21 that
  binaries that work across multiple systems are wanted; they are not required now, and Docker is what removes the
  need for releases early on.
- **Another registry.** Not discussed.

## Consequences

- Dependencies need to work on both architectures. Check for `linux/arm64` support before adopting one.
- Tests need to run in a container on both architectures, not only on the developer's own machine.
- The Python base image must exist for both platforms at the targeted Python version.
- Choices that work only inside Docker should be avoided, because they would make later binaries harder.

## Open questions

- Which base image to use.
- The image name, its visibility, and how it is tagged.
- Whether tests run on native ARM hardware or under emulation.
- Which systems native binaries would target, and when.

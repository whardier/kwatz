---
type: Decision
title: Run and test in Docker first, on amd64 and arm64
description: Docker is the first supported way to run Kwatz, and everything must test well there on Intel and ARM; native binaries come later.
tags: [docker, platforms, testing, distribution]
generated: { by: "claude-code/claude-opus-5-6", at: "2026-12-21T23:01:19Z" }
---

# Run and test in Docker first, on amd64 and arm64

## Context

Kwatz is meant to ship as binaries that work across multiple systems. The project owner set running in Docker as the
initial requirement, with support for Intel and ARM on common platforms. The reason for putting Docker ahead of native
binaries was not stated.

## Decision

- Docker is the first supported way to run Kwatz.
- Everything built in this project must test well in Docker. A change that works only outside Docker is not finished.
- Images support Intel and ARM. This record reads that as the Docker platforms `linux/amd64` and `linux/arm64`, running
  on common Docker hosts.
- Native binaries for multiple systems remain a goal, but are not part of the initial requirement.

## Alternatives considered

- **Native binaries first.** Deferred, not rejected.

## Consequences

- Dependencies need to work on both architectures. Check for `linux/arm64` support before adopting one.
- Tests need to run in a container on both architectures, not only on the developer's own machine.
- Choices that work only inside Docker should be avoided, because they would make the later binaries harder.

## Open questions

- Which base image to use, and where images are published.
- Whether tests run on native ARM hardware or under emulation.
- Which systems the native binaries will target.

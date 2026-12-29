---
type: Decision
title: Python service runtime. Async first on FastAPI and Uvicorn
description: >-
  The project is written async first and runs as a long-running service on FastAPI and async I/O, served by Uvicorn, on
  a local machine.
x-adr-status: adopted
tags: [python, runtime, fastapi, async]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Python service runtime. Async first on FastAPI and Uvicorn

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-22 (00:57 UTC) they said the project "will not run
in AWS Lambda or use Power Tools, and will instead rely on things like FastAPI, async I/O", and asked for a record of
async-first development. The record was agreed when it was written. On 2026-12-23 they asked that it state what the
project adopts, and list function platforms among the alternatives that are out of scope, and it was rewritten in place.
The same day they added Uvicorn as the server to lean on. Sources: the Claude Code sessions of 2026-12-22 and
2026-12-23.

The [toolchain targets](2026-12-21-python-toolchain-targets.md) leave open what the code runs on and whether it is
synchronous or asynchronous. Both are hard to change later: sync or async shows in every signature between an entry
point and the I/O it reaches, and a long-running service is written differently from a handler that runs once per
event.

The reason for the direction was not stated.

## Decision

- Python development in this project is async first.
- The project runs as a long-running service, on FastAPI and async I/O.
- Uvicorn is the server that runs it.
- It runs on a local machine, [in Docker](2026-12-21-container-platforms.md).

## Alternatives considered

None were weighed in detail. These are out of scope:

- **Function-as-a-service platforms,** such as AWS Lambda, and the vendor toolkits written for them, such as Powertools
  for AWS Lambda.
- **Other managed platforms that do not run easily on a local machine.**
- **A synchronous code base** with async only at the web framework.

## Consequences

- Guidance that only makes sense on a function platform does not apply: a handler per event, warm-start caching, and a
  vendor resolver in place of a web framework.
- The choice of 2026-12-22 to leave Kubernetes, ECS, VM, and serverless material out of the skills until a spec or
  steering supports it stands. No deployment target is named beyond Docker.
- FastAPI and Uvicorn have no row in the [version targets](../standards/version-targets.md). No library has one yet.
- How Uvicorn is run is not decided here. Project research (`.planning/research/STACK.md`) proposes a single worker,
  because the [server and ingest](2026-12-22-server-and-ingest.md) draft makes the server the only writer.
- The libraries for logging, tracing, and request validation are not decided.
- Tests need an async test runner.
- A dependency without an async interface costs a wrapper and a thread. That is worth weighing when a library is
  chosen.
- Whether the code is written to asyncio directly or to AnyIO, which FastAPI builds on, is not decided.

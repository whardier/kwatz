---
type: Decision
title: Python service runtime. Async first on FastAPI, no AWS Lambda
description: >-
  The project is written async first, relies on FastAPI and async I/O, and does not run on AWS Lambda or use Powertools
  for AWS Lambda.
x-adr-status: adopted
tags: [python, runtime, fastapi, async]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Python service runtime. Async first on FastAPI, no AWS Lambda

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-22 (00:57 UTC) they said the project "will not run
in AWS Lambda or use Power Tools, and will instead rely on things like FastAPI, async I/O", and asked for a record of
async-first development. The record was agreed when it was written. Sources: the Claude Code session of 2026-12-22.

The [toolchain targets](2026-12-21-python-toolchain-targets.md) leave open what the code runs on and whether it is
synchronous or asynchronous. Both are hard to change later. Conventions for a function runtime (a handler per event,
a process frozen between invocations, a vendor toolkit for logging, tracing, and routing) differ from those for a
long-running service, and sync or async shows in every signature between an entry point and the I/O it reaches.

The user set this direction on 2026-12-22. The reason was not stated.

## Decision

Stated by the user:

- The project does not run on AWS Lambda and does not use Powertools for AWS Lambda.
- It relies on FastAPI and async I/O, "and things like that".
- Python development in this project is async first.

## Alternatives considered

None were discussed. AWS Lambda with Powertools, and a synchronous code base with async only at the web framework,
are the forms this rules out.

## Consequences

- Guidance that only makes sense on a function runtime does not apply: handler entry modules, warm-start caching,
  layers, and a vendor resolver in place of a web framework.
- The choice of 2026-12-22 to leave Kubernetes, ECS, VM, and serverless material out of the skills until a spec or
  steering supports it stands. No deployment target is named beyond [Docker](2026-12-21-container-platforms.md).
- FastAPI has no row in the [version targets](../standards/version-targets.md). No library has one yet.
- What replaces the logging, tracing, and request validation a vendor toolkit would have supplied is not decided.
- Tests need an async test runner.
- A dependency without an async interface costs a wrapper and a thread. That is worth weighing when a library is
  chosen.
- Whether the code is written to asyncio directly or to AnyIO, which FastAPI builds on, is not decided.

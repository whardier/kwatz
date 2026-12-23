---
type: Decision
title: Application lifecycle. Settings, connectors, scopes, and dependency injection
description: >-
  Settings load at startup, each entry point opens its connectors as async context managers on one exit stack, objects
  live for the process or one request, and controllers get them by injection.
x-adr-status: adopted
tags: [python, fastapi, architecture, async, configuration]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Application lifecycle. Settings, connectors, scopes, and dependency injection

## Context

**Derivation.** Origin: the project owner's request, filled in by an agent proposal. On 2026-12-22 (01:06 UTC) they
asked for dependency injection and connector teardown within DDD and hexagonal rules, and pointed to the lifespan
handling in another codebase of theirs, which is not named here. The agent wrote the rules from that code. The owner
adopted the record with six others in one message (01:56 UTC): "ok adopt all that seem good to adopt". Sources: the
Claude Code session of 2026-12-22; the reference code, which is not in this repository.

The project [follows hexagonal architecture](2026-12-22-hexagonal-architecture.md) and is
[async first on FastAPI](2026-12-22-python-service-runtime.md). The user asked on 2026-12-22 that it adhere to DDD and
hexagonal architecture while also enabling dependency injection, and that every connector brought forward in the
application lifespan is properly torn down.

The requirements above and the settings rule are the project owner's. The other rules were proposed by the assistant,
from lifespan handling the project owner pointed to as a reference. The project owner adopted this record on 2026-12-22.

## Decision

### Settings

Settings follow the `python-configuration` skill.

- Values are passed in as environment variables with the `KWATZ_` prefix.
- One pydantic-settings class parses and validates all of them at startup. No `os.getenv()` elsewhere.
- A missing or invalid value stops the process at startup with a message that names the setting.
- The class lives in `infrastructure/`. The domain and the use cases never read it; the wiring passes values in.

### Connectors

- **A connector is anything with a connection or a pool:** a database engine, an HTTP client, a model client, a queue.
- **Each connector has one factory in `infrastructure/`, written as an `@asynccontextmanager`.** It builds the
  connector from settings, yields it, and closes it in `finally`. A connector that needs no teardown still gets a
  factory of the same shape, so all of them compose the same way.
- **Timeouts and retries for a connector are set once, in its factory,** as named constants with the reasoning beside
  them. A call is retried at one layer only: retried by its client, its decorator, and its queue, it multiplies load
  on a failing dependency.
- **Nothing is opened at import time,** and no connector is a module-level global.

### The lifespan

- **The lifespan is the HTTP entry point's composition root.** It builds the settings, then enters every factory
  together, with one `async with (...)` or an `AsyncExitStack`. Teardown then runs in reverse order, and a startup
  that fails part-way closes what was already open.
- **A background task the lifespan starts is cancelled and awaited in its `finally`.**
- **The application is built by a `create_app()` factory.** Importing the module builds nothing.
- **The command line and the MCP server open connectors through the same factories,** on their own exit stack, for
  the length of one command or one server run. No entry point has its own way to build a connector.

### Two scopes

| Scope | What | Opened by |
| ----- | ---- | --------- |
| Process | Settings, connectors, session factories, stateless adapters, readiness flags | the lifespan, once |
| Request | A session, a unit of work, the use case built on them, working files | a provider, with `async with` |

- **Request state never lives in a process-scoped object.**
- **A use case is built per request,** on that request's unit of work and ports. Use cases are cheap to construct,
  and this keeps constructor injection intact.
- **Every adapter that holds a resource is an async context manager,** so either scope can close it.

### State

- **Process-scoped objects live on a typed state class:** a subclass of Starlette's `State` that declares every field.
  The lifespan assigns it once, after every connector is open.
- **Readiness is state.** A `ready` flag is set once startup completes and cleared on shutdown. A liveness endpoint
  always answers; a readiness endpoint reads the flags.

### Dependency injection

- **FastAPI's `Depends` is used only in the HTTP adapter.** The domain and the use cases take what they need through
  their constructors, as ports, and import nothing from FastAPI.
- **One provider function reads the typed state from the request,** and fails loudly if the state is not the expected
  type. Controllers never reach into `request.app.state` themselves.
- **Each dependency has an `Annotated` alias,** so a signature reads `state: ApiStateDependency`.
- **Request-scoped objects come from providers that `yield` inside `async with`.** FastAPI then closes them when the
  request ends, error or not.
- **Tests replace a provider with `app.dependency_overrides`,** or build the use case directly on in-memory adapters.

### Run identifiers

Each run has an identifier the caller generates (a UUID version 7, so identifiers sort by time) and passes into the use
case. It is on every log line of that run.

## Checked

Run on 2026-12-22 with FastAPI 0.168.4 on Python 3.14:

- A FastAPI application mounted inside another does **not** have its lifespan run when the outer one starts. An outer
  lifespan has to enter each mounted application's lifespan itself, on its exit stack.
- `httpx.ASGITransport` does not run lifespans. A test that needs state has to enter the lifespan explicitly around
  the client.

## Alternatives considered

- **A dependency injection container library.** Not weighed. The rules above need none.
- **`Depends(..., scope="lifespan")` in place of typed state.** The `python-fastapi` skill names it as an alternative
  for clients and pools. Not weighed with the user.
- **Building the object graph lazily on first use, with a `shutdown` function.** An earlier proposal. A
  lifespan makes startup and teardown explicit.
- **Process-scoped use cases** that are handed a unit-of-work factory, or that take the unit of work as an argument
  to `execute`. Either works. Per-request construction was adopted as the simplest.
- **A plain frozen dataclass with a `from_env` constructor for settings.** An earlier proposal. The project owner chose
  the skill's form.

## Consequences

- A missing setting stops startup instead of failing the first request. An unreachable service does too when a
  startup check is enabled.
- Whether the HTTP application is one application or several mounted ones is not decided.
- Logging is the standard-library `logging` module until a logging library is decided. That is a holding position.
- pydantic-settings has no row in the [version targets](../standards/version-targets.md).
- The `python-fastapi` skill says a mounted sub-application "runs its own lifespan, not the parent's". The check above
  shows it does not run at all unless entered.

## Related records

- [Testing](2026-12-22-python-testing.md)

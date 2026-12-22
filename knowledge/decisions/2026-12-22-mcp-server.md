---
type: Decision
title: MCP server. A thin internal implementation, without FastAPI-MCP or the MCP SDK
description: Kwatz writes its own thin MCP door with hand-written tools and does not use FastAPI-MCP or the official MCP Python SDK. Stated as a direction; the door is built in a later milestone and is not yet validated.
x-adr-status: provisional
tags: [mcp, architecture, dependencies]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:03:44Z" }
---

# MCP server. A thin internal implementation, without FastAPI-MCP or the MCP SDK

## Context

Kwatz is reached through an HTTP API, an MCP server, and a CLI. The MCP door is planned for the second milestone
(Access); `.planning/PROJECT.md` lists it under Key Decisions and `.planning/REQUIREMENTS.md` as `MCP-01`.

The project owner first expected to use FastAPI and "potentially FastAPI-MCP". Two things changed that:

- The project owner wants the MCP door to have its own narrower tools, with their own limits and descriptions, so an
  agent is not overwhelmed. It shares concepts with the HTTP API and deliberately does not share controllers.
- The project owner wants aiohttp as the HTTP client and httpx out of consideration. Project research on 2026-12-22
  (`.planning/research/STACK.md`) reported that FastAPI-MCP depends on httpx, and that version 2 of the official MCP
  Python SDK depends on `httpx2`, Pydantic's fork of httpx.

Asked what the official SDK would offer and whether it was needed, the project owner then gave the direction
recorded here: these libraries bring in too much for something that needs to be fairly thin and does not need as
much nicety.

## Decision

1. **No FastAPI-MCP.** Tools are not derived from HTTP routes.
2. **No official MCP Python SDK**, and no other MCP framework.
3. **The MCP door is written in the project and kept thin.** It is a driving adapter in its own package, mounted in
   the server, with hand-written tools over the same use cases the HTTP API calls. It implements only what Kwatz's
   tools need of the protocol.

This is a direction. It is settled in detail when the second milestone is planned.

## Alternatives considered

- **FastAPI-MCP.** Its purpose is to expose FastAPI endpoints as MCP tools. With hand-written tools it has nothing
  to do, and it depends on httpx.
- **The official MCP Python SDK with hand-written tools.** It supplies sessions, the HTTP transport, compatibility
  with older clients, schemas generated from function signatures, and features such as prompts, resources, and
  elicitation (read from its documentation on 2026-12-22). Rejected as bringing in too much, including `httpx2` as
  a dependency of a dependency.

## Consequences

- The project owns its protocol handling: following revisions of the MCP specification and the behavior of the
  clients that connect. How much work that is has not been measured.
- Nothing has been built or tested against a client. Which protocol messages a tools-only server must answer was
  not checked against the specification when this was written.
- Use cases must not assume HTTP, so that this door can be added without reshaping them. The
  [hexagonal architecture](2026-12-22-hexagonal-architecture.md) record already requires that.
- No MCP library enters the lockfile for this door.

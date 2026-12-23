---
type: Decision
title: HTTP client. aiohttp is preferred for Kwatz's own code
description: >-
  Kwatz's own outbound HTTP uses aiohttp. A direct dependency that needs httpx or httpx2 is weighed before it is taken,
  and no tool enforces any of this.
x-adr-status: adopted
tags: [dependencies, http]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-23T17:05:00Z" }
---

# HTTP client. aiohttp is preferred for Kwatz's own code

## Context

**Derivation.** Origin: the project owner's own statements. On 2026-12-22 they stated the preference for aiohttp (20:19
UTC) and asked for httpx to be taken out of consideration (20:35 UTC). In the Phase 1 discussion (23:28 UTC) they chose
"No imports", the option the agent recommended, which became a ban enforced by tools. On 2026-12-23 they said that went
too far, and the record was rewritten. Sources: the Claude Code session of 2026-12-22 and 2026-12-23;
`.planning/PROJECT.md`, Key Decisions; `.planning/research/STACK.md`; aiohttp's documentation.

`.planning/PROJECT.md` lists the choice of aiohttp under Key Decisions. The project owner made it while the project was
defined on 2026-12-22, asking for well supported async libraries and for a standard interface through aiohttp, as long
as it supports proxies where needed.

aiohttp's documentation, read on 2026-12-22, shows a proxy set per request, proxy credentials, and proxy settings read
from the environment with `trust_env=True`. The research reports it supports plain HTTP proxies and CONNECT tunnels
only; whether a SOCKS proxy is needed is not known.

The first version of this record was a ban on importing httpx, and Phase 1 enforced it with a Ruff rule, an import
contract, and tests. On 2026-12-23 the project owner said that this went too far: the aim is a preference and guidance
for choosing packages, not enforcement by tools. The enforcement was removed, and this record was rewritten in place at
their direction.

## Decision

1. Kwatz's own code uses aiohttp for outbound HTTP, and does not use httpx or httpx2 for it.
2. Upstream APIs are called through thin clients written in the project.
3. When a direct dependency would bring in httpx or httpx2, that is weighed before the dependency is taken: whether it
   is the right path, or whether the project should write that part itself.
4. A dependency of a dependency, or of a test or development tool, that uses either one is not a concern.
5. No tool enforces this. It is context for people and agents who write code or choose packages.

## Alternatives considered

- **httpx or httpx2 as the client.** Not chosen: the project owner prefers aiohttp.
- **Upstream SDKs.** The research found the candidates either depend on httpx or are synchronous.
- **Enforcing the preference** with a Ruff rule and an import contract. Built in Phase 1 and then removed, as above.

## Consequences

- Nothing stops an import of httpx. Review, and this record, are what keep the preference.
- Skills that teach httpx do not apply here as written.

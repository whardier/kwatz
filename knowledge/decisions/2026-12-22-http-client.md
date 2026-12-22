---
type: Decision
title: HTTP client. aiohttp, not httpx
description: Outbound HTTP uses aiohttp, and no project code imports httpx or a fork of it.
x-adr-status: adopted
tags: [dependencies, http]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# HTTP client. aiohttp, not httpx

## Context

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being defined on 2026-12-22. The project owner asked for "well supported - less dramatic async libraries supporting file and http
operations (aiohttp is fiiiine.. httpx is to dramatic but may be a requirement (via httpx2) if justified)", and
later said to "remove httpx from consideration due to the politics around that .. and use a more standardized
interface via aiohttp as long as it supports proxies if needed".

aiohttp's documentation, read on 2026-12-22, shows a proxy set per request, proxy credentials, and proxy settings
read from the environment with `trust_env=True`. The research reports it supports plain HTTP proxies and CONNECT
tunnels only; whether a SOCKS proxy is needed is not known.

The project owner settled how far the ban reaches and adopted this record on 2026-12-22.

## Decision

1. aiohttp is the HTTP client.
2. No project code imports `httpx` or `httpx2`, test code included. Either may be present in the lockfile as a
   dependency of a dependency or of a development tool.
3. Upstream APIs are called through thin clients written in the project.

## Alternatives considered

- **httpx.** Ruled out by the project owner for the reasons quoted above.
- **Upstream SDKs.** The research found the candidates either depend on httpx or are synchronous.

## Consequences

- An import contract has to reject `httpx` and its forks in every package and its tests.
- Skills that teach httpx do not apply here as written.
- A lockfile check is not a test of this rule.

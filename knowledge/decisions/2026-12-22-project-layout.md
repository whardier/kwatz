---
type: Decision
title: Project layout. kwatz-core and one package per capability
description: >-
  Kwatz is kwatz-core, capability packages named by area and implementation, and server and CLI packages, in one
  repository. The schema is not yet validated.
x-adr-status: adopted
tags: [architecture, layout, packaging, naming]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# Project layout. kwatz-core and one package per capability

## Builds on

- [One uv workspace](2026-12-22-uv-workspace.md) says the packages live in one repository and share a lockfile.
  This record says what the packages are and how they are named.
- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) sets the layers and the import rules for "one
  import package under `src/`". The rules stand. What changes is that adapters move out into their own packages,
  while the domain, the ports, and the use cases stay together in `kwatz-core`.

## Context

**Derivation.** Origin: the project owner's own statements, agent research, and answers to questions from the agent. On
2026-12-22 they described the multi-package setup (18:28 UTC) and chose one core package with no API and SDK split
(18:39 to 18:41 UTC), after the agent's survey of twenty repositories. In the Phase 1 discussion (23:23 to 23:25 UTC)
they took the recommended option each time: area and implementation names, `-cloud` for Atlassian, flat imports, and
wiring in `kwatz-server`. They adopted the record on 2026-12-23. Sources: the Claude Code session of 2026-12-22; the
repositories named below; `.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

Kwatz is described as a "Local CLI and MCP for ingest, retrieval, and synthesis".

On 2026-12-22 the project owner said the project will be "a multi-package setup where we will have kwatz-core" and
"a modular system" for its capabilities. On the model to follow: "I've always been a fan of how opentelemetry
separates the api, sdk, tracer and logging modules, community modules, etc.. and langgraph/langchain are doing
things similarly but finding pitfalls there." On scope: "I plan on just using a single repository for now and not
worry about community projects at this point."

The agent then read the project files of twenty multi-package Python repositories on GitHub the same day and
proposed three naming schemas. What it found:

- **Core plus area packages:** LangGraph (`langgraph`, `langgraph-checkpoint`, `langgraph-checkpoint-sqlite`,
  `langgraph-cli`), LlamaIndex (`llama-index-core`, `llama-index-vector-stores-qdrant`), and Airflow
  (`apache-airflow-core`, `apache-airflow-providers-sqlite`).
- **An API and SDK split:** OpenTelemetry. Its API package depends only on `typing-extensions`, and
  implementations register through entry points. Code that calls telemetry depends on the API, and exporters
  depend on the SDK, which does not line up with hexagonal ports and use cases.
- **A slim package with extras:** Pydantic AI, Docling, and AutoGen's `autogen-ext`.
- **Import names:** LangChain, AutoGen, CrewAI, and Dagster give each package its own top-level name
  (`langchain_core`). OpenTelemetry, LlamaIndex, and Airflow share one namespace across packages.
- **Two things to avoid, seen in those files:** LangChain's folder names no longer match its package names
  (`libs/langchain` publishes `langchain-classic`), and LlamaIndex's top-level package installs the OpenAI
  integrations by default. Whether these are the pitfalls the project owner meant was not confirmed.

The project owner chose the core-plus-area schema, chose the area names from the project description, and decided
against an API and SDK split: "kwatz-core seems easiest for now with no api/sdk separation.. that will have to be
maintained within the core project." They also said: "it should be noted that the finalized package schema is not
validated.. even if we approve the decision.. and that it may end up being broken down further into ddd specific
roles."

The project owner settled the names, the imports, and the wiring on 2026-12-22 while discussing roadmap Phase 1
(`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`) and moved this record to provisional. Reasons for
those choices were not stated.

## Decision

- **The schema is a starting point.** It has not been validated against working code. It may be broken down further
  into packages for DDD-specific roles.
- **`kwatz-core` is one package.** It holds the domain, the ports, and the use cases. There is no API and SDK split.
  The separation between those layers is kept inside the package, by the layer rules and import contracts of the
  hexagonal record.
- **Capabilities are separate packages,** named `kwatz-<area>-<implementation>`. The areas are `ingest`,
  `retrieval`, `synthesis`, and `storage`.
- **Entry points are their own packages:** `kwatz-server` and `kwatz-cli`.
- **The first packages** are `kwatz-core`, `kwatz-ingest-github`, `kwatz-ingest-jira-cloud`,
  `kwatz-ingest-confluence-cloud`, `kwatz-storage-filesystem`, `kwatz-server`, and `kwatz-cli`.
- **Atlassian source packages end in `-cloud`,** so that Data Center adapters need no rename.
- **Import names are flat,** one top-level name per package: `kwatz_core`, `kwatz_ingest_github`.
- **`kwatz-server` holds the composition root,** settings, and connector factories. It is the package that depends
  on the source and storage packages. `kwatz-cli` is a client of the server.
- **A capability package is a driven adapter:** it implements ports from `kwatz-core`. It imports `kwatz-core`,
  never the reverse, and capability packages do not import each other.
- **A folder is named for the package it publishes.**
- **One repository.** Packages maintained by a community are out of scope for now.
- The project owner checked that no package on PyPI matches `kwatz`.

## Alternatives considered

- **`kwatz-api` and `kwatz-sdk`,** or a contract package and a use-case package under other names. Discussed.
  The agent advised the split, to make a contract change visible and to keep a capability package from importing a
  use case. The project owner chose one package as "easiest for now". The split stays possible later; with flat
  import names it would mean rewriting imports in the capability packages.
- **Storage inside `kwatz-core`.** Not chosen: the core would then do file I/O.
- **A shared `kwatz.` namespace** for import names. Not chosen; flat names are what `uv init --package` creates.
- **A separate thin `kwatz` package for wiring,** or each entry point wiring its own. Not chosen.
- **A slim package with optional extras.** Not chosen: capabilities would live in one package behind optional
  dependencies, which is less modular than the project owner described.
- **One package with subpackages per capability.** What the hexagonal record described. Not chosen: the project
  owner wants capabilities to be separate packages.
- **A repository per package, or a separate community repository,** as OpenTelemetry has. Not chosen for now.

## Consequences

- A capability's outside dependency is installed only with that capability's package.
- Nothing but the import contracts stops a use case in `kwatz-core` from being imported where it should not be,
  or the ports from changing unnoticed. In a uv workspace every member is installed into one environment, so a
  package can also import a member it does not declare. A check for that is still to be chosen.
- The boundary between `kwatz-core` and the capability packages is an interface. When a capability package is
  published for use outside this repository, it needs an
  [integration control registration](2026-12-22-integration-control-registrations.md).
- Not decided:
  - how a capability is discovered and loaded: entry points, explicit wiring in the composition root, or both;
  - where code shared by the two Atlassian sources lives;
  - which package the MCP door goes in;
  - what "DDD-specific roles" would mean as packages, if the schema is broken down further.
- The skills that describe one package (`python-architecture-patterns`, `python-project-structure`) and the import
  contracts need a pass.

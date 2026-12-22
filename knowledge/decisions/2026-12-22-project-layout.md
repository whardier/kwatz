---
type: Decision
title: Project layout. kwatz-core and one package per capability
description: Kwatz is kwatz-core plus separate packages named kwatz-ingest, kwatz-retrieval, and kwatz-synthesis followed by the implementation, in one repository. The schema is a starting point and is not yet validated.
status: draft
x-adr-status: draft
tags: [architecture, layout, packaging, naming]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T18:41:42Z" }
---

# Project layout. kwatz-core and one package per capability

## Builds on

- [One uv workspace](2026-12-22-uv-workspace.md) says the packages live in one repository and share a lockfile.
  This record says what the packages are and how they are named.
- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) sets the layers and the import rules for "one
  import package under `src/`". The rules stand. What changes is that adapters move out into their own packages,
  while the domain, the ports, and the use cases stay together in `kwatz-core`.

## Context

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

## Decision

- **The schema is a starting point.** It has not been validated against working code, and adopting this record
  does not validate it. It may be broken down further into packages for DDD-specific roles.
- **`kwatz-core` is one package.** It holds the domain, the ports, and the use cases. There is no API and SDK
  split. The separation between those layers is kept inside the package, by the layer rules and import contracts
  of the hexagonal record.
- **Capabilities are separate packages,** named `kwatz-<area>-<implementation>`. The areas are the three in the
  project description:
  - `kwatz-ingest-*`
  - `kwatz-retrieval-*`
  - `kwatz-synthesis-*`
- **One repository.** Packages maintained by a community are out of scope for now.
- The project owner checked that no package on PyPI matches `kwatz`.

### Proposed, not confirmed

- **Flat import names,** one top-level name per package: `kwatz_core`, `kwatz_ingest_<implementation>`. This is
  what `uv init --package` creates. A shared `kwatz.` namespace was the other option.
- **A capability package is a driven adapter:** it implements one port from `kwatz-core` against one outside
  dependency. It imports `kwatz-core`, never the reverse, and capability packages do not import each other.
- **The entry points are their own packages:** `kwatz-cli` and `kwatz-mcp` hold the driving adapters, and a thin
  `kwatz` package installs the usual set without pulling in any provider by default.
- **A folder is named for the package it publishes.**

## Alternatives considered

- **`kwatz-api` and `kwatz-sdk`,** or a contract package and a use-case package under other names. Discussed.
  The agent advised the split, to make a contract change visible and to keep a capability package from importing a
  use case. The project owner chose one package as "easiest for now". The split stays possible later; with flat
  import names it would mean rewriting imports in the capability packages.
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
  - the implementation names, and so the first real package names;
  - how a capability is discovered and loaded: entry points, explicit wiring in the composition root, or both;
  - where settings, connector factories, and the composition root live once there are several packages;
  - what "DDD-specific roles" would mean as packages, if the schema is broken down further.
- The skills and the records that describe one package (`python-architecture-patterns`,
  `python-project-structure`, the testing layout, the import contracts) need a pass once this is adopted.

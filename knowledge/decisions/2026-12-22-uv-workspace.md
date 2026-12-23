---
type: Decision
title: Workspace. One uv workspace holding several packages
description: >-
  Kwatz is developed as several Python packages in one repository, managed as a single uv workspace with one lockfile.
x-adr-status: adopted
tags: [python, uv, packaging, layout]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# Workspace. One uv workspace holding several packages

## Builds on

- [Toolchain targets](2026-12-21-python-toolchain-targets.md) names uv as the tool for environments, dependencies,
  and locking. This record says how uv is used: as a workspace.
- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) describes "one import package under `src/`".
  That no longer describes the whole project. The [project layout](2026-12-22-project-layout.md) record says how
  the layers apply across packages.

## Context

**Derivation.** Origin: the project owner's request and answers to questions from the agent. On 2026-12-22 (18:28 UTC)
they asked for a record on uv workspaces. In the Phase 1 discussion (23:25 to 23:26 UTC) they chose a version per
package over the single version the agent recommended, chose the tag form, and took the recommended options for a
virtual root and tests in each package. They adopted the record on 2026-12-23. Sources: the Claude Code session of
2026-12-22; `.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`; uv's documentation.

On 2026-12-22 the project owner asked to "record a decision to use uv workspaces specifically", because "this will
be a multi-package setup where we will have kwatz-core" and, in time, "a modular system for ingest capabilities and
indexing solutions, and the reasoning systems able to help with synthesis." They also said: "I plan on just using a
single repository for now and not worry about community projects at this point."

The project owner settled the details on 2026-12-22 while discussing roadmap Phase 1
(`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`) and moved this record to provisional. The reason for
a version per package was not stated.

## Decision

- Kwatz is several Python packages in one repository.
- The repository is one uv workspace: a root `pyproject.toml` with `[tool.uv.workspace]`, and one `uv.lock`
  for every package.
- A package depends on another workspace package by name, with `{ workspace = true }` in `[tool.uv.sources]`.

- The workspace root is virtual: it is not a package. It holds the workspace table and the settings that apply to
  every package: the uv version, the release cooldown from the
  [dependencies record](2026-12-22-dependencies-and-pinning.md), Ruff, ty, pytest, the import contracts, and the
  development tools.
- Members live under `packages/`, one directory per package, matched by `members = ["packages/*"]`. A directory is
  named for the package it publishes.
- Each member keeps the `src/` layout and its own `tests/`, laid out as the
  [testing record](2026-12-22-python-testing.md) describes. Functional tests that cross packages live in a root
  `tests/`.
- Each package has its own version, taken by hatch-vcs from its own Git tags of the form `<package>/v<version>`,
  such as `kwatz-core/v0.1.0`.

## Alternatives considered

- **Independent projects joined by path dependencies.** uv's documentation recommends this when members have
  conflicting requirements or each needs its own virtual environment. Not chosen: the project owner asked for a
  workspace, and neither condition holds today.
- **A root `kwatz` package** depending on every member. Not chosen: it adds a package and a version.
- **One version shared by all packages,** from one tag. Recommended by the agent; the project owner chose a version
  per package.
- **One `tests/` tree at the root.** Not chosen: packages would be less self-contained.
- **A repository per package.** Not chosen: the project owner wants a single repository for now.
- **One package.** What the earlier records assumed. Not chosen: the project owner expects separate packages for
  the core and for each capability.

## Consequences

- One lockfile means every package resolves to the same version of each dependency. Per uv's documentation, a
  workspace does not suit members with conflicting requirements; if two packages ever need incompatible versions,
  this decision has to be revisited.
- Commands name the package they act on, for example `uv run --package <name>`.
- Every package needs its own hatch-vcs configuration that reaches the repository root and matches only its own
  tags.
- Not decided:
  - whether a plain `uv sync` reaches every member of a virtual root, or the documented command needs
    `--all-packages`;
  - which version a container image carries;
  - how the container image is built from a workspace.
- The `python-uv`, `python-project-structure`, and `python-packaging` skills describe a single package.

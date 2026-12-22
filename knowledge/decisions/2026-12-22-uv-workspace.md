---
type: Decision
title: Workspace. One uv workspace holding several packages
description: Kwatz is developed as several Python packages in one repository, managed as a single uv workspace with one lockfile.
status: draft
x-adr-status: draft
tags: [python, uv, packaging, layout]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T18:29:30Z" }
---

# Workspace. One uv workspace holding several packages

## Builds on

- [Toolchain targets](2026-12-21-python-toolchain-targets.md) names uv as the tool for environments, dependencies,
  and locking. This record says how uv is used: as a workspace.
- [Hexagonal architecture](2026-12-22-hexagonal-architecture.md) describes "one import package under `src/`".
  That no longer describes the whole project. The [project layout](2026-12-22-project-layout.md) record says how
  the layers apply across packages.

## Context

On 2026-12-22 the project owner asked to "record a decision to use uv workspaces specifically", because "this will
be a multi-package setup where we will have kwatz-core" and, in time, "a modular system for ingest capabilities and
indexing solutions, and the reasoning systems able to help with synthesis." They also said: "I plan on just using a
single repository for now and not worry about community projects at this point."

The decision to use a uv workspace in a single repository is the project owner's. The details under "Proposed" were
written by the agent and are not confirmed, which is why this record is a draft. No `pyproject.toml` exists yet.

## Decision

- Kwatz is several Python packages in one repository.
- The repository is one uv workspace: a root `pyproject.toml` with `[tool.uv.workspace]`, and one `uv.lock`
  for every package.
- A package depends on another workspace package by name, with `{ workspace = true }` in `[tool.uv.sources]`.

### Proposed, not confirmed

- Members live under `packages/`, one directory per package, matched by `members = ["packages/*"]`. A directory is named
  for the package it publishes.
- Each member keeps the `src/` layout and its own `tests/`.
- Settings that apply to every package sit in the root `pyproject.toml`: the uv version, the release cooldown from
  the [dependencies record](2026-12-22-dependencies-and-pinning.md), Ruff, ty, and pytest.

## Alternatives considered

- **Independent projects joined by path dependencies.** uv's documentation recommends this when members have
  conflicting requirements or each needs its own virtual environment. Not chosen: the project owner asked for a
  workspace, and neither condition holds today.
- **A repository per package.** Not chosen: the project owner wants a single repository for now.
- **One package.** What the earlier records assumed. Not chosen: the project owner expects separate packages for
  the core and for each capability.

## Consequences

- One lockfile means every package resolves to the same version of each dependency. Per uv's documentation, a
  workspace does not suit members with conflicting requirements; if two packages ever need incompatible versions,
  this decision has to be revisited.
- Commands name the package they act on, for example `uv run --package <name>`.
- Not decided, and to be settled when the first `pyproject.toml` is written:
  - whether the workspace root is itself a package or only holds the workspace;
  - how versions work across packages, since hatch-vcs takes one version from the Git tag;
  - whether the import contracts are written per package or once for the workspace;
  - how the container image is built from a workspace.
- The `python-uv`, `python-project-structure`, and `python-packaging` skills describe a single package. They
  change at a skill sync after this record is adopted.

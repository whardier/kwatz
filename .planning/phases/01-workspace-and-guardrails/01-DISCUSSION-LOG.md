# Phase 1: Workspace and Guardrails - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md.

**Date:** 2026-12-22
**Areas discussed:** Packages and names, Root and versions, The check command, Rules and records

## Packages and names

| Question | Options (✓ chosen) |
|---|---|
| Naming of storage, server, CLI | Area-implementation ✓; Storage inside core; You decide |
| Ingest source names | -cloud for Atlassian ✓; Product names only; -cloud on all three |
| Import names | Flat names ✓; Shared namespace |
| Composition root | kwatz-server ✓; A separate kwatz package; Each entry point |

## Root and versions

| Question | Options (✓ chosen) |
|---|---|
| Versions | One shared version (recommended); Version per package ✓; Static until release |
| Tag form | <package>-v<version> (recommended); <package>/v<version> ✓; Short names |
| Workspace root | Virtual root ✓; Root is a package |
| Tests | Per package ✓; One root tests/ |

## The check command

| Question | Options (✓ chosen) |
|---|---|
| Form of the command | scripts/ script (recommended); prek alone; A task runner ✓ |
| Runner | poethepoet ✓; just; make |
| Types and tests on commit | All of them ✓; Types yes, tests on push; Only lint and contracts |
| Clone setup | A setup script (recommended); A poe task ✓; README steps only |

## Rules and records

| Question | Options (✓ chosen) |
|---|---|
| httpx ban reach | No imports ✓; Not in the lockfile; Runtime only |
| Commit hooks record | Adopted ✓; Provisional; Keep as draft |
| Workspace and layout records | Provisional ✓; Adopted; Draft until Phase 1 passes |
| HTTP client and binary assets records | Both adopted ✓; Both provisional; Keep both as drafts |
| Check command record | Provisional ✓; Adopted; Draft |

## Claude's Discretion

None.

## Deferred Ideas

None.

---
type: Decision
title: Dependencies and pinning. Ranges, lockfile, cooldown, images, and actions
description: >-
  Python dependencies use compatible-release ranges, a locked install, and a three-day release cooldown, and container
  images and CI actions are pinned by digest and commit.
x-adr-status: adopted
tags: [python, dependencies, docker, ci, security]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Dependencies and pinning. Ranges, lockfile, cooldown, images, and actions

## Context

**Derivation.** Origin: an agent proposal that the project owner adopted. The session shows no statement from the owner
that asks for these rules. The agent wrote the record with the other Python records of 2026-12-22, after the owner asked
(00:57 UTC) for Python conventions to be extracted from a reference codebase, which is not named here. Which rules came
from that codebase and which from the agent is not recorded. The owner adopted the record with six others in one message
(01:56 UTC): "ok adopt all that seem good to adopt". Sources: the Claude Code session of 2026-12-22; the reference code,
which is not in this repository.

[uv manages dependencies and the lockfile](2026-12-21-python-toolchain-targets.md), and the project
[runs primarily in Docker](2026-12-21-container-platforms.md) on `linux/amd64` and `linux/arm64`.
How a dependency is declared, how soon a new release may be taken, and how images and CI actions are referenced were
not recorded. A tag such as `python:3.14-slim` or `actions/checkout@v5` can be moved by its publisher, so the same
file can build different things on different days.

The assistant proposed this record on 2026-12-21 and 2026-12-22. The project owner adopted this record on 2026-12-22.

## Decision

### Python packages

- **Ranges.** A dependency is declared with a compatible-release specifier, such as `~=2.14`. Tools with a row in the
  [version targets](../standards/version-targets.md) follow that target.
- **Lock.** `uv.lock` is committed. A commit hook keeps it current, and CI installs with `uv sync --locked`.
- **Cooldown.** `[tool.uv] exclude-newer = "3 days"`. The resolver ignores any release published in the last three
  days. A package from an index the project controls can be exempted by name with `exclude-newer-package`.
- **Groups.** Development tools go in the `dev` dependency group, not in `[project].dependencies`.
- **Python.** `.python-version` names the minor. CI upgrades to the latest patch of it instead of reusing whatever a
  runner cached.

### Images and actions

- A `FROM` line names the image by digest (`@sha256:...`), with the tag kept beside it for readability.
- The digest is that of the multi-platform manifest list, so one reference serves both platforms.
- A third-party CI action is referenced by its full 40-character commit SHA, with the version in a comment.

## Alternatives considered

- **Exact pins in `pyproject.toml`.** Not weighed. The lockfile already fixes exact versions.
- **No cooldown.** Not weighed. The cooldown's purpose is to keep a
  release that is pulled or found to be malicious soon after publication out of the lockfile.
- **Moving tags for images and actions.** Simpler to read and update, but not reproducible, and a compromised tag
  reaches the build unnoticed.

## Consequences

- Updates are explicit changes that show up in review.
- A security fix published today cannot be locked for three days unless the cooldown is lifted for that package.
- Pins go stale without a tool or a habit to refresh them. None is in place, and Renovate or Dependabot has not been
  discussed.
- No advisory source is checked as part of locking. That gap is already noted in the version targets.
- uv 0.14.0 accepted the relative form `"3 days"` in a scratch project on 2026-12-22.
- Examples in skills under `.claude/skills/` follow the pinning rule. The `python-uv` skill does not teach the
  cooldown.

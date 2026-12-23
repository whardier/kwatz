---
type: Decision
title: Check command. poethepoet tasks, with types and tests on every commit
description: >-
  poethepoet provides `uv run poe check` and `uv run poe setup`, and every commit runs lint, format, import contracts,
  the type check, and the tests.
x-adr-status: adopted
tags: [python, tooling, hooks]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# Check command. poethepoet tasks, with types and tests on every commit

## Builds on

- [Code style and checks](2026-12-22-python-code-style-and-checks.md) makes prek the hook runner. It left open
  where `ty check` runs and called for a setup script.
- `prek.toml` already holds the file checks; the guide describes them under Commit hooks in `DEVELOPMENT.md`.

## Context

**Derivation.** Origin: the project owner's answers to questions from the agent. In the Phase 1 discussion (2026-12-22,
23:27 to 23:29 UTC) they chose a task runner over the script the agent recommended, and then took the recommended
options: poethepoet, and every check on every commit. They chose a poe task for setup. They moved the record to
provisional then and to adopted on 2026-12-23. Sources: the Claude Code session of 2026-12-22;
`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`.

Roadmap Phase 1 requires one documented command that runs every check, and a commit that runs the same checks. The
project owner made these choices on 2026-12-22
(`.planning/phases/01-workspace-and-guardrails/01-CONTEXT.md`). Their reasons were not stated.

## Decision

- poethepoet is the task runner, a development dependency locked in `uv.lock`, with tasks in `pyproject.toml`.
- `uv run poe check` is the one documented command for lint, format, type check, import contracts, and tests.
- `uv run poe setup` sets up a clone: the environment, the prek hooks, and Git LFS. It takes the place of the setup
  script. It must not overwrite the Git LFS hooks.
- `ty check` and the tests run on every commit, beside Ruff and the import contracts.

## Alternatives considered

- **A `scripts/check` shell script.** Recommended by the agent; the project owner chose a task runner.
- **prek alone as the command.** Not chosen.
- **just or make.** Not chosen: each needs installing outside the lockfile.
- **Tests at pre-push, or checks only through the command.** Not chosen.
- **A setup script, or README steps only.** Not chosen.

## Consequences

- Commits get slower as the tests grow. This may need revisiting, for example by running only unit tests on commit.
- A new clone runs `uv run`, which creates the environment, before any hook exists.
- poethepoet needs a row in the [version targets](../standards/version-targets.md) when it is added.

---
type: Decision
title: Target Python 3.14 with uv, Ruff, ty, Hatchling, and pytest
description: >-
  Python 3.14 is the runtime and floor, the toolchain is uv, Ruff, ty, Hatchling with hatch-vcs, and pytest, and no
  library has a version target yet.
x-adr-status: adopted
tags: [python, tooling, standards]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-21T23:53:04Z" }
---

# Target Python 3.14 with uv, Ruff, ty, Hatchling, and pytest

## Context

**Derivation.** Origin: the project owner's answers to questions from the agent. During the first skill sync plan
(2026-12-21, 23:52 UTC) the agent proposed a toolchain with library targets. The owner chose Python 3.14, the option the
agent recommended, and cut the rest down: "tools only and right now no libraries.. uv, ruff, ty (type checker),
hatchling, hatch-vcs, pytest". The agent checked the version numbers. Sources: the Claude Code session of 2026-12-21;
`.claude/skill-sync/sync-log.md`; endoflife.date and the PyPI JSON API.

The first skill sync found no version targets for the project. The vendored reference skills state Python floors
from 3.7 to 3.12 and disagree on tooling: pip and `requirements.txt` or uv, Black or Ruff, mypy or pyright, setuptools
or Hatchling. A skill cannot be consolidated until it has one target.

The versions below were checked on 2026-12-21 against endoflife.date and the PyPI JSON API. The proposal and the user's
answers are summarized in `.claude/skill-sync/sync-log.md`.

## Decision

- Python 3.14 is both the runtime and the floor: `requires-python = ">=3.14"`.
- uv 0.14 manages environments, dependencies, locking, and Python installs.
- Ruff 0.17 lints and formats.
- ty 1 checks types.
- Hatchling 1 is the build backend, with hatch-vcs 0.5 supplying the version from the Git tag.
- pytest 9 runs tests.
- No library has a version target for now. The user's words: "we don't know what will be needed later."

The [version targets](../standards/version-targets.md) hold the current values.

## Alternatives considered

- Python 3.15, the current release, two months old on the decision date, and Python 3.13. The user chose 3.14, offered
  as one minor below current.
- mypy 2 as the type checker. The user chose ty.
- Setting library targets now (Pydantic 2, httpx 0.29, FastAPI 0.168, and others). The user declined, for the reason
  quoted above.

Black, isort, flake8, pyright, setuptools, pip and `requirements.txt` workflows, and Poetry appear in the reference
skills. This decision does not adopt them, so the consolidated skills do not teach them. Why each was not chosen was
not discussed.

## Consequences

- Skills state these targets and no others. A skill that teaches a library states no version for it and points at the
  documentation for the installed version.
- The floor appears in several places (`requires-python`, Ruff's `target-version`, ty's settings, Docker base images).
  When it moves, every copy moves in one change.
- The [container platforms decision](2026-12-21-container-platforms.md) means the Python base image must exist for
  `linux/amd64` and `linux/arm64` at the chosen version.
- A library needs a row in the version targets before a skill may pin it.

---
type: Standard
title: Version targets
description: The runtime and tool versions every skill and every piece of project code targets.
tags: [standards, python, tooling]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-21T23:53:04Z" }
---

# Version targets

These are the versions the project builds against. The
[toolchain decision](../decisions/2026-12-21-python-toolchain-targets.md) set them.

A major is the target. For a package below 1.0 the minor is the target, because breaking changes land in minors.

Last verified 2026-12-21 against endoflife.date (Python) and the PyPI JSON API (everything else). No security advisory
source was checked on that date.

## Runtime

| Thing | Target | Latest on the verified date | Notes |
| ----- | ------ | --------------------------- | ----- |
| Python | 3.14, `requires-python = ">=3.14"` | 3.14.11; 3.15.3 is current | One version for the runtime and the floor, one minor below current. |

## Tools

| Thing | Target | Latest on the verified date | Notes |
| ----- | ------ | --------------------------- | ----- |
| uv | 0.14 (pre-1.0) | 0.14.0 | Environments, dependencies, locking, Python installs. |
| Ruff | 0.17 (pre-1.0) | 0.17.8 | Linter and formatter. |
| ty | 1 | 1.5.0 | Type checker. |
| Hatchling | 1 | 1.33.0 | Build backend, always with hatch-vcs. |
| hatch-vcs | 0.5 (pre-1.0) | 0.5.0 | The version comes from the Git tag. |
| pytest | 9 | 9.2.0 | Test runner. |

## Not set

No library has a target. That covers application libraries (for example Pydantic, httpx, FastAPI, SQLAlchemy,
LangChain, OpenTelemetry, a task queue, a database driver, a logging library) and pytest plugins. The user's reason,
given on 2026-12-21: "we don't know what will be needed later."

Until a library has a row here, a skill may teach it but states no version for it, and says to check the documentation
for the installed version.

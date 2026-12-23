---
type: Standard
title: Version targets
description: The runtime and tool versions every skill and every piece of project code targets.
tags: [standards, python, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T01:23:44Z" }
---

# Version targets

These are the versions the project builds against. The
[toolchain decision](../decisions/2026-12-21-python-toolchain-targets.md) set the first six tools. The project owner
approved prek, import-linter, and the four test plugins on 2026-12-22, in the
[code style](../decisions/2026-12-22-python-code-style-and-checks.md),
[architecture](../decisions/2026-12-22-hexagonal-architecture.md), and
[testing](../decisions/2026-12-22-python-testing.md) records, and pytest-asyncio the same day in the
[async testing](../decisions/2026-12-22-python-async-testing.md) record. The project owner approved poethepoet,
setuptools-scm, and deptry, with their ranges, at the Phase 1 dependency checkpoint on 2026-12-23.

A major is the target. For a package below 1.0 the minor is the target, because breaking changes land in minors.

Last verified 2026-12-21 against endoflife.date (Python) and the PyPI JSON API (everything else); the rows added on
2026-12-22 were verified against the PyPI JSON API that day. The poethepoet, setuptools-scm, and deptry rows were
verified against the PyPI JSON API on 2026-12-23. No security advisory source was checked on any of these dates.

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
| prek | 0.6 (pre-1.0) | 0.6.2 | The standard hook runner. |
| import-linter | 2 | 2.18 | Checks the layer contracts. Approved, and may be replaced later. |
| pytest-socket | 0.8 (pre-1.0) | 0.8.1 | Blocks network access in tests. |
| typeguard | 4 | 4.7.0 | Runtime type checks during test runs. |
| Hypothesis | 6 | 6.177.1 | Property tests. |
| pytest-cov | 7 | 7.1.0 | Coverage reporting. |
| pytest-asyncio | 1 | 1.5.0 | Runs async tests, in strict mode. |
| poethepoet | 0.49 (pre-1.0) | 0.49.0 | Task runner behind `uv run poe`. |
| setuptools-scm | 10 | 10.3.4 | Build requirement beside hatch-vcs, which reads the tags through it. |
| deptry | 0.25 (pre-1.0) | 0.25.1 | Finds undeclared imports. |

## Document formats

| Thing | Target | Latest on the verified date | Notes |
| ----- | ------ | --------------------------- | ----- |
| Keep a Changelog | 2.0.0 | 2.0.0 | The format of `CHANGELOG.md`. Moved from 1.1.0 by the project owner on 2026-12-22; 2.0.0 changes the guidance, not the file format. Verified against keepachangelog.com that day. |

## Not set

No library has a target. That covers application libraries (for example Pydantic, httpx, FastAPI, SQLAlchemy,
LangChain, OpenTelemetry, pydantic-settings, Whenever, a task queue, a database driver, a logging library) and any
pytest plugin without a row above. The user's reason,
given on 2026-12-21: "we don't know what will be needed later."

Until a library has a row here, a skill may teach it but states no version for it, and says to check the documentation
for the installed version.

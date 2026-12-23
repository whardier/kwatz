---
type: Decision
title: Python testing. Layout, fakes, guards, and doctests
description: >-
  Tests mirror the layers, use in-memory fakes for use cases and real adapters against emulated services, run doctests,
  and can never reach the network.
x-adr-status: adopted
tags: [python, testing, conventions]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:00:59Z" }
---

# Python testing. Layout, fakes, guards, and doctests

## Context

**Derivation.** Origin: an agent proposal that the project owner adopted. The agent wrote the record after the owner
asked (2026-12-22, 00:57 UTC) for Python conventions to be extracted from a reference codebase, which is not named here.
Which rules came from that codebase and which from the agent is not recorded. On adoption (01:56 UTC) the owner said:
"testing is all approved". Sources: the Claude Code session of 2026-12-22; the reference code, which is not in this
repository.

pytest 9 is the [test runner](2026-12-21-python-toolchain-targets.md), and the
[code style record](2026-12-22-python-code-style-and-checks.md) puts tests in `tests/` beside `src/`. Nothing yet says
how tests are organized, what they may fake, or what keeps them hermetic.

The assistant proposed this record on 2026-12-22 from the development style the project owner asked the project to
adhere to. The project owner approved all of it, including the test plugins it names, and adopted the record the same
day.

## Decision

### Layout

- `tests/unit/` mirrors the package's layers, one directory per layer.
- `tests/integration/` runs each real adapter against its real dependency or an emulator of it, with the same
  assertions as its in-memory twin, as the `python-architecture-patterns` skill describes.
- `tests/functional/` drives the real entry points with the real composition root and adapters.
- `tests/data/` holds small, synthetic, committed test data with a README on naming. A session fixture fails fast with
  one message if a data file is broken.
- `tests/support/` holds plain helper modules, on `pythonpath`.
- No `__init__.py` under `tests/`. pytest runs with `--import-mode=importlib`. Tests do not import from each other.

### What a test may fake

- **Use cases are tested with in-memory fakes of the ports.** A fake is a small hand-written class. Never `MagicMock`
  for the project's own classes.
- **Adapters are tested against an emulator of the service they talk to,** not against a mock of the client library.
- **Failures an emulator cannot produce are injected by patching the project's own wrapper methods.**
- **Assert on outcomes:** what was stored, returned, or logged. Not on the emulator's internals or on call counts.
- **Seed with factories.** Fixtures return builder functions that take keyword overrides. Binary inputs are generated
  in the test, not committed.

### Guards

- **No network.** `pytest-socket` allows only localhost, set in `addopts`, so a client that was not faked fails at once
  instead of reaching a real service.
- **No ambient configuration.** An autouse fixture removes the developer's credentials and profile variables and sets
  fake ones, so a test cannot act as a real account.
- **Runtime type checks.** The typeguard pytest plugin checks the package's annotations during every test run, and
  only then. A `conftest.py` must not import the package at module level, or the package loads before the checker's
  import hook and goes unchecked. A canary test guards this.
- **Strict pytest.** `--strict-markers` and `--strict-config`. Markers: `unit`, `integration`, `functional`.
- **Coverage** is reported on every run with `pytest-cov`. No threshold is set.

### Examples and properties

- **Doctests on pure modules.** `--doctest-modules` with `testpaths = ["src", "tests"]` and the `ELLIPSIS` and
  `NORMALIZE_WHITESPACE` flags. A doctest never does I/O.
- **Property tests with Hypothesis** where inputs have structure worth exploring. Two profiles: `dev` explores more,
  `ci` is smaller and derandomized.
- **Generated artifacts are tested for staleness.** A file generated from code, such as an OpenAPI document, is
  committed, and a test fails when it no longer matches.

## Alternatives considered

- **Emulators for every test, with no fakes.** It exercises more real code, and it was weighed against fakes for use
  cases. Fakes were chosen there because they are fast and need nothing running.
- **`MagicMock` for ports.** Not chosen: a mock accepts any call, so it keeps passing after the port changes.
- **`tests/__init__.py` packages.** Not chosen: the importlib import mode makes them unnecessary.

## Consequences

- pytest-socket, typeguard, Hypothesis, and pytest-cov are in the [version targets](../standards/version-targets.md).
  An async test plugin is not: which one, and in which mode, is not decided.
- [Async first](2026-12-22-python-service-runtime.md) means most tests are coroutines. The plugin and its mode are not
  decided; the `python-testing` skill teaches pytest-asyncio in strict mode.
- Which emulators to use depends on stores and services that are not chosen yet.
- A service emulator that patches one client library does not intercept a different client for the same service. A
  change of client can silently turn an emulated test into a real call, which the network guard then catches.
- A test that needs process-scoped state enters the lifespan and leaves it, as the
  [application lifecycle record](2026-12-22-application-lifecycle-and-dependency-injection.md) describes.
- The `python-testing` skill covers some of this and not the rest.

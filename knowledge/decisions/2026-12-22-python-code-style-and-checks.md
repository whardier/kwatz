---
type: Decision
title: Python code style and checks. Ruff, hooks, and CI
description: >-
  How Python code is written and checked. Ruff builds on the python-code-style skill with an adjustable rule set, prek
  runs the hooks from the locked environment, and CI runs those same hooks.
x-adr-status: adopted
tags: [python, tooling, ci, conventions]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Python code style and checks. Ruff, hooks, and CI

## Context

**Derivation.** Origin: an agent proposal that the project owner adjusted and adopted. The agent wrote the record after
the owner asked (2026-12-22, 00:57 UTC) for Python conventions to be extracted from a reference codebase, which is not
named here. The owner said (01:02 UTC) that the Ruff rules will be adjusted as the project goes on and that the record
builds on the `python-code-style` skill, and on adoption (01:56 UTC): "prek is approved and should be standard".
Sources: the Claude Code session of 2026-12-22; the `python-code-style` skill; the reference code, which is not in this
repository.

[Ruff and ty are the lint, format, and type tools](2026-12-21-python-toolchain-targets.md), on Python 3.14. How code
is written, what the tools are set to, when they run, and whether CI and a developer's machine run the same checks
were not recorded.

The assistant proposed this record on 2026-12-21 and 2026-12-22. On 2026-12-22 the project owner settled the Ruff
part (it builds on the `python-code-style` skill, and the rule set is adjusted as the project goes on), approved
`prek` as the standard hook runner, and adopted the record.

## Decision

### Code conventions

- **Typing syntax:** built-in generics (`list[str]`), `X | None`, and the PEP 695 type parameter syntax
  (`class Result[T, E]`). No `typing.List`, `Optional`, `Union`, `TypeVar`, or `Generic`.
- **Imports:** absolute everywhere, including in `__init__.py`.
- **Layout:** tests live in `tests/` beside `src/`, not next to the modules they test.
- **Public names:** a package's `__init__.py` re-exports its public names and lists them in `__all__`.

### Async code

How [async first](2026-12-22-python-service-runtime.md) is applied in code.

- Anything that does I/O, or calls something that does, is `async def`: ports, use cases, adapters, and controllers.
- Pure code stays synchronous: domain models, validation, parsing, formatting. A function is not made `async` unless
  it awaits.
- A resource with a lifetime is an async context manager.
- A library that only offers blocking calls is wrapped inside its adapter, for example with `asyncio.to_thread`, so
  the blocking call never runs on the event loop and never shows in a port.
- `asyncio.TaskGroup` and `asyncio.timeout()` are the defaults. `gather` and `wait_for` need a reason, because they
  leave sibling tasks running when one fails.

### Ruff

- **Ruff is the only linter and formatter**, at the version in the
  [version targets](../standards/version-targets.md). Its configuration lives in `[tool.ruff]` in `pyproject.toml`.
- **The baseline is the configuration the `python-code-style` skill teaches:** line length 120, the formatter owns
  layout, `E501` ignored, absolute imports only, Google-style docstrings with tests exempt, and the rule families the
  skill selects.
- **`ASYNC` is added to that baseline,** because the code is [async first](2026-12-22-python-service-runtime.md).
- **The rule set is not fixed.** The user expects to adjust it as the project goes on. The list in `pyproject.toml`
  is the truth; this record does not repeat it.
- **How a rule changes.** A family is added, dropped, or ignored in `pyproject.toml`, with a comment that gives the
  reason. A rule that is wrong for one directory goes in `per-file-ignores`, and one that is wrong for one line gets
  `# noqa: <code>` with a reason. A change of that kind needs no decision record.
- **What needs a record:** a second linter or formatter, a change of line length, or dropping a whole area the
  conventions rely on (typing syntax, import form, docstrings).
- Vendored or verbatim code is excluded from lint and format, with a comment that says why.

### Comments and docstrings

- A comment says why, not what: the constraint, the trade-off, or the mistake it prevents.
- A decision that lives in one module is explained in that module's docstring.
- Pure functions carry doctest examples. See [testing](2026-12-22-python-testing.md).

### Hooks

- `prek` is the standard hook runner, configured in `prek.toml`.
- Ruff, the import contracts, and other project tools run as local hooks through `uv run --no-sync`, so the version
  comes from `uv.lock` alone. A hook pinned to its own revision would be a second version that nothing keeps in step.
- The hooks: `uv-lock`, `ruff check --fix`, `ruff format`, the
  [import contracts](2026-12-22-hexagonal-architecture.md), the standard file checks (merge conflicts, large files,
  private keys, TOML, YAML, and JSON syntax, trailing whitespace, end of file), and a staleness check for each
  generated file.
- A setup script creates the environment and installs the hooks. `--no-sync` needs the environment to exist.

### CI

- CI runs `prek run --all-files`, then the tests. It does not call each tool on its own, so the gate and the
  developer's hooks cannot drift apart.
- CI installs with `uv sync --locked` and checks out full history, because hatch-vcs takes the version from Git tags.
- `ty check` runs over `src` and `scripts`.

## Alternatives considered

- **A narrower rule set, written out in this record** (no `ANN`, `DTZ`, `C4`, or `TID`, and docstrings required on
  public functions only). An earlier proposal. The project owner chose to build on the skill and adjust as the project
  goes on. Two candidates from that proposal stay open: `W505` with `max-doc-length = 120`, which limits comment and
  docstring width that the formatter never rewraps, and a narrower docstring requirement.
- **`select = ["ALL"]` with documented ignores.** Raised as a question and not adopted.
- **Published pre-commit hooks for Ruff.** Not chosen, for the version reason above.
- **`pre-commit` instead of `prek`.** Not chosen. The project owner approved `prek` as the standard.
- **The `typing` module forms, relative imports, colocated tests.** The first is unnecessary at a 3.14 floor. The
  other two were not weighed.

## Consequences

- Where `ty check` runs, as a hook or only in CI, is not decided.
- `prek` 0.6 is in the version targets.
- A commit-message hook is not part of this record. GSD's hook already enforces Conventional Commits here.
- `DTZ` guards standard-library datetimes. Under the [timestamp decision](2026-12-22-timestamps.md) it catches code
  that should have used Whenever, so it stays useful.
- The `python-code-style` skill needs `ASYNC` added, and has to follow `pyproject.toml` once that file exists.

## Related records

- [Dependencies and pinning](2026-12-22-dependencies-and-pinning.md)

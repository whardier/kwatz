---
type: Decision
title: Hexagonal architecture. Layers, ports, and import contracts
description: >-
  The code follows ports and adapters in four layers with one allowed import direction, ports are Protocols in the
  domain, and import-linter enforces the rule.
x-adr-status: adopted
tags: [architecture, python]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Hexagonal architecture. Layers, ports, and import contracts

## Context

**Derivation.** Origin: the project owner's own statement, filled in by an agent proposal. On 2026-12-22 (00:57 UTC)
they said the project adheres to hexagonal architecture, and (01:02 UTC) that ports go in the domain, as the
`python-architecture-patterns` skill has it. The agent proposed the layer rules and the enforcement. On adoption (01:56
UTC) the owner said: "import-linter is approved but may be replaced by something else later". Sources: the Claude Code
session of 2026-12-22; the `python-architecture-patterns` skill.

The project is a local command-line tool and MCP server for ingest, retrieval, and synthesis, and it
[relies on FastAPI and async I/O](2026-12-22-python-service-runtime.md). That is at least three ways in, and no store,
model provider, or queue has been chosen yet.

The architecture and the layer layout are the project owner's decisions of 2026-12-22. The rules and the enforcement
were proposed by the assistant the same day. The project owner adopted this record on 2026-12-22. The project owner's
reasons for the architecture were not stated.

## Decision

### The architecture

The project adheres to hexagonal architecture, also called ports and adapters, and to DDD.

- The core holds the domain and the use cases. It names no framework, client library, database, or transport.
- The core declares what it needs from the outside as ports.
- Adapters implement the ports (driven adapters) or call the use cases (driving adapters: command line, MCP, HTTP).
- Dependencies point inward. An adapter may import the core. The core never imports an adapter.

### Layers

The layout follows the `python-architecture-patterns` skill, with ports in `domain/`. One import package under `src/`:

| Part | Holds | May import |
| ---- | ----- | ---------- |
| `domain/` | Entities, value objects, domain events, the error hierarchy, pure rules, and the ports | the standard library |
| `use_cases/` | One module per use case. They orchestrate ports and nothing else | `domain` |
| `adapters/` | Port implementations (driven) and controllers (driving) | `use_cases`, `domain` |
| `infrastructure/` | Settings, connector factories, and the composition root | everything |

How `adapters/` is divided between driven and driving adapters is not decided.

### Rules

- **Ports are `typing.Protocol` classes** named for the role, with no `I` prefix. Conformance is structural. An
  adapter does not subclass its port.
- **Every outside dependency sits behind a port**, and one adapter is the only code that knows that dependency's API.
- **The core is free of I/O and framework libraries.** `domain` and `use_cases` import no client library, web
  framework, validation library, or the settings module. Pydantic counts: request and response models live with the
  controllers. A pure library with no I/O is allowed in `domain` when hiding it behind a port would add only
  indirection.
- **Use cases do not depend on each other.** A step two use cases share moves to its own class that both are given.
- **One use case, one class,** with an `execute` method that takes a frozen request object and returns domain values.
- **Controllers are thin.** One parses the input, calls one use case, and maps the result. Driving adapters do not
  import each other.
- **Wiring happens in `infrastructure/`.** It is the only code that names concrete adapters and the only code that
  reads settings. Nothing is built at import time.
- **Ports exchange domain types and bytes.** A local file path, a client object, or a library's own type never crosses
  a port.

### Enforcement

`import-linter` is approved as the tool for this. The project owner noted on 2026-12-22 that it may be replaced by
something else later; the contracts below are what any replacement has to enforce.

It checks the rules as contracts in `[tool.importlinter]` in `pyproject.toml`, with
`include_external_packages = true`. It runs as a commit hook and in CI.

- A `layers` contract: `infrastructure`, `adapters`, `use_cases`, `domain`, each importing only what is below it.
- `forbidden`: `domain` and `use_cases` import none of the listed outside libraries. The list grows as libraries are
  adopted.
- `independence`: the driving adapters do not import each other, once `adapters/` has subpackages to name.

Imports under `TYPE_CHECKING` count. The skill's `rg` search for outward imports stays useful as a quick check.

## Alternatives considered

- **Abstract base classes for ports, or adapters that subclass the Protocol.** With subclassing, a method the adapter
  forgot inherits the Protocol's `...` body and returns `None` instead of failing the type check. It also makes adapters
  depend on the port at run time. The unit of work is the one place this is still open, in the persistence record, which
  is still a draft.
- **Separate `ports/`, `applications/`, and `repositories/` packages with a single `bootstrap.py`.** An earlier
  proposal. The project owner chose the skill's layout instead.
- **A hand-written test that parses imports.** Not chosen: a maintained tool states the same rules as configuration.
- **Layering by agreement only.** Not chosen: the rule is then only ever checked by hand.

## Consequences

- A choice of store, model provider, or queue becomes an adapter and a line of wiring, not a change to the core.
- With structural ports, the type checker reports an adapter that has drifted from its port at the line where it is
  wired in, and never checks an adapter that is not wired yet. Declaring conformance beside each adapter under
  `TYPE_CHECKING` would fix both. Whether to do that is open.
- `import-linter` 2 is in the [version targets](../standards/version-targets.md).
- The `python-architecture-patterns` skill already teaches this layout. It does not mention the import contracts.
- arc42 Chapter 5 (building block view) should describe these layers when `knowledge/architecture/` is started.

## Related records

- [Domain models and errors](2026-12-22-domain-models-and-errors.md)
- [Application lifecycle and dependency injection](2026-12-22-application-lifecycle-and-dependency-injection.md)

---
type: Decision
title: Persistence. Separate models, repositories, and a unit of work
description: >-
  Domain objects carry no storage annotations, storage models and mappers live in the persistence adapter, and a unit of
  work owns the transaction and exposes the repositories.
x-adr-status: adopted
tags: [python, architecture, persistence]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Persistence. Separate models, repositories, and a unit of work

## Context

**Derivation.** Origin: the project owner's request, filled in by an agent proposal. On 2026-12-22 (01:06 UTC) they
pointed to another codebase of theirs, which is not named here, for how persistence may need to be separated. The agent
wrote the record from it. The owner kept it a draft at first (01:56 UTC) and adopted it at 06:25 UTC by choosing "Adopt
as written", the option the agent recommended. Sources: the Claude Code session of 2026-12-22; the reference code, which
is not in this repository.

The project [follows hexagonal architecture](2026-12-22-hexagonal-architecture.md) and DDD. The user pointed on
2026-12-22 to a reference for "how persistence may need to be separated".

No store has been chosen. This record says how persistence is shaped whatever the store turns out to be.

The assistant wrote this record from that reference. The project owner said the overall layout of the reference is
not one to copy, and adopted this record as written on 2026-12-22. The points it lists as open stay open.

## Decision

### Three models, never one

| Model | Lives in | Knows about |
| ----- | -------- | ----------- |
| Domain object (entity, aggregate, value object) | `domain/` | nothing outside the domain |
| Storage model (table, document, row) | the persistence adapter | the driver or ORM |
| API schema (request, response) | the HTTP adapter | Pydantic |

- A domain object is never also a table or a response model.
- **Mapper functions in the persistence adapter are the only bridge** between domain objects and storage models: one
  to build a domain object from a stored row, one to build a new row, one to apply changes to an existing row.
- Identifiers are generated in the domain (UUID version 7) and passed down. The store does not assign them.
- Timestamps follow the [timestamp decision](2026-12-22-timestamps.md).

### Repositories and the unit of work

- **One repository port per aggregate,** in `domain/`, speaking domain types only.
- **A unit of work is the transaction boundary.** It is a port. It exposes the repositories as properties, owns
  `commit` and `rollback`, and is an async context manager that rolls back when the block raises.
- **Use cases reach persistence only through a unit of work,** and the use case calls `commit`. Nothing is committed
  implicitly when a request ends.
- **The unit of work does not own the connection or session.** It is given one opened for the request. See
  [application lifecycle](2026-12-22-application-lifecycle-and-dependency-injection.md).
- **Driver errors do not cross the boundary.** The adapter translates a constraint violation it recognizes into the
  matching domain error at every write boundary: adding, flushing, and committing. What it does not recognize
  propagates unchanged.
- **Every repository and unit of work has an in-memory implementation** that passes the same tests as the real one.

### Stores without transactions

For a store that cannot commit several writes at once, such as an object store or a directory of files, the same
shape applies as staged writes:

- Inside a session, staging an output touches nothing outside the adapter. `commit()` is the one call that publishes,
  in staging order. Leaving without committing discards what was staged.
- A commit that fails part-way cleans up what it created and raises an error that lists what it left in place.
- Outputs are written under the run's identifier, so a run never overwrites an earlier one.

### Where it goes

Connector factories in `infrastructure/`; storage models, mappers, repositories, and units of work under `adapters/`.
The subpackage names are not decided.

## Alternatives considered

- **Abstract base classes for repositories and the unit of work.** The reference does this, and gets the rollback on
  exit from the base class. The [architecture record](2026-12-22-hexagonal-architecture.md) proposes Protocol ports
  with no base class, under which each implementation writes its own `__aexit__`. Which wins for the unit of work is
  open.
- **One class as both domain object and table.** Not chosen: it puts storage annotations on entities.
- **Committing in the request dependency.** The `python-fastapi` skill's session dependency commits when the request
  ends. Under this record the use case commits, and the skill has to change to match.
- **Writing outputs as they are produced.** Not chosen: a failure half-way leaves a partial result published.

## Consequences

- Every aggregate costs a storage model and three mapper functions. That is the price of a domain with no storage
  imports.
- Where in-memory implementations live is open. The reference ships them in the package so other code can reuse them;
  the `python-architecture-patterns` skill puts them with the tests.
- A store without transactions cannot make a commit atomic. The cleanup rule narrows the gap and does not close it.
  Each such adapter has to document what a failed commit can leave behind.
- Old run outputs accumulate unless something removes them. No retention rule is decided.
- Domain events recorded on aggregates would be collected by the unit of work. Whether events and an outbox are used
  is not decided.

## Related records

- [Domain models and errors](2026-12-22-domain-models-and-errors.md)

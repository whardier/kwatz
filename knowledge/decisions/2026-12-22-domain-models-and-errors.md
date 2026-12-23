---
type: Decision
title: Domain models and errors
description: >-
  Domain values are frozen dataclasses that validate when built, every deliberate error descends from one base class,
  and each driving adapter maps errors to responses in one place.
x-adr-status: adopted
tags: [python, conventions, architecture]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:14:33Z" }
---

# Domain models and errors

## Context

**Derivation.** Origin: an agent proposal that the project owner adopted. The session shows no statement from the owner
about domain models or errors. The agent wrote the record after the owner asked (2026-12-22, 00:57 UTC) for Python
conventions to be extracted from a reference codebase, which is not named here. The owner adopted the record with six
others in one message (01:56 UTC): "ok adopt all that seem good to adopt". Sources: the Claude Code session of
2026-12-22; the reference code, which is not in this repository.

The project [follows hexagonal architecture](2026-12-22-hexagonal-architecture.md). The core needs a consistent way to
hold data and to say what went wrong, one that does not depend on a validation or web library.

The assistant proposed this record on 2026-12-22 from the development style the project owner asked the project to
adhere to. The project owner adopted this record on 2026-12-22.

## Decision

### Models

- Domain values and use case requests are `@dataclass(frozen=True, slots=True)`.
- A model built from outside data has a classmethod constructor, such as `from_raw`, that validates and raises a
  domain error. An invalid object cannot exist inside the core.
- A model that wraps a stored document keeps the document it was built from and hands out copies, never the original.
- A value gets a type that says what it is. An object-store key or other remote, `/`-separated name is a
  `PurePosixPath`, never `Path`, because it has no file system methods and cannot be opened as a local file by
  mistake. It becomes a string only at the edge: a client call, a response, a log line. `Path` is for local files.
- Timestamps follow the [timestamp decision](2026-12-22-timestamps.md).

### Errors

- Every error the project raises on purpose descends from one base class in `domain`.
- An error takes the values that describe it, keeps them as attributes, and builds its own message.
- A programming error, such as calling a method in a state that does not allow it, is a `RuntimeError` subclass and
  stays outside that hierarchy, so it is never mapped to a caller's mistake.
- A port's docstring names the errors its methods raise.
- Each driving adapter maps errors to its own responses in one module, with one ordered table, most specific first.
  Anything not in the table is an internal error.
- A rejection that is the caller's doing logs one warning line with the reason. A failure on our side logs the
  traceback.
- An error response never echoes the input, and an unexpected error returns a generic message. Validation errors
  report where and why, not the offending value.

## Alternatives considered

- **Pydantic models in the core.** Not chosen here: the core stays free of outside libraries. Pydantic stays with the
  controllers, where requests and responses are described, and in the settings class.
- **Plain strings for remote keys.** Not chosen: a string can be passed to anything that opens a file.

## Consequences

- `PurePosixPath` normalizes what it is given (`a//b` becomes `a/b`). A constructor that takes a stored key must
  reject one that does not survive the round trip, or it will point at a different object.
- Errors that only an adapter raises (a failed publish, a missing stored file) sit in `domain` under this record, mixed
  with business rules. Moving them beside their port is an option that has not been decided.

## Related records

- [Application lifecycle](2026-12-22-application-lifecycle-and-dependency-injection.md), for settings.

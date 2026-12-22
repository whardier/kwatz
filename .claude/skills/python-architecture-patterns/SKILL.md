---
name: python-architecture-patterns
description: >
  Load when structuring code as Hexagonal or Clean Architecture: a use case, port, adapter, repository, unit of
  work, or connector factory, an aggregate, value object, or domain event, or a broken import contract. Covers
  layer rules and persistence. Not for whether to abstract (python-design-patterns) or the directory tree
  (python-project-structure).
sources:
  - path: .reference/skills.sh/.agents/skills/architecture-patterns
    date: 2026-12-22
    hash: bfd02e3b52c08838d3a93ac17def96318a41a00f77798f162bfb78669d38e713
---

# Python architecture patterns

Targets Python 3.14 and import-linter 2. The project follows Hexagonal Architecture (ports and adapters, Alistair
Cockburn) with the tactical patterns of Domain-Driven Design (Eric Evans). This skill does not restate them. It
gives the rules this project applies and the shapes that are easy to get wrong. The decisions are the 2026-12-22
records in `knowledge/decisions/`: hexagonal architecture, domain models and errors, application lifecycle, and
persistence.

## Layers

`python-project-structure` owns the tree. One import package under `src/`, four layers, imports pointing inward.
Imports are absolute: `from shop.domain.ports import UnitOfWork`.

| Layer | Holds | May import |
| --- | --- | --- |
| `domain/` | Entities, value objects, domain events, the error hierarchy, pure rules, the ports | the standard library |
| `use_cases/` | One module per use case | `domain` |
| `adapters/` | Port implementations (driven) and controllers (driving: command line, MCP, HTTP) | `use_cases`, `domain` |
| `infrastructure/` | Settings, connector factories, the composition root | everything |

import-linter checks this on every commit and in CI, and an import under `TYPE_CHECKING` counts.

## Rules

- **The core is free of I/O and framework libraries.** `domain` and `use_cases` import no client library, web
  framework, validation library, or the settings module. Pydantic counts: request and response models live with the
  controllers. A pure library with no I/O (Whenever, for timestamps) is allowed in `domain` when a port would add
  only indirection.
- **Ports** are `typing.Protocol` classes in `domain/ports.py`, named for the role (`UserRepository`), with no `I`
  prefix. Conformance is structural: an adapter does not subclass its port. A subclass that forgets a method
  inherits the Protocol's `...` body and returns `None` instead of failing the type check.
- **Ports exchange domain types and bytes.** A local file path, a client object, or a library's own type never
  crosses a port. A port's docstring names the errors its methods raise.
- **Every outside dependency sits behind a port,** and one adapter is the only code that knows that dependency's
  API. The adapter translates the vendor's errors into domain errors.
- **One use case, one class,** with one `execute` method that takes a frozen request object and returns domain
  values. It takes its ports in the constructor and orchestrates them. No HTTP, no SQL.
- **Use cases do not depend on each other.** A shared step moves to its own class that both are given.
- **Controllers are thin.** One parses the input, calls one use case, and maps the result. Driving adapters do not
  import each other.
- **Entities carry no framework annotations.** The storage model lives in the persistence adapter. Use cases
  reach persistence only through a unit of work, and the use case calls `commit`.
- **Wiring happens in `infrastructure/`.** It is the only code that names concrete adapters and the only code that
  reads settings. Nothing is built at import time, and no connector is a module-level global.
- **A use case is built per request or command,** on its own unit of work. Connectors live for the process.

## Models

Value objects, domain events, and use case requests are `@dataclass(frozen=True, slots=True)`. Data from outside
enters through a classmethod constructor that validates and raises a domain error, so an invalid object cannot
exist inside the core.

```python
# --- shop/domain/values.py
@dataclass(frozen=True, slots=True)
class EmailAddress:
    value: str

    @classmethod
    def from_raw(cls, raw: str) -> Self:
        cleaned = raw.strip().lower()
        local, at, domain = cleaned.partition("@")
        if not (local and at and "." in domain) or "@" in domain:
            raise InvalidInputError("email", "must contain one '@' with a domain after it")
        return cls(cleaned)


def parse_key(raw: str) -> PurePosixPath:
    key = PurePosixPath(raw)
    if str(key) != raw:  # "a//b" would silently become "a/b" and name a different object
        raise InvalidInputError("key", "not in normal form")
    return key
```

A use case request has the same shape: `CreateUserRequest.from_raw(email=..., name=...)` builds its fields with their
own `from_raw` constructors. `references/clean-architecture.md` shows it.

- **`from_raw` is for outside data. `__post_init__` is only for an invariant of a value the core builds itself**
  (`Money` is never negative). Code inside the core calls the plain constructor with values already checked.
- **An object-store key or other remote, `/`-separated name is a `PurePosixPath`,** never `Path` or `str`: it has
  no file system methods, so it cannot be opened as a local file by mistake. It becomes a string only at the edge:
  a client call, a response, a log line. It normalizes what it is given, so a constructor that takes a stored key
  rejects one that does not survive the round trip, as `parse_key` does.
- **A model that wraps a stored document** keeps the document it was built from and hands out copies, never the
  original. `references/domain-driven-design.md` shows one.
- **Identifiers are UUID version 7,** generated in the domain with `uuid.uuid7()` and passed down. The store does
  not assign them. The caller generates a run's identifier the same way and passes it into the use case.
- **Timestamps** are `whenever.ZonedDateTime` values, and the current time is passed in, never read in the core.
  `python-timestamps` has the forms.
- `InvalidInputError` and the rest of the error hierarchy are in `python-error-handling`.

## Testing the core

A use case that needs a database to be tested has the boundary in the wrong place: it takes a concrete class
where it should take the port. Every port gets an in-memory implementation, a small hand-written class that
satisfies the Protocol structurally, never a mock.

```python
import pytest
from whenever import ZonedDateTime

from in_memory import InMemoryUnitOfWork  # tests/support/, shown in references/persistence.md
from shop.domain.errors import EmailAlreadyExistsError
from shop.use_cases.create_user import CreateUser, CreateUserRequest

NOW = ZonedDateTime.parse_iso("2026-01-01T00:00:00+00:00[UTC]")


@pytest.mark.asyncio
async def test_duplicate_email_is_rejected() -> None:
    use_case = CreateUser(InMemoryUnitOfWork(), clock=lambda: NOW)
    await use_case.execute(CreateUserRequest.from_raw(email="Alice@Example.com", name="Alice"))
    with pytest.raises(EmailAlreadyExistsError):
        await use_case.execute(CreateUserRequest.from_raw(email="alice@example.com", name="Other"))
```

- `tests/unit/` runs the domain and the use cases against the in-memory implementations. `tests/integration/` runs
  each real adapter against its real dependency or an emulator of it, with the same assertions as its in-memory
  twin, so the two cannot drift. `tests/functional/` drives the real entry points with the real composition root.
- What each directory may fake, and the pytest settings, are in `python-testing`.

## Not decided

Follow the shape shown and say it is open. Do not settle these in passing.

- **How `adapters/` divides into subpackages.** The examples use `adapters/persistence/` (driven) and
  `adapters/cli/`, `adapters/http/`, `adapters/mcp/` (driving). Those names are placeholders.
- **Protocol or abstract base class for the unit of work.** The examples use a Protocol, so each implementation
  writes its own `__aexit__`.
- **Where in-memory implementations live.** The examples keep them with the tests, in `tests/support/`. Shipping
  them in the package so other code can reuse them is the alternative.
- **Whether an adapter declares conformance under `TYPE_CHECKING`.** With structural ports, the type checker
  reports a drifted adapter only where it is wired in, and never checks one that is not wired yet.
  `references/persistence.md` shows the declaration.
- **Domain events and an outbox,** and whether errors only an adapter raises move out of `domain/`.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `lint-imports` reports a broken contract | Read the import chain it prints. Move the contract to a port in `domain/`; the adapter implements it and the composition root wires it. Do not add `ignore_imports` to pass. |
| ORM or validation-library fields on an entity | Split a storage model into the adapter and map both ways there. |
| A controller holds logic beyond parsing and mapping | Extract a use case. |
| One use case calls another | Move the shared step to its own class and give it to both. |
| An invalid value reaches business logic | Outside data skipped `from_raw`. Build the value at the controller, not later. |
| An entity or use case reads settings | Pass the values in from `infrastructure/`. The core never reads configuration. |
| A port takes or returns a `Path`, a client, or a driver row | Exchange a domain type or bytes, and convert inside the adapter. |
| A repository calls a use case after saving | Move that work to a use case or a domain service. |

A quick search of the inner layers for outward imports. No output means the rule holds:

```bash
rg -n '^\s*(from|import)\s+\S*\.(adapters|infrastructure)\b' src/*/domain src/*/use_cases
```

## References

- `references/clean-architecture.md`: read when writing a use case, a port, a vendor adapter, a controller, a
  connector factory, or the composition root, for one worked slice from entity to wiring.
- `references/persistence.md`: read when writing a repository, a unit of work, storage models and mappers, or an
  adapter for a store without transactions.
- `references/import-contracts.md`: read when setting up or changing the import-linter contracts, or when
  `lint-imports` fails.
- `references/domain-driven-design.md`: read when designing value objects, aggregates and their boundaries, domain
  events, or the translation between two bounded contexts.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where a module or a
  test file goes in the tree.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when designing a domain error or the
  error-to-response table of a driving adapter.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when writing the HTTP lifespan, typed state, `Depends`
  providers, or the SQLAlchemy unit of work.
- `python-testing` (`.claude/skills/python-testing/`): load when setting up async tests, fixtures, fakes, or
  integration tests for adapters.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when a model holds a timestamp or a use case
  needs the current time.
- `python-code-style` (`.claude/skills/python-code-style/`): load when adding the import contracts to the commit
  hooks or the CI gate.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether an abstraction is
  worth adding at all.

---
name: python-architecture-patterns
description: >
  Load when structuring code with Clean or Hexagonal Architecture, defining ports and adapters, modeling
  aggregates, value objects, domain events, or bounded contexts, or fixing cross-layer imports. Covers
  boundaries and in-memory test adapters. Not for whether to abstract (python-design-patterns) or the directory
  tree (python-project-structure).
sources:
  - path: .reference/skills.sh/.agents/skills/architecture-patterns
    date: 2026-12-22
    hash: bfd02e3b52c08838d3a93ac17def96318a41a00f77798f162bfb78669d38e713
---

# Python architecture patterns

Targets Python 3.14. The methods are the published ones: Clean Architecture (Robert C. Martin), Hexagonal
Architecture, also called Ports and Adapters (Alistair Cockburn), Onion Architecture (Jeffrey Palermo), and
Domain-Driven Design (Eric Evans). This skill does not restate them. It gives the rules this project applies and
the shapes that are easy to get wrong.

Clean, Hexagonal, and Onion are one rule with three vocabularies: dependencies point inward. Use the Clean names
below. Add the DDD tactical patterns only where the domain has invariants to protect. Start from the three layers
in `python-design-patterns`, and move to ports and adapters when use cases must be tested without infrastructure
or an implementation must be replaceable.

## Rules

- **Dependency rule.** `domain/` and `use_cases/` import only from `domain/` and the standard library. Nothing in
  them imports from `adapters/`, `infrastructure/`, a web framework, a database driver, or the settings module.
- **Ports** live in `domain/` and are `typing.Protocol` classes named for the role (`UserRepository`), with no `I`
  prefix and no base class for adapters to inherit. A port speaks domain types only.
- **Use cases** take ports in the constructor and expose one `execute` method. They hold orchestration, not HTTP
  and not SQL. A business rule failure is a domain exception defined in `domain/`.
- **Adapters** implement one port each, map storage rows or vendor responses to domain types in one private
  method, and translate vendor errors into domain errors or results. Repositories persist state only; they never
  call a use case.
- **Controllers** (HTTP handlers, CLI commands, MCP tools) do three things: parse the input, call one use case,
  map the result.
- **Entities** carry no framework annotations: no ORM columns, no validation-library fields. Keep a separate
  storage model inside the adapter when the driver needs one.
- **Wiring** happens once, at startup, in `infrastructure/`. It is the only code that names concrete adapters.

## Layout

`python-project-structure` owns the tree. This architecture adds four packages under `src/<package>/` and one test
split. Imports are absolute: `from <package>.domain.ports import UserRepository`.

| Package | Holds |
| --- | --- |
| `domain/` | Entities, value objects, domain events, domain errors, ports |
| `use_cases/` | One module per use case |
| `adapters/` | Port implementations and controllers |
| `infrastructure/` | Settings, connections, the composition root |
| `tests/unit/` | Use cases and domain, run against in-memory adapters |
| `tests/integration/` | Each real adapter against the real dependency, in Docker |

## In-memory adapters for tests

A use case that needs a database to be tested has the boundary in the wrong place. Every port gets an in-memory
adapter that lives with the tests. It satisfies the Protocol structurally, with no inheritance.

```python
import pytest

from shop.domain.errors import EmailAlreadyExistsError
from shop.domain.user import User
from shop.use_cases.create_user import CreateUser, CreateUserRequest


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._store: dict[str, User] = {}

    async def find_by_id(self, user_id: str) -> User | None:
        return self._store.get(user_id)

    async def find_by_email(self, email: str) -> User | None:
        return next((u for u in self._store.values() if u.email == email), None)

    async def save(self, user: User) -> None:
        self._store[user.id] = user


async def test_duplicate_email_is_rejected() -> None:
    use_case = CreateUser(InMemoryUserRepository())
    await use_case.execute(CreateUserRequest(email="alice@example.com", name="Alice"))
    with pytest.raises(EmailAlreadyExistsError):
        await use_case.execute(CreateUserRequest(email="alice@example.com", name="Other"))
```

Running `async def` tests is set up in `python-testing`. Give each real adapter an integration test that runs the
same assertions as its in-memory twin, so the two cannot drift.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| A use case test needs a running database | The use case takes a concrete class. Type the constructor as the port and pass the in-memory adapter. |
| `ImportError: cannot import name` between `use_cases` and `adapters` | A use case imports an adapter. Move the contract to a port in `domain/`; the adapter implements it and the composition root wires it. |
| ORM or validation-library fields on an entity | Split a storage model into the adapter and map both ways there. |
| A controller holds logic beyond parsing and mapping | Extract a use case. |
| An invalid value object reaches business logic | Validate in `__post_init__` so it cannot be constructed. |
| An entity reads settings | Pass the values in from `infrastructure/`. The domain never reads configuration. |
| Two aggregates import each other | One emits a domain event; a use case for the other reacts to it. |
| A repository calls a use case after saving | Move that work to a use case or a domain service. |
| One context imports another context's entities | Hold a local value object (`CustomerId`) and reach the other context through a port (Anti-Corruption Layer). |

To find violations, search the inner layers for outward imports. No output means the rule holds:

```bash
rg -n '^\s*(from|import)\s+\S*\.(adapters|infrastructure)\b' src/*/domain src/*/use_cases
```

## References

- `references/clean-architecture.md`: read when writing a use case, a port, a storage or vendor adapter, or the
  composition root, for one worked slice from entity to wiring.
- `references/domain-driven-design.md`: read when designing value objects, aggregates and their boundaries,
  domain events with an outbox, or the translation between two bounded contexts.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether a boundary or an
  abstraction is worth adding at all.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when laying out the package that
  these four packages sit in.
- `python-testing` (`.claude/skills/python-testing/`): load when setting up async tests, fixtures, or integration
  tests for adapters.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when designing the domain error
  hierarchy or validating input at a controller.

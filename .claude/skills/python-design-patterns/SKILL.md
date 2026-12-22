---
name: python-design-patterns
description: >
  Load when deciding whether to add an abstraction, splitting a class or function that does too much, choosing
  inheritance or composition, or wiring dependencies so code can be tested. Covers those judgment calls and their
  failure cases. Not for Clean, Hexagonal, or DDD structure (python-architecture-patterns).
sources:
  - path: .reference/skills.sh/.agents/skills/python-design-patterns
    date: 2026-12-22
    hash: bb31c26764cb2bf8f19955e1610e8102509cb1569e1575a413ffb3ada23a3c16
---

# Python design patterns

Targets Python 3.14. The principles here are the established ones: KISS, the Single Responsibility Principle (SRP),
Separation of Concerns, composition over inheritance, the Rule of Three, and constructor dependency injection. This
skill does not define them. It says how to decide with them.

## Decide in this order

1. **Delete first.** Remove dead code and unused options before judging the design that is left.
2. **Take the simplest thing that meets a stated requirement.** A pattern needs a concrete requirement that the
   simple version fails. A dict from name to class replaces a factory with a registration decorator:

   ```python
   FORMATTERS: dict[str, type[Formatter]] = {"json": JsonFormatter, "csv": CsvFormatter}


   def get_formatter(name: str) -> Formatter:
       if name not in FORMATTERS:
           raise ValueError(f"unknown format: {name}")
       return FORMATTERS[name]()
   ```

3. **Abstract on the third case, not the second.** Two functions with the same loop shape but different validation,
   processing, and errors are not the same thing. Leave them duplicated. Exception: when the copies have already
   drifted apart in a way that causes bugs, extract now and add a test for the shared behavior.
4. **Split by reason to change.** List every change that would make you edit the unit. Items from different areas
   (HTTP parsing, business rules, formatting) mean split it. Items from one area mean leave it, whatever its size.
5. **Extract a function** when it serves more than one purpose, nests three or more levels deep, or runs past 20 to
   50 lines. The caller should then read as the list of steps.

## Layers

Keep three concerns apart, with imports pointing one way: handler, then service, then repository.

- **Handler**: parse the request, call one service method, format the response. No business rules and no queries.
- **Service**: business rules and orchestration. Takes and returns domain types. Prefer pure functions that receive
  loaded data (`calculate_discount(user, orders)`) over functions that fetch it themselves.
- **Repository**: queries, external calls, caches. Returns domain types, never driver rows or ORM models.

Do not return an ORM model or any other storage type from a handler. Map it to a response type at the boundary, so
a schema change is not an API change.

## Composition and dependency injection

- Give a class its collaborators through the constructor. Do not construct a client inside `__init__`: it cannot be
  replaced in a test.
- Type each collaborator as a `typing.Protocol` that the consumer owns, with only the methods it calls. Production
  classes and test fakes then need no common base class.
- Inherit only for a real "is a" relation with shared behavior. To add a channel, a backend, or a strategy, pass
  another collaborator.
- Build the object graph in one place at startup (the composition root). Nothing else chooses a concrete class.

```python
import logging
from typing import Protocol

logger = logging.getLogger(__name__)


class UserRepository(Protocol):
    async def get_by_id(self, user_id: str) -> User | None: ...


class Cache(Protocol):
    async def get(self, key: str) -> str | None: ...
    async def set(self, key: str, value: str, ttl: int) -> None: ...


class UserService:
    def __init__(self, repository: UserRepository, cache: Cache) -> None:
        self._repo = repository
        self._cache = cache

    async def get_user(self, user_id: str) -> User:
        key = f"user:{user_id}"
        if (cached := await self._cache.get(key)) is not None:
            logger.debug("cache hit for %s", key)
            return User.from_json(cached)
        user = await self._repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        await self._cache.set(key, user.to_json(), ttl=300)
        return user


# production: UserService(SqlUserRepository(db), NetworkCache(client))
# tests:      UserService(InMemoryUserRepository(), FakeCache())
```

## Troubleshooting

| Symptom | Do this |
| --- | --- |
| A class keeps growing but splitting feels wrong | Apply the reason-to-change test from step 4. One area of change means the size is fine. |
| A constructor takes seven or more dependencies | The class has too many responsibilities. Split the class first; each constructor then shrinks. |
| Wrappers nest so deep that a call is hard to trace | Keep composition to two or three levels. Replace a chain of wrapper objects with a Protocol or plain function composition. |
| The Rule of Three says wait, but copies are diverging into bugs | Extract now, with a test on the shared behavior. The rule is a heuristic. |
| A service imports from the handler layer | Move the shared types into a module both layers import, so imports still point handler, service, repository. |
| Business logic cannot be tested without a database | The function fetches its own data. Pass the loaded data in, or inject a repository Protocol and use a fake. |

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when the layers need named
  ports and adapters, aggregates, or bounded contexts.
- `python-anti-patterns` (`.claude/skills/python-anti-patterns/`): load when reviewing finished code before a merge.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where the modules for
  each layer live.
- `python-testing` (`.claude/skills/python-testing/`): load when writing the fakes and the tests for each layer.

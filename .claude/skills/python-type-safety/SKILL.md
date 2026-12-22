---
name: python-type-safety
description: >
  Load when adding or fixing type annotations, writing a generic class or function, defining a Protocol, narrowing a
  union, silencing a type error, or configuring the type checker. Covers Python 3.14 typing syntax and ty
  configuration and suppressions. Not for lint and format settings (python-code-style) or exception design
  (python-error-handling).
sources:
  - path: .reference/skills.sh/.agents/skills/python-type-safety
    date: 2026-12-22
    hash: f993e4c721397568ebfa3f40693c768470c10bf5966fc0aa071925eaa3b61918
  - path: .reference/skills.sh/.agents/skills/python-code-style
    date: 2026-12-22
    hash: ac7538b1ccb0e4b1cbcccfe883ff3d5e004e138af1b6830359a81a0400abc71c
---

# Python type safety

Targets ty 1 and Python 3.14. ty is the only type checker: ty, not the stale mypy or pyright, and none of their
settings or comments apply.

## ty configuration

```toml
[tool.ty.src]
include = ["src", "tests"]

[tool.ty.rules]
possibly-unresolved-reference = "error"
possibly-missing-attribute = "error"
possibly-missing-import = "error"
missing-type-argument = "error"
blanket-ignore-comment = "error"

[[tool.ty.overrides]]
include = ["tests/**"]

[tool.ty.overrides.rules]
possibly-missing-attribute = "ignore"
```

```bash
uv add --dev "ty>=1,<2"
uv run ty check
uv run ty explain rule <rule>
```

- ty takes the Python version from `requires-python`, so do not repeat it under `[tool.ty.environment]`.
- ty has no `strict` switch. Each rule has a level: `error`, `warn`, or `ignore`. The rules listed above are off by
  default and are turned on here. `all = "error"` exists but also enables rules too noisy to keep on.
- A warning fails the run, the same as an error (`error-on-warning` defaults to true).
- Run ty through `uv run` so it sees the project's `.venv`. An `unresolved-import` for an installed package usually
  means it ran outside it.
- For a dependency with no type information, list it under `[tool.ty.analysis]` in `replace-imports-with-any`
  (`["legacy_lib.**"]`) instead of ignoring every use.
- To adopt ty in code with many existing errors, relax rules for those paths with `[[tool.ty.overrides]]`, or run
  `uv run ty check --add-ignore` once to write a specific suppression on each line, then remove them over time.
- ty does not report a missing annotation. Ruff's `ANN` rules do; `python-code-style` enables them.

## Suppressions

```python
value: int = load()  # ty: ignore[invalid-assignment]  the loader is typed as object upstream
```

- Always name the rule and say why. Several rules are comma-separated.
- `# ty: ignore[...]`, not a bare `# type: ignore`, which hides every error on the line and which
  `blanket-ignore-comment` does not catch.
- An unused suppression is reported (`unused-ignore-comment`) and fails the run. Delete it.
- Prefer a real fix: narrow the type, annotate the source, or correct the signature. `cast()` and `Any` are
  suppressions too.

## Rules for annotations

- Annotate every parameter and return type, including `-> None`. An unannotated parameter is `Unknown`: ty checks
  nothing done with it and reports nothing.
- Built-in generics and unions: `list[str]`, `dict[str, int]`, `X | None`. Never `List`, `Dict`, `Optional`, `Union`.
- PEP 695 type parameters: `class Box[T]`, `def first[T](items: Sequence[T]) -> T`, `type Alias = ...`. Never
  `TypeVar`, `Generic`, or `TypeAlias`. No `from __future__ import annotations`; 3.14 evaluates annotations lazily.
- Always give type arguments: `list[str]`, not `list`.
- Accept the widest type and return the narrowest: parameters take `Sequence`, `Mapping`, or `Iterable` from
  `collections.abc`; returns are concrete, such as `list[str]`.
- Return `X | None` when absence is normal, and make the caller handle it.
- `object` for a value you only pass along; `Any` only at a boundary with untyped data, converted to a real type at
  once.
- `Self` for methods that return their own class. `@override` on every method that overrides one.

## Narrowing

ty narrows on `is None`, `isinstance`, `match`, truthiness, and early `return` or `raise`. Write the check so the
checker can follow it, and let `assert_never` prove a union is handled completely.

```python
from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True, slots=True)
class Ok[T]:
    value: T


@dataclass(frozen=True, slots=True)
class Err[E: Exception]:
    error: E


type Result[T, E: Exception] = Ok[T] | Err[E]


def parse_port(raw: str) -> Result[int, ValueError]:
    try:
        return Ok(int(raw))
    except ValueError as exc:
        return Err(exc)


def describe(result: Result[int, ValueError]) -> str:
    match result:
        case Ok(value=port):
            return f"port {port}"
        case Err(error=exc):
            return f"invalid: {exc}"
        case _:
            assert_never(result)
```

- Filtering narrows: `[item for item in items if item is not None]` is `list[Item]`.
- A custom guard returns `TypeIs[Narrow]`, which narrows both branches and requires `Narrow` to be a subtype of the
  parameter's type. `list[str]` is not a subtype of `list[object]`; use `Sequence` on both sides. Use `TypeGuard`
  only when that relation cannot hold.
- `reveal_type(x)` prints what ty inferred. Remove it before committing.

## Generics and protocols

Bound a type parameter when the body needs something from it. The caller gets its own type back.

```python
from collections.abc import Iterable
from datetime import datetime
from typing import Protocol


class HasCreatedAt(Protocol):
    @property
    def created_at(self) -> datetime: ...


def newest[T: HasCreatedAt](items: Iterable[T]) -> T:
    return max(items, key=lambda item: item.created_at)


class Repository[T, K](Protocol):
    async def get(self, key: K) -> T | None: ...
    async def save(self, entity: T) -> T: ...
    async def delete(self, key: K) -> bool: ...
```

- Define an interface as a `Protocol` in the module that consumes it. Implementations match by shape and do not
  inherit from it: any class with those three methods is a `Repository[Note, str]`.
- Keep protocols small, one capability each: `Closeable` with `close()`, `HasId` with an `id` property.
- `@runtime_checkable` makes `isinstance` work, but it checks only that the members exist, not their signatures.
- A classmethod constructor in a protocol returns `Self`: `def from_dict(cls, data: dict[str, object]) -> Self`.

## Aliases and callables

```python
from collections.abc import Awaitable, Callable
from typing import Protocol

type UserId = str
type Handler[T] = Callable[[bytes], T]
type AsyncHandler[T] = Callable[[bytes], Awaitable[T]]


class OnProgress(Protocol):
    def __call__(self, current: int, total: int, *, message: str = "") -> None: ...
```

- Name a type with the `type` statement once it is repeated or longer than a few tokens.
- `Callable` cannot express keyword or default arguments. Use a `Protocol` with `__call__` for those.
- `type UserId = str` is only a name. Use `NewType` when two strings must not be interchangeable.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-code-style` (`.claude/skills/python-code-style/`): load when configuring Ruff, including the rules that
  rewrite old typing syntax.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when deciding between returning `None`, a
  result type, or raising.

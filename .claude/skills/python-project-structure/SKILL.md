---
name: python-project-structure
description: >
  Load when laying out a Python project, deciding where a module, package, or test file goes, splitting a file that
  grew too large, or defining a public API with `__all__`. Covers the `src/` layout, module boundaries, file naming,
  and `tests/`. Not for build metadata (python-packaging) or Clean and Hexagonal layering
  (python-architecture-patterns).
sources:
  - path: .reference/skills.sh/.agents/skills/python-project-structure
    date: 2026-12-22
    hash: b7d35eb6783ddf2a99c130dc570e47341fd78749024382a6f74d146024404918
---

# Python project structure

Targets Python 3.14. This skill owns the directory tree. Other skills state only how they differ from it. The
package is laid out as four layers: `python-architecture-patterns` has the rules for what each may hold and import.

## The tree

```text
shop/
├── pyproject.toml
├── uv.lock
├── .python-version
├── README.md
├── knowledge/                 # decisions, architecture chapters, integration registrations
├── src/
│   └── shop/
│       ├── __init__.py        # public API and __all__
│       ├── __main__.py        # python -m shop
│       ├── py.typed
│       ├── domain/            # entities, value objects, events, errors.py, ports.py
│       ├── use_cases/         # one module per use case: create_user.py
│       ├── adapters/          # port implementations and controllers
│       └── infrastructure/    # settings.py, connectors.py, container.py
└── tests/                     # no __init__.py anywhere below here
    ├── conftest.py
    ├── unit/                  # one directory per layer
    │   ├── domain/
    │   ├── use_cases/
    │   ├── adapters/
    │   └── infrastructure/
    ├── integration/           # each real adapter against its dependency or an emulator
    ├── functional/            # the real entry points, wired by the real composition root
    ├── data/                  # small, synthetic, committed files, with a README.md on naming
    └── support/               # plain helper modules, on pythonpath
```

- **`src/` layout, always.** The package is importable only once installed, so tests run against what users get, not
  against the working directory. `uv sync` installs it in editable mode.
- **One import package per distribution**, named like the project with `_` for `-`. The four layer packages sit
  directly under it. There is no grouping by sub-domain and no `api/`, `services/`, `repositories/` scheme.
- **How `adapters/` divides into subpackages is not decided.** Examples in other skills use placeholder names such
  as `adapters/persistence/` and `adapters/http/`. Say so when adding one.
- **Tests live in `tests/` beside `src/`**, never next to the modules. A unit test mirrors the module's path:
  `src/shop/use_cases/create_user.py` is tested by `tests/unit/use_cases/test_create_user.py`.
- **No `__init__.py` under `tests/`.** pytest runs with `--import-mode=importlib`, so two test files may share a
  base name. A test imports the package by its absolute name, as a user would, and never imports another test.
  Shared code goes in `tests/support/` and is imported by its bare module name: `from in_memory import ...`.
- What each test directory may fake, the markers, and the pytest settings belong to `python-testing`.

## Module boundaries

- **One concept per file.** Split a file when it handles unrelated responsibilities, when its classes change for
  different reasons, or when it passes roughly 300 to 500 lines. Name the parts for what they hold: `user.py`,
  `ports.py`, `create_user.py`, not `utils.py` or `helpers.py`.
- **A module goes in the innermost layer whose import rule it can keep.** Code that names a client library, a
  framework, or Pydantic is an adapter. Code that names a concrete adapter or reads settings is infrastructure.
- **Stay shallow.** A layer gains a subpackage only when its modules form a group of their own. A path such as
  `shop/adapters/core/internal/impl/` is a defect.
- **Dependencies point inward:** `infrastructure`, then `adapters`, then `use_cases`, then `domain`. import-linter
  checks it on every commit.
- **Mark internals.** A module or name that other packages must not import starts with `_`.

## Public API

Every `__init__.py` that exports anything lists it in `__all__`, using absolute imports. Names not listed are
internal.

```python
"""The shop's domain: users, their values, and the errors they raise."""

from shop.domain.errors import ShopError
from shop.domain.user import User
from shop.domain.values import EmailAddress

__all__ = ["EmailAddress", "ShopError", "User"]
```

- Consumers may import from the package, `from shop.domain import User`. That lets files move without breaking
  callers.
- Ruff reports an import in `__init__.py` that is missing from `__all__` (`F401`), so the list cannot drift.
- Keep `__init__.py` to imports and `__all__`. Work done at import time slows every command and makes import order
  matter. An `__init__.py` re-exports only from its own layer or a lower one.
- Never write `__version__ = "..."`. The version comes from the Git tag; `python-packaging` shows how to read it.
- The top-level `shop/__init__.py` exports only what outside users need, not every layer's API.

## Names and imports

- Files and packages are `snake_case`, spelled out: `user_repository.py`, not `usr_repo.py`.
- A use case module is named for the action and holds its request and its class: `create_user.py` holds
  `CreateUserRequest` and `CreateUser`.
- Absolute imports everywhere, including `__init__.py`: `from shop.domain.user import User`, never
  `from .user import User`. Ruff enforces it with `TID252`, as `python-code-style` configures.

## Where things go

| Thing | Place |
| ----- | ----- |
| Entity, value object, domain event | `src/shop/domain/`, one module per concept |
| Error the project raises on purpose | `src/shop/domain/errors.py` |
| Port (a `Protocol` the core needs) | `src/shop/domain/ports.py` |
| Use case and its request | `src/shop/use_cases/<action>.py` |
| Port implementation, storage model, mapper | `src/shop/adapters/`, in the adapter that owns the dependency |
| Controller and its request and response models | `src/shop/adapters/`, in the driving adapter |
| Settings class | `src/shop/infrastructure/settings.py` |
| Connector factory | `src/shop/infrastructure/connectors.py` |
| Composition root | `src/shop/infrastructure/container.py` |
| Function a console command or `__main__.py` starts from | `src/shop/infrastructure/`, registered in `[project.scripts]` |
| Packaged data files | `data/` inside the layer package that reads them |
| In-memory port implementations, test helpers | `tests/support/` |
| Shared test fixtures | `tests/conftest.py`, or a `conftest.py` in the test directory that uses them |
| Test data files | `tests/data/` |
| Type marker for a typed package | `src/shop/py.typed` |
| Decisions and architecture chapters | `knowledge/decisions/`, `knowledge/architecture/` |
| Registration of an interface others depend on | `knowledge/integrations/` |

- The function an entry point starts from opens the composition root, which no adapter may import, so it sits in
  `infrastructure/`. Its module name is not decided. The command's parsing and output are a driving adapter.
- Where in-memory implementations live is not decided. They are kept with the tests for now.
- A change to the scheme itself (a new layer, a second top-level package, how `adapters/` divides) is a decision to
  record.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when deciding what a layer
  may hold or import, writing a port or an adapter, or fixing a broken import contract.
- `python-testing` (`.claude/skills/python-testing/`): load when writing tests, fixtures, or the pytest settings
  the test tree relies on.
- `python-packaging` (`.claude/skills/python-packaging/`): load when writing `pyproject.toml` metadata, entry points,
  or the version.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether to split a class or
  add an abstraction.

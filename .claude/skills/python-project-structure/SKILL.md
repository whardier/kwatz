---
name: python-project-structure
description: >
  Load when laying out a Python project or workspace, choosing the package, module, or test directory for code,
  adding a workspace package, splitting a large file, or defining a public API with `__all__`. Covers `src/`,
  naming, and `tests/`. Not for build metadata (python-packaging) or Clean and Hexagonal layering
  (python-architecture-patterns).
sources:
  - path: .reference/skills.sh/.agents/skills/python-project-structure
    date: 2026-12-22
    hash: b7d35eb6783ddf2a99c130dc570e47341fd78749024382a6f74d146024404918
  - path: .reference/skills.sh/.agents/skills/python-project-structure
    date: 2026-12-29
    hash: b7d35eb6783ddf2a99c130dc570e47341fd78749024382a6f74d146024404918
  - path: .reference/skills.sh/.agents/skills/python-project-structure
    date: 2026-12-30
    hash: 87c846a2b5674edcae0058cfed0d72533cdcd0a2113863a31fcf39178372c68f
---

# Python project structure

Targets Python 3.14 and uv 0.14. This skill owns the directory tree. Other skills state only how they differ from
it. The repository is one uv workspace of several packages; the decisions are the project layout, workspace, and
testing records in `knowledge/decisions/`. Examples call the project `shop`. The package scheme is not yet validated
against working code.

## The tree

```text
shop/                          # virtual workspace root: no [project] table, no src/
├── pyproject.toml             # workspace, dev tools, Ruff, ty, pytest, coverage, import contracts
├── uv.lock                    # one for every package
├── .python-version
├── knowledge/
├── packages/                  # members = ["packages/*"]
│   ├── shop-core/
│   │   ├── pyproject.toml
│   │   ├── src/shop_core/
│   │   │   ├── __init__.py    # public API and __all__
│   │   │   ├── py.typed
│   │   │   ├── domain/        # entities, values, events, errors.py, ports.py
│   │   │   └── use_cases/     # one module per use case
│   │   └── tests/             # no __init__.py anywhere below here
│   │       ├── unit/          # one directory per layer
│   │       ├── integration/   # each real adapter against its dependency or an emulator
│   │       ├── functional/    # real entry points, real composition root
│   │       ├── data/          # small, synthetic, committed files, README.md on naming
│   │       └── support/       # plain helper modules, on pythonpath
│   ├── shop-storage-sql/      # a capability package; same pyproject.toml, src/, tests/
│   ├── shop-catalog-http/     # another
│   ├── shop-server/
│   └── shop-cli/
└── tests/                     # only tests that cross packages
```

## Packages

| Package | Holds | May depend on |
| ------- | ----- | ------------- |
| `shop-core` | Domain, ports, use cases. One package: no API and SDK split | no other member |
| `shop-<area>-<implementation>` | One capability: driven adapters for the core's ports | `shop-core` |
| `shop-server` | Composition root, settings, connector factories, driving adapters | everything below it |
| `shop-cli` | A client of the server | `shop-core` |

- In this project the areas are `ingest`, `retrieval`, `synthesis`, and `storage`. Atlassian source packages end in
  `-cloud`, so a Data Center adapter needs no rename.
- Capability packages never import each other, and the core imports none of them.
- A directory is named for the package it publishes. The import name is flat, one top-level name per package
  (`shop_storage_sql`), never a shared `shop.` namespace.
- Each member has its own `pyproject.toml` and version (`python-packaging`). It declares every member and library it
  imports: one shared environment hides a missing declaration (`python-uv`).
- Packages maintained by a community are out of scope.

## Adding a package

1. Create `packages/<name>/` by copying a neighbor, which brings the build and version settings. `uv init` alone
   writes a static version.
2. Change the name everywhere in its `pyproject.toml`, `src/`, and tests.
3. Add the import name to every list in the root `pyproject.toml`: `root_packages` and the contracts
   (`python-architecture-patterns`), typeguard packages, and coverage `source`. A package missing from
   `root_packages` is not checked at all.
4. `uv lock`, `uv sync`, then run the checks. `DEVELOPMENT.md` has this repository's exact steps.

## Tests

- A member's tests live in its own `tests/`, beside its `src/`, never next to modules. A unit test mirrors the
  module's path: `src/shop_core/use_cases/create_user.py` is tested by `tests/unit/use_cases/test_create_user.py`.
- A test that needs several packages goes in the root `tests/`.
- No `__init__.py` under `tests/`. pytest runs with `--import-mode=importlib`, so files in different members may share
  a name. A test imports packages by their absolute names and never imports another test.
- Shared code goes in a member's `tests/support/` and is imported by bare module name: `from in_memory import ...`.
  List each such directory in the root `pythonpath`, and in `[tool.ty.environment] extra-paths` or `ty check` cannot
  resolve the import. Keep module names unique across members, since the first match on the path wins. No record
  decides that naming rule.
- What each directory may fake, the markers, and the pytest settings belong to `python-testing`.

## Module boundaries

- **One concept per file.** Split a file when it handles unrelated responsibilities, when its classes change for
  different reasons, or when it passes roughly 300 to 500 lines. Name the parts for what they hold: `user.py`,
  `ports.py`, `create_user.py`, not `utils.py` or `helpers.py`.
- **Code goes in the innermost package and layer whose import rule it can keep.** Code that names a client library,
  a framework, or Pydantic is an adapter, so it is outside `shop-core`.
- **Stay shallow.** Add a subpackage only when its modules form a group of their own.
- **Mark internals.** A module or name that other packages must not import starts with `_`.

## Public API

Every `__init__.py` that exports anything lists it in `__all__`, using absolute imports. Names not listed are
internal.

```python
"""The shop's domain: users, their values, and the errors they raise."""

from shop_core.domain.errors import ShopError
from shop_core.domain.user import User
from shop_core.domain.values import EmailAddress

__all__ = ["EmailAddress", "ShopError", "User"]
```

- Consumers may import from the package, `from shop_core.domain import User`. That lets files move without breaking
  callers.
- Ruff reports an import in `__init__.py` that is missing from `__all__` (`F401`).
- Keep `__init__.py` to imports and `__all__`. Work done at import time slows every command and makes import order
  matter. It re-exports only from its own layer or a lower one.
- Never write `__version__ = "..."`. The version comes from the Git tag.
- A member's top-level `__init__.py` exports only what other packages need.

## Names and imports

- Modules are `snake_case`, spelled out: `user_repository.py`, not `usr_repo.py`.
- A use case module is named for the action and holds its request and its class: `create_user.py` holds
  `CreateUserRequest` and `CreateUser`.
- Absolute imports everywhere, including `__init__.py`. Ruff enforces it with `TID252`.

## Where things go

| Thing | Place |
| ----- | ----- |
| Entity, value object, domain event | `shop_core/domain/`, one module per concept |
| Error the project raises on purpose | `shop_core/domain/errors.py` |
| Port (a `Protocol` the core needs) | `shop_core/domain/ports.py` |
| Use case and its request | `shop_core/use_cases/<action>.py` |
| Port implementation, storage model, mapper | the capability package that owns the dependency |
| HTTP controller, request and response models | `shop_server` |
| Command-line parsing, output, and the server client | `shop_cli` |
| Settings, connector factories, composition root | `shop_server` |
| Console command | `[project.scripts]` of the package it starts |
| Packaged data files | `data/` inside the import package that reads them |
| In-memory port implementations, test helpers | a member's `tests/support/` |
| Shared fixtures | a `conftest.py` in the closest directory that covers their users |
| Test data files | the member's `tests/data/` |
| Type marker | `src/<import name>/py.typed` in each typed package |
| Decisions, architecture chapters, interface registrations | `knowledge/` |

## Not decided

Say a point is open when a change touches it. Do not settle it in passing; a change to the package scheme is a
decision to record.

- How `shop-server` and a capability package divide into modules. Names such as `shop_server/connectors.py` in other
  skills are placeholders.
- How a capability is discovered and loaded: entry points, explicit wiring in the composition root, or both.
- Where code shared by two sources of one vendor lives, and which package the MCP server goes in.
- Splitting the core into packages for DDD-specific roles.
- Where in-memory implementations live. They are kept with the tests for now.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when deciding what a layer
  or package may hold or import, writing a port or an adapter, or fixing a broken import contract.
- `python-testing` (`.claude/skills/python-testing/`): load when writing tests, fixtures, or the pytest settings.
- `python-uv` (`.claude/skills/python-uv/`): load when syncing the workspace or declaring a dependency.
- `python-packaging` (`.claude/skills/python-packaging/`): load when writing package metadata, entry points, or
  versions.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether to split a class or
  add an abstraction.

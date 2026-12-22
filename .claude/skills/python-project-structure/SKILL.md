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

Targets Python 3.14. This skill owns the directory tree. Other skills state only how they differ from it.

## The tree

```text
demo/
├── pyproject.toml
├── uv.lock
├── .python-version
├── README.md
├── src/
│   └── demo/
│       ├── __init__.py        # public API and __all__
│       ├── __main__.py        # python -m demo, calls cli.main()
│       ├── py.typed
│       ├── cli.py
│       ├── ingest/            # one sub-package per sub-domain
│       │   ├── __init__.py
│       │   ├── models.py
│       │   ├── service.py
│       │   └── store.py
│       ├── retrieval/
│       │   └── ...
│       └── shared/            # only what two or more sub-domains use
│           └── ...
└── tests/
    ├── conftest.py
    ├── test_cli.py
    └── ingest/
        └── test_service.py
```

- **`src/` layout, always.** The package is importable only once installed, so tests run against what users get, not
  against the working directory. `uv sync` installs it in editable mode.
- **Tests live in `tests/` beside `src/`**, never next to the modules. Mirror the package path:
  `src/demo/ingest/service.py` is tested by `tests/ingest/test_service.py`. Tests import the package by its absolute
  name, as a user would.
- **One import package per distribution**, named like the project with `_` for `-`.

## Module boundaries

- **One concept per file.** Split a file when it handles unrelated responsibilities, when its classes change for
  different reasons, or when it passes roughly 300 to 500 lines. Name the parts for what they hold: `models.py`,
  `service.py`, `store.py`, not `utils.py` or `helpers.py`.
- **Stay shallow.** Add a sub-package only for a real sub-domain. A path such as
  `demo/core/internal/services/impl/` is a defect.
- **Group by sub-domain once there is more than one.** Each sub-package then holds its own models, logic, and
  storage, as in the tree above. A package with a single domain groups by layer instead: `api/`, `services/`,
  `repositories/`, `models/`. Pick one scheme for the whole package.
- **Dependencies point one way.** A layer imports only the layers below it. A sub-domain may import `shared`;
  `shared` imports no sub-domain. Entry points such as `cli.py` import sub-domains, never the reverse.
- **Mark internals.** A module or name that other packages must not import starts with `_`.

## Public API

Every `__init__.py` that exports anything lists it in `__all__`, using absolute imports. Names not listed are
internal.

```python
"""Ingest documents into the local index."""

from demo.ingest.models import Document
from demo.ingest.service import IngestService

__all__ = ["Document", "IngestService"]
```

- Consumers import from the package, `from demo.ingest import IngestService`, not from the module behind it. That
  lets files move without breaking callers.
- Ruff reports an import in `__init__.py` that is missing from `__all__` (`F401`), so the list cannot drift.
- Keep `__init__.py` to imports and `__all__`. Work done at import time slows every command and makes import order
  matter.
- Never write `__version__ = "..."`. The version comes from the Git tag; `python-packaging` shows how to read it.
- The top-level `demo/__init__.py` exports only what outside users need, not every sub-package's API.

## Names and imports

- Files and packages are `snake_case`, spelled out: `user_repository.py`, not `usr_repo.py`.
- A file that holds one class is named for it: `IngestService` in `ingest_service.py`, or in `service.py` when the
  `ingest/` sub-package already says the rest.
- Absolute imports everywhere, including `__init__.py`: `from demo.ingest.models import Document`, never
  `from .models import Document`. Ruff enforces it with `TID252`, as `python-code-style` configures.

## Where things go

| Thing | Place |
| ----- | ----- |
| Console command | `src/demo/cli.py`, registered in `[project.scripts]` |
| Packaged data files | `src/demo/<sub-package>/data/` |
| Shared test fixtures | `tests/conftest.py`, or a `conftest.py` in the test sub-directory that uses them |
| Type marker for a typed package | `src/demo/py.typed` |
| Decisions and architecture | `knowledge/` |

Describe the layout in the README when it is not obvious from the tree. A change to the scheme itself (sub-domains or
layers, a new top-level package) is a decision to record.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-packaging` (`.claude/skills/python-packaging/`): load when writing `pyproject.toml` metadata, entry points,
  or the version.
- `python-design-patterns` (`.claude/skills/python-design-patterns/`): load when deciding whether to split a class or
  add an abstraction.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when the layout must follow
  Clean or Hexagonal Architecture.

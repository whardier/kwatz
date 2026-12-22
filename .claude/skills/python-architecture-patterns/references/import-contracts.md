# Import contracts

import-linter 2 checks the layer rules as contracts in `pyproject.toml`. The tool may be replaced later; these
three contracts are what any replacement has to enforce. The package is `shop`, and the subpackage names under
`adapters/` are placeholders: how it divides is not decided.

## The contracts

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true

[[tool.importlinter.contracts]]
name = "Layers point inward"
type = "layers"
layers = ["infrastructure", "adapters", "use_cases", "domain"]
containers = ["shop"]

[[tool.importlinter.contracts]]
name = "The core names no outside library"
type = "forbidden"
source_modules = ["shop.domain", "shop.use_cases"]
forbidden_modules = ["fastapi", "starlette", "pydantic", "pydantic_settings", "sqlalchemy", "httpx"]

[[tool.importlinter.contracts]]
name = "Driving adapters do not import each other"
type = "independence"
modules = ["shop.adapters.cli", "shop.adapters.http", "shop.adapters.mcp"]
```

- **`layers`** lists the highest layer first. Each may import only the ones below it. `containers` names the
  package the layer names are relative to.
- **`forbidden`** needs `include_external_packages = true`; without it the run stops with a configuration error.
  Name root packages only: `pydantic.fields` is rejected as "subpackages of external packages are not valid". A
  listed library that is not installed is fine. The list grows in the same change that adopts a library the core
  must not see. An import that reaches a forbidden library through another module of the core is reported too,
  with the chain.
- **`independence`** fails with `Module 'shop.adapters.mcp' does not exist` when it names a subpackage that is not
  there yet. Add a module to it when the subpackage is created.
- **Do not set `exclude_type_checking_imports`.** It is off by default, and it has to stay off: an import under
  `if TYPE_CHECKING:` counts as a dependency here. A core module that needs an adapter's type for an annotation
  needs a port instead.
- A module directly under `shop/` that is in no layer, such as `__main__.py`, is not checked by `layers`.

## Running

```bash
uv run lint-imports
```

It reads `[tool.importlinter]` from `pyproject.toml` in the current directory, prints each contract as `KEPT` or
`BROKEN`, and exits 1 when one is broken. A broken contract names the import and its line:

```text
shop.use_cases is not allowed to import shop.adapters:
- shop.use_cases.create_user -> shop.adapters.persistence.models (l.38)
```

- It runs as a commit hook and in CI through `uv run --no-sync lint-imports`. `python-code-style` owns the hook
  file and the CI gate.
- It writes a cache to `.import_linter_cache/`. Keep that directory out of Git.
- `--contract <id>` limits a run to one contract. It matches a contract's `id` key, not its `name`, so add
  `id = "layers"` to a contract before using it.

## Fixing a broken contract

- **The core imports an adapter or `infrastructure`.** State what the core needs as a port in `domain/ports.py`.
  The adapter implements it, and the composition root passes it in.
- **The core imports an outside library.** Move the call behind a port. If the library is pure, does no I/O, and a
  port would add only indirection, it may stay in `domain`: leave it off the forbidden list and say why in a
  comment beside the list.
- **An adapter imports `infrastructure`.** It is reaching for settings or a connector. Take the value or the
  client as a constructor argument.
- **One driving adapter imports another.** Move what they share into a use case, or into a module of `adapters/`
  that neither owns.
- **`ignore_imports`** silences one import by name. Treat adding one as a decision to record, not a fix.

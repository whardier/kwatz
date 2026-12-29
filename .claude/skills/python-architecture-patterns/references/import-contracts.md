# Import contracts

import-linter 2 checks the layer rules as contracts in the virtual root's `pyproject.toml`. The tool may be replaced
later; these contracts are what any replacement has to enforce.

## The contracts

```toml
[tool.importlinter]
root_packages = ["shop_core", "shop_storage_sql", "shop_catalog_http", "shop_server", "shop_cli"]
include_external_packages = true

[[tool.importlinter.contracts]]
id = "packages"
name = "Packages depend inward and siblings stay independent"
type = "layers"
layers = ["shop_server | shop_cli", "shop_storage_sql | shop_catalog_http", "shop_core"]

[[tool.importlinter.contracts]]
id = "cli-is-a-client"
name = "The CLI is a client of the server"
type = "forbidden"
source_modules = ["shop_cli"]
forbidden_modules = ["shop_storage_sql", "shop_catalog_http"]

[[tool.importlinter.contracts]]
id = "core-layers"
name = "Use cases depend on the domain, never the reverse"
type = "layers"
containers = ["shop_core"]
layers = ["use_cases", "domain"]

[[tool.importlinter.contracts]]
id = "core-no-outside-libraries"
name = "The core names no outside library"
type = "forbidden"
source_modules = ["shop_core"]
forbidden_modules = ["aiohttp", "fastapi", "starlette", "pydantic", "pydantic_settings", "sqlalchemy"]
```

- **`root_packages` lists every member.** A package left out is not checked at all, and nothing reports it. A new
  capability also goes into the middle layer and `cli-is-a-client`.
- **`layers`** lists the highest first; each may import only those below it. `|` puts packages on one level that may
  not import each other (`:` would let them). `containers` names the package the layer names are relative to.
- **`forbidden`** on outside libraries needs `include_external_packages = true`; without it the run stops with a
  configuration error. Name top-level packages only: `pydantic.fields` is rejected. A listed library that is not
  installed is fine. The list grows in the change that adopts a library the core must not see.
- **Do not set `exclude_type_checking_imports`.** An import under `if TYPE_CHECKING:` counts here. A core module
  that needs an adapter's type for an annotation needs a port instead.

What these do not catch:

- A dynamic import (`importlib.import_module("shop_server")`).
- Controllers and the composition root share `shop-server`, so no contract stops a controller naming a concrete
  adapter. Review keeps that rule. Once the driving adapters have subpackages, add an `independence` contract for
  them; it fails on a module that does not exist yet, so add each as it is created.
- A member that imports another, or a library, without declaring it. Every member is installed into one
  environment, so it runs. Run deptry over each member's `src/` (`python-uv`).

## Running

```bash
uv run lint-imports
```

It reads `[tool.importlinter]` from `pyproject.toml` in the current directory, so run it at the root. It prints each
contract as `KEPT` or `BROKEN`, exits 1 when one is broken, and names the import and its line. It runs as a commit
hook (`python-code-style` owns the hook file). Keep `.import_linter_cache/` out of Git. `--contract <id>` limits a
run to one contract and matches `id`, not `name`.

## Fixing a broken contract

- **The core imports another package.** State what the core needs as a port in `domain/ports.py`. An adapter
  implements it, and the composition root passes it in.
- **The core imports an outside library.** Move the call behind a port. If the library is pure, does no I/O, and a
  port would add only indirection, it may stay in `domain`: leave it off the forbidden list and say why in a
  comment beside the list.
- **A capability imports `shop_server`.** It is reaching for settings or a connector. Take the value or the client
  as a constructor argument.
- **One capability imports another.** Move what they share into the core, behind a port if it does I/O.
- **The CLI imports a capability.** Call the server instead.
- **`ignore_imports`** silences one import by name. Treat adding one as a decision to record, not a fix.

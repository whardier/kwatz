---
name: python-packaging
description: >
  Load when writing `[build-system]` or `[project]` metadata, adding a CLI or plugin entry point, shipping data files,
  setting the version, building a wheel and sdist, or publishing a package. Covers Hatchling with hatch-vcs,
  `uv build`, and `uv publish`. Not for dependencies and lockfiles (python-uv) or directory layout
  (python-project-structure).
sources:
  - path: .reference/skills.sh/.agents/skills/python-packaging
    date: 2026-12-22
    hash: 4e9803c12a046de6aebda1ce337779affb69fb9cc9233fee8c944c3659ae2b0a
  - path: .reference/skills.sh/.agents/skills/python-packaging
    date: 2026-12-29
    hash: 4e9803c12a046de6aebda1ce337779affb69fb9cc9233fee8c944c3659ae2b0a
---

# Python packaging

Targets Hatchling 1 with hatch-vcs 0.5 and setuptools-scm 10, uv 0.14, and Python 3.14. Each workspace member is its
own distribution, configured in its own `pyproject.toml` and versioned on its own; examples call the project `shop`.
Members are built and published with uv: Hatchling and `uv publish`, not the stale setuptools, `setup.py`,
`MANIFEST.in`, or twine.

## pyproject.toml

A member, `packages/shop-cli/pyproject.toml`:

```toml
[build-system]
requires = ["hatchling~=1.0", "hatch-vcs~=0.5.0", "setuptools-scm~=10.0"]
build-backend = "hatchling.build"

[project]
name = "shop-cli"
dynamic = ["version"]
description = "One sentence that says what the package does."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
license-files = ["LICENSE"]
authors = [{ name = "Ada Example", email = "ada@example.com" }]
keywords = ["example"]
classifiers = ["Programming Language :: Python :: 3.14", "Typing :: Typed"]
dependencies = ["shop-core~=0.1", "click~=<major>.<minor>"]

[project.urls]
Repository = "https://example.com/shop.git"

[project.scripts]
shop = "shop_cli.main:main"

[tool.hatch.version]
source = "vcs"
tag-pattern = "^shop-cli/v(?P<version>.+)$"

[tool.hatch.version.raw-options]
root = "../.."
scm = { git = { describe_command = ["git", "describe", "--dirty", "--tags", "--long", "--abbrev=40", "--match", "shop-cli/v[0-9]*"] } }

[tool.hatch.build.targets.sdist]
include = ["/src", "/tests", "/README.md", "/LICENSE"]

[tool.uv.sources]
shop-core = { workspace = true }
```

- `license` is an SPDX expression string. The `{ text = "..." }` table form is deprecated.
- `readme` and `license-files` resolve inside the member's directory. A `LICENSE` only at the repository root is
  left out of the wheel without an error, so keep a copy in each member that is published.
- Do not put an upper bound on `requires-python`.
- Declare a dependency with a compatible-release specifier, never `==`: `~=2.14` means `>=2.14,<3`, and `~=0.5.0`
  means `>=0.5.0,<0.6`, the form for a package below 1.0. `uv.lock` pins exact versions; it is not published.
- Development tools go in `[dependency-groups]`, which `python-uv` owns, not in a `dev` extra.
- The README and changelog shapes belong to `documentation-and-adrs`.

## Version

Each member takes its version from its own tags, `<package>/v<version>`: `shop-core/v0.1.0` builds `shop-core`
0.1.0, and a commit after it, or a dirty tree, builds a development version such as `0.1.1.dev1+g<hash>`. Versions
follow Semantic Versioning.

- The package name appears in `name`, `tag-pattern`, and `--match`. All three must agree, or the member takes
  another package's version.
- `root = "../.."` points at the repository. `--match` keeps `git describe` from picking another member's tag.
- setuptools-scm 10 deprecates the `tag_regex` setting that `tag-pattern` becomes, and warns. Its replacement,
  `tag`, is not accepted through hatch-vcs 0.5.
- A member with no tag yet is `0.1.devN`, which is outside `~=0.1`: a built package that needs it installs only
  once it is tagged.
- Do not set `fallback-version`; it hides a broken checkout.
- Never write `version = "..."` in `pyproject.toml` or `__version__ = "..."` in code. Read it at run time with
  `importlib.metadata.version("shop-cli")`.
- `uv version` and `uv version --bump` fail on a dynamic version. Release by tagging.
- A build with no Git metadata fails. A container build sets it as `python-uv` describes. CI checkouts need tags:
  `fetch-depth: 0`.
- `python-uv` shows the `cache-keys` setting that rebuilds an editable install when the tag changes.

## Entry points

`[project.scripts]` maps a command name to `module:callable`. The installer generates the executable, calls the
callable with no arguments, and uses its return value as the exit status.

```python
"""Command-line entry point."""

from importlib.metadata import version

import click


@click.group()
@click.version_option(version("shop-cli"), prog_name="shop")
def main() -> None:
    """Shop command-line tool."""
```

- No Click version is set for this project. Check the Click documentation for the version `uv.lock` resolved. With
  `argparse`, `main()` has the same shape: parse `sys.argv`, return an `int`.
- Run it with `uv run shop --help`. Add `src/shop_cli/__main__.py` that calls `main()` to support
  `python -m shop_cli`.
- `[project.gui-scripts]` differs only on Windows, where it starts without a console.
- `[project.entry-points."<group>"]` registers plugins. The host loads them with
  `importlib.metadata.entry_points(group="shop.plugins")` and `entry_point.load()`. Whether this project discovers
  capabilities that way, by wiring in `shop-server`, or both is not decided.

## Data files

Hatchling ships every file inside the package directory that Git does not ignore, so `src/shop_cli/data/greeting.txt`
and
`src/shop_cli/py.typed` need no configuration. Add an empty `py.typed` when the package is typed.

```python
from importlib.resources import files

template = files("shop_cli").joinpath("data/greeting.txt").read_text(encoding="utf-8")
```

Never build a path from `__file__`. The sdist includes every file Git does not ignore unless
`[tool.hatch.build.targets.sdist]` narrows it, as above.

## Build and check

```bash
uv build --package shop-cli --no-sources   # or --all-packages
unzip -l dist/*.whl
uv build --package shop-core --no-sources
uv run --isolated --no-project --python 3.14 --find-links dist --with dist/shop_cli-*.whl -- shop --version
```

- `uv build` writes an sdist and a wheel to `dist/` at the repository root. `--no-sources` proves the member builds
  without `[tool.uv.sources]`, as it will for users.
- A member that depends on another installs from the built files only when they are there too (`--find-links`) or
  already published, at a version inside its range.
- A pure-Python wheel is `py3-none-any` and serves `linux/amd64` and `linux/arm64` alike. Compiled extensions are out
  of scope here.
- Read the wheel listing: the package, `py.typed`, data files, `entry_points.txt`, and the license must be there, and
  tests must not.

## Publish

Whether and where the members are published is not decided; ask before adding a release step. The shape, for PyPI
trusted publishing from CI, which needs no stored token: register the repository, workflow file, and environment
name as a trusted publisher for each project first.

```yaml
name: release
on:
  push:
    tags: ["*/v[0-9]+.[0-9]+.[0-9]+"] # "*" does not match "/"
jobs:
  publish:
    runs-on: ubuntu-latest
    environment:
      name: pypi
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: actions/checkout@<sha> # full commit SHA, with the release in this comment
        with:
          fetch-depth: 0
      - uses: astral-sh/setup-uv@<sha>
        with:
          version: "0.14.0"
      - run: |
          package="${GITHUB_REF_NAME%/v*}" # shop-core/v1.2.3 gives shop-core
          uv build --package "$package" --no-sources
          uv run --isolated --no-project --python 3.14 --with dist/*.whl -- python -c "import ${package//-/_}"
      - run: uv publish
```

To rehearse on TestPyPI, or to publish to a private index, declare the index and name it:

```toml
[[tool.uv.index]]
name = "testpypi"
url = "https://test.pypi.org/simple/"
publish-url = "https://test.pypi.org/legacy/"
explicit = true
```

```bash
uv publish --index testpypi
```

- Outside trusted publishing, pass the token as `UV_PUBLISH_TOKEN` from the secret store. Never write it to a file
  or the command line.
- After a partial upload, rerun with `--check-url <index URL>` to skip files already there.
- `explicit = true` keeps the index from being used for installs. Do not mix a private index with PyPI in a way that
  lets either satisfy any name; `python-uv` covers that.

Release a member after the members it needs, so its ranges resolve for users.

## Release checklist

1. The checks pass on the commit to release, and the tree is clean.
2. The changelog has the release's entry.
3. Build the member with `--no-sources`, then inspect and run the wheel as above.
4. Rehearse on TestPyPI when the metadata changed.
5. Tag `<package>/vX.Y.Z` and push the tag.
6. Install the published version in a clean environment and run it.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-uv` (`.claude/skills/python-uv/`): load when adding dependencies, locking, syncing the workspace, or writing
  the container image.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where modules and tests
  go under `src/`.
- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when writing the README or the changelog.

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
---

# Python packaging

Targets Hatchling 1 with hatch-vcs 0.5, uv 0.14, and Python 3.14. Everything is configured in `pyproject.toml` and
built and published with uv: Hatchling and `uv publish`, not the stale setuptools, `setup.py`, `MANIFEST.in`, or
twine.

## pyproject.toml

```toml
[build-system]
requires = ["hatchling>=1,<2", "hatch-vcs>=0.5,<0.6"]
build-backend = "hatchling.build"

[project]
name = "demo"
dynamic = ["version"]
description = "One sentence that says what the package does."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
license-files = ["LICENSE"]
authors = [{ name = "Ada Example", email = "ada@example.com" }]
keywords = ["example"]
classifiers = ["Programming Language :: Python :: 3.14", "Typing :: Typed"]
dependencies = ["click"]

[project.urls]
Homepage = "https://example.com/demo"
Repository = "https://example.com/demo.git"
Issues = "https://example.com/demo/issues"
Changelog = "https://example.com/demo/blob/main/CHANGELOG.md"

[project.scripts]
demo = "demo.cli:main"

[project.entry-points."demo.plugins"]
builtin = "demo.plugins:builtin"

[tool.hatch.version]
source = "vcs"

[tool.hatch.build.targets.sdist]
include = ["/src", "/tests", "/README.md", "/LICENSE"]

[tool.hatch.build.targets.wheel]
packages = ["src/demo"]
```

- `license` is an SPDX expression string. The `{ text = "..." }` table form is deprecated.
- Do not put an upper bound on `requires-python`.
- In a library, give a dependency the loosest range that is true: a lower bound when an API requires one, a ceiling
  only for a known break, never `==`. `~=1.4.2` means `>=1.4.2,<1.5`. `uv.lock` pins exact versions for development;
  it is not published.
- Development tools go in `[dependency-groups]`, which `python-uv` owns, not in a `dev` extra.
- The README and changelog shapes belong to `documentation-and-adrs`.

## Version

The version comes from the Git tag. Tag `v1.2.3` builds `1.2.3`; a commit after it, or a dirty tree, builds a
development version such as `1.2.4.dev1+g<hash>`. Tags follow Semantic Versioning.

- Never write `version = "..."` in `pyproject.toml` or `__version__ = "..."` in code. Read it at run time with
  `importlib.metadata.version("demo")`.
- `uv version` and `uv version --bump` fail on a dynamic version. Release by tagging.
- A build with no Git metadata fails: a container build context without `.git`, or a source archive. Set
  `SETUPTOOLS_SCM_PRETEND_VERSION=<version>` for that build. CI checkouts need tags: `fetch-depth: 0`.
- An editable install keeps the version from its last build. `python-uv` shows the `cache-keys` setting that
  rebuilds it when the tag changes.

## Entry points

`[project.scripts]` maps a command name to `module:callable`. The installer generates the executable, calls the
callable with no arguments, and uses its return value as the exit status.

```python
"""Command-line entry point."""

from importlib.metadata import version

import click

from demo.core import greet


@click.group()
@click.version_option(version("demo"), prog_name="demo")
def main() -> None:
    """Demo command-line tool."""


@main.command()
@click.argument("name")
def hello(name: str) -> None:
    """Greet NAME."""
    click.echo(greet(name))
```

- No Click version is set for this project. Check the Click documentation for the version `uv.lock` resolved. With
  `argparse`, `main()` has the same shape: parse `sys.argv`, return an `int`.
- Run it with `uv run demo hello Ada`. Add `src/demo/__main__.py` that calls `main()` to support `python -m demo`.
- `[project.gui-scripts]` differs only on Windows, where it starts without a console.
- `[project.entry-points."<group>"]` registers plugins. The host loads them with
  `importlib.metadata.entry_points(group="demo.plugins")` and `entry_point.load()`.

## Data files

Hatchling ships every file inside the package directory that Git does not ignore, so `src/demo/data/greeting.txt` and
`src/demo/py.typed` need no configuration. Add an empty `py.typed` when the package is typed.

```python
from importlib.resources import files

template = files("demo").joinpath("data/greeting.txt").read_text(encoding="utf-8")
```

Never build a path from `__file__`. The sdist includes every file Git does not ignore unless
`[tool.hatch.build.targets.sdist]` narrows it, as above.

## Build and check

```bash
uv build --no-sources
unzip -l dist/*.whl
uv run --isolated --no-project --python 3.14 --with dist/*.whl -- demo --version
```

- `uv build` writes `dist/<name>-<version>.tar.gz` and `dist/<name>-<version>-py3-none-any.whl`. `--no-sources`
  proves the package builds without `[tool.uv.sources]`, as it will for users.
- A pure-Python wheel is `py3-none-any` and serves `linux/amd64` and `linux/arm64` alike. Compiled extensions are out
  of scope here.
- In a workspace, `uv build --package <name>` or `--all-packages`.
- Read the wheel listing: the package, `py.typed`, data files, `entry_points.txt`, and the license must be there, and
  tests must not.

## Publish

Publish from CI with PyPI trusted publishing, which needs no stored token. Register the repository, workflow file,
and environment name as a trusted publisher on PyPI first.

```yaml
name: release
on:
  push:
    tags: ["v[0-9]+.[0-9]+.[0-9]+"]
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
      - run: uv build --no-sources
      - run: uv run --isolated --no-project --python 3.14 --with dist/*.whl -- demo --version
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

## Release checklist

1. Tests, `ruff check`, and `ty check` pass on the commit to release, and the tree is clean.
2. The changelog has the release's entry.
3. `uv build --no-sources`, then inspect and run the wheel as above.
4. Rehearse on TestPyPI when the metadata changed.
5. Tag `vX.Y.Z` and push the tag. CI publishes.
6. Install the published version in a clean environment and run the command.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-uv` (`.claude/skills/python-uv/`): load when adding dependencies, locking, defining a workspace, or writing
  the container image.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where modules and tests
  go under `src/`.
- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when writing the README or the changelog.

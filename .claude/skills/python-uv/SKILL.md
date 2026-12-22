---
name: python-uv
description: >
  Load when creating or syncing a Python environment, adding, removing, or upgrading a dependency, locking, installing
  a Python version, running `uv run`, or writing the Python container image. Covers uv commands, version ranges, the
  release cooldown, workspaces, CI setup, and the Dockerfile. Not for build metadata or publishing
  (python-packaging).
sources:
  - path: .reference/skills.sh/.agents/skills/uv-package-manager
    date: 2026-12-22
    hash: adecd8faec01ee261801680942c6a97159d73c3ae9f355568cf9426edc61c1c3
---

# Python environments and dependencies with uv

Targets uv 0.14 and Python 3.14. Use uv's project commands only: no `pip install`, no `requirements.txt` workflow, no
`uv pip`, and no activating `.venv`, because `uv run` uses it directly. Confirm an unfamiliar flag with
`uv <command> --help` before relying on it.

## Commands

| Task | Command |
| ---- | ------- |
| New project | `uv init --package --build-backend hatch --python 3.14 <name>` |
| Install what the lockfile says | `uv sync` (`--locked` fails if `uv.lock` is stale; `--frozen` skips the check) |
| Run in the environment | `uv run pytest`, `uv run python -m <module>`, `uv run --with <package> <command>` |
| Add a runtime dependency | `uv add "<package>~=<major>.<minor>"` |
| Add a development dependency | `uv add --dev "pytest~=9.0"`, `uv add --group docs "<package>~=<major>.<minor>"` |
| Add to an extra | `uv add --optional postgres <package>` |
| Add from Git or a path | `uv add git+https://github.com/org/repo --tag v1.2.0`, `uv add --editable ../lib` |
| Remove | `uv remove httpx`, `uv remove --dev pytest` |
| Upgrade | `uv lock --upgrade-package httpx`, or `uv lock --upgrade` for everything, then `uv sync` |
| Inspect | `uv tree`, `uv tree --outdated`, `uv lock --check` |
| Python versions | `uv python install 3.14`, `uv python pin 3.14`, `uv python list` |
| Cache | `uv cache dir`, `uv cache clean`, `uv cache prune` |

- `uv init --package` writes `pyproject.toml`, `.python-version`, `.gitignore`, `README.md`, and
  `src/<name>/__init__.py`. It also writes `version = "0.1.0"`; replace that with the Git-tag version as
  `python-packaging` describes.
- Commit `pyproject.toml`, `uv.lock`, and `.python-version` together. Never commit `.venv`.
- `uv run` and `uv add` lock and sync first. `uv lock` only writes `uv.lock`; it never installs.
- Every dependency is declared with a compatible-release specifier. `~=2.14` means `>=2.14,<3`; below 1.0 the minor
  is the breaking unit, so write three parts: `~=0.17.0` means `>=0.17.0,<0.18`. `uv add <package>` alone writes only
  a lower bound, and `--bounds` has no `~=` choice, so pass the specifier.
- `--offline` works on any command and uses only the cache: `uv sync --locked --offline`.
- A resolution failure prints the conflicting requirements. Fix the constraint in `pyproject.toml`; do not delete
  `uv.lock` to get past it.

Corrections to forms a model may recall:

- Development dependencies go in `[dependency-groups]`, not the stale `[tool.uv] dev-dependencies`.
- `uv lock --no-install`, `uv pip freeze --require-hashes`, and `uv add --path` do not exist.
- For a consumer that cannot read `uv.lock`, such as a scanner, export it:
  `uv export --locked --no-dev --no-emit-project --format pylock.toml -o pylock.toml`. The other formats are
  `requirements.txt` and `cyclonedx1.5`. Hashes are included unless `--no-hashes` is passed. Never edit or install
  from an export by hand.

## pyproject.toml

```toml
[project]
requires-python = ">=3.14"
dependencies = ["httpx~=<major>.<minor>"]

[project.optional-dependencies]
postgres = ["psycopg~=<major>.<minor>"]

[dependency-groups]
dev = ["prek~=0.6.0", "pytest~=9.0", "ruff~=0.17.0", "ty~=1.0"]

[tool.uv]
required-version = "~=0.14.0"
exclude-newer = "3 days"
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]

[tool.uv.sources]
shared-lib = { git = "https://github.com/org/shared-lib", tag = "v1.2.0" }
```

- A dependency group is local and never published. An extra is published metadata that users install. Tools go in
  groups.
- The `dev` group syncs by default. Other groups need `--group <name>` or `--all-groups`; `--no-dev` leaves `dev` out.
- `cache-keys` makes uv rebuild the project when the commit or tag changes, which the Git-tag version needs. Setting
  it replaces the defaults, so keep the `pyproject.toml` entry.
- `exclude-newer = "3 days"` is the release cooldown: the resolver ignores anything published in the last three days,
  so a release that is pulled or found malicious soon after publication never reaches `uv.lock`. A security fix
  published inside the window cannot be locked until the cooldown is lifted for that package:
  `exclude-newer-package = { <package> = false }`. Use the same form for a package from an index the project
  controls. Remove a temporary exemption once the window has passed.
- Libraries show a placeholder version on purpose: the project has set no library targets. Use the current minor
  when adding one, and check the documentation for the version `uv.lock` resolved.

## Workspaces

```toml
[tool.uv.workspace]
members = ["packages/*"]

[tool.uv.sources]
core = { workspace = true }
```

One `uv.lock` and one `requires-python` (the intersection) cover every member. `uv sync` and `uv run` act on the root;
use `--package <name>` for one member or `--all-packages` for all. Members that need conflicting dependencies or their
own environments are not a workspace: use `{ path = "packages/core" }` sources instead.

## Private index

```toml
[[tool.uv.index]]
name = "internal"
url = "https://pypi.internal.example/simple"
explicit = true

[tool.uv.sources]
internal-lib = { index = "internal" }
```

`explicit = true` means only packages pinned to the index come from it. uv stops at the first index that has a
package, which blocks dependency confusion; never set `--index-strategy unsafe-best-match` or `unsafe-first-match`.
Credentials come from `UV_INDEX_INTERNAL_USERNAME` and `UV_INDEX_INTERNAL_PASSWORD` (the index name in uppercase),
never from a URL in a committed file.

## Container image

Both base images publish `linux/amd64` and `linux/arm64` under one manifest list. Pin that digest, which
`docker buildx imagetools inspect python:3.14-slim` prints.

```dockerfile
# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.14@sha256:<digest> AS uv

FROM python:3.14-slim@sha256:<digest> AS build
COPY --from=uv /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_NO_DEV=1 UV_PYTHON_DOWNLOADS=0
WORKDIR /app
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project
COPY . /app
ARG VERSION
RUN --mount=type=cache,target=/root/.cache/uv \
    SETUPTOOLS_SCM_PRETEND_VERSION=${VERSION} uv sync --locked --no-editable

FROM python:3.14-slim@sha256:<digest>
RUN useradd --system --no-create-home app
COPY --from=build /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"
USER app
ENTRYPOINT ["<console-script>"]
```

```bash
docker buildx build --platform linux/amd64,linux/arm64 --build-arg VERSION=<version> -t <image> .
```

- Dependencies install in their own layer, so a source change does not reinstall them.
- `.dockerignore` lists `.venv`, `.git`, and `dist`. With no Git metadata in the build context, the Git-tag version
  cannot be computed, so the build passes it as `VERSION`. The `SETUPTOOLS_SCM_PRETEND_VERSION_FOR_<DIST>` form does
  not work with hatch-vcs.
- `--no-editable` installs the project into `.venv`, so the final stage needs neither the source nor uv. Both stages
  use the same base image and path, which keeps the interpreter path inside `.venv` valid.
- Before adding a dependency, confirm it ships a `linux/arm64` wheel or builds from source there.
- Images are published to the GitHub container registry (`ghcr.io`). The image name, its visibility, its tags, and
  the base image are not decided: ask before writing a publish step, and treat `python:3.14-slim` as a placeholder.

## Continuous integration

```yaml
steps:
  - uses: actions/checkout@<sha> # full commit SHA, with the release in this comment
    with:
      fetch-depth: 0 # the Git-tag version needs history and tags
  - uses: astral-sh/setup-uv@<sha>
    with:
      version: "0.14.0"
      enable-cache: true
  - run: uv sync --locked
  - run: uv run --no-sync prek run --all-files
  - run: uv run --no-sync ty check src scripts
  - run: uv run --no-sync pytest --hypothesis-profile=ci
```

- CI runs the hooks, not each tool on its own. `python-code-style` owns `prek.toml` and the gate, including the local
  `uv-lock` hook that keeps `uv.lock` current; do not add the published `uv-pre-commit` hooks.
- uv installs the Python that `.python-version` names during `uv sync`. It names the minor, so CI gets the latest
  patch instead of whatever a runner cached.
- In an editor, select `.venv/bin/python` as the interpreter and install the Ruff and ty extensions.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-packaging` (`.claude/skills/python-packaging/`): load when writing `[build-system]` or `[project]` metadata,
  setting the version, building, or publishing.
- `python-project-structure` (`.claude/skills/python-project-structure/`): load when deciding where modules and tests
  go.
- `python-code-style` (`.claude/skills/python-code-style/`): load when configuring Ruff, the prek hooks, or the CI
  gate.

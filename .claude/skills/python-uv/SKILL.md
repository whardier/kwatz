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
  - path: .reference/skills.sh/.agents/skills/uv-package-manager
    date: 2026-12-29
    hash: adecd8faec01ee261801680942c6a97159d73c3ae9f355568cf9426edc61c1c3
---

# Python environments and dependencies with uv

Targets uv 0.14 and Python 3.14. Use uv's project commands only: no `pip install`, no `requirements.txt` workflow, no
`uv pip`, and no activating `.venv`, because `uv run` uses it directly. Confirm an unfamiliar flag with
`uv <command> --help` before relying on it. The repository is one workspace with a virtual root (Workspace,
below); examples call the project `shop`.

## Commands

| Task | Command |
| ---- | ------- |
| New member | `uv init --package --build-backend hatch --python 3.14 packages/<name>` |
| Install what the lockfile says | `uv sync` (`--locked` fails if `uv.lock` is stale; `--frozen` skips the check) |
| Run in the environment | `uv run pytest`, `uv run python -m <module>`, `uv run --with <package> <command>` |
| Add a runtime dependency | `uv add --package <member> "<package>~=<major>.<minor>"` |
| Add a development dependency | `uv add --dev "pytest~=9.0"`, `uv add --group docs "<package>~=<major>.<minor>"` |
| Add to an extra | `uv add --package <member> --optional postgres <package>` |
| Add from Git or a path | `uv add --package <member> git+https://github.com/org/repo --tag v1.2.0` |
| Remove | `uv remove --package <member> aiohttp`, `uv remove --dev pytest` |
| Upgrade | `uv lock --upgrade-package aiohttp`, or `uv lock --upgrade` for everything, then `uv sync` |
| Inspect | `uv tree`, `uv tree --outdated`, `uv lock --check` |
| Python versions | `uv python install 3.14`, `uv python pin 3.14`, `uv python list` |
| Cache | `uv cache dir`, `uv cache clean`, `uv cache prune` |

- In the workspace, `uv init` writes a static `version = "0.1.0"` and an unranged `hatchling`; replace both as
  `python-packaging` describes.
- The virtual root has no `[project]`, so `uv add` there needs `--dev` or `--group`; a runtime dependency needs
  `--package`.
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

## Workspace

The root `pyproject.toml` has no `[project]` and no build system. It holds what every member shares: the uv version,
the cooldown, the development tools, and the Ruff, ty, pytest, and import-linter settings.

```toml
[dependency-groups]
dev = ["prek~=0.6.0", "pytest~=9.0", "ruff~=0.17.0", "ty~=1.0"]

[tool.uv]
required-version = "~=0.14.0"
exclude-newer = "3 days"

[tool.uv.workspace]
members = ["packages/*"]
```

A member, `packages/shop-server/pyproject.toml`, beside the version settings in `python-packaging`:

```toml
[project]
name = "shop-server"
dynamic = ["version"]
requires-python = ">=3.14"
dependencies = ["shop-core~=0.1", "aiohttp~=<major>.<minor>"]

[project.optional-dependencies]
postgres = ["psycopg~=<major>.<minor>"]

[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]

[tool.uv.sources]
shop-core = { workspace = true }
```

- One `uv.lock` and one `requires-python` (the intersection) cover every member. Members that need conflicting
  dependencies or their own environments do not fit a workspace; that would reopen the workspace decision.
- **A plain `uv sync` at the root installs every member,** including one nothing depends on; `--all-packages` adds
  nothing here.
- **`uv sync --package <member>`, or `uv sync` run inside a member, makes the environment exact for that member:** the
  other members and the root's `dev` tools are removed. Run `uv sync` at the root to restore them.
  `uv run --package <member>` removes nothing.
- **Declare every import,** members included: a `~=` range in `dependencies` and `workspace = true`. Pass the range
  to `uv add`; `uv add --package shop-cli shop-core` writes none. An undeclared import still runs, because every
  member shares one environment, so run deptry over each member's `src/`
  (`uv run deptry packages/<name>/src --config packages/<name>/pyproject.toml`).
- **uv does not check ranges between members.** `uv sync` and `uv lock --check` pass when a member's version has left
  the range. The built package carries it, and fails there.
- A dependency group is local and never published. An extra is published metadata that users install. Tools go in
  the root's groups. `dev` syncs by default; others need `--group <name>` or `--all-groups`.
- `cache-keys` rebuilds a member when the commit or tag changes. Setting it replaces the defaults, so keep the
  `pyproject.toml` entry. uv 0.14 ignores the Git part in a SHA-256 repository: after a new tag there, run
  `uv sync --reinstall-package <member>`.
- `exclude-newer = "3 days"` is the release cooldown: the resolver ignores anything published in the last three days,
  so a release that is pulled or found malicious soon after publication never reaches `uv.lock`. A security fix
  published inside the window cannot be locked until the cooldown is lifted for that package:
  `exclude-newer-package = { <package> = false }`. Use the same form for a package from an index the project
  controls. Remove a temporary exemption once the window has passed.
- Libraries show a placeholder version on purpose: the project has set no library targets. Use the current minor
  when adding one, and check the documentation for the version `uv.lock` resolved.
- A source outside the workspace goes in `[tool.uv.sources]` too:
  `shared-lib = { git = "https://github.com/org/shared-lib", tag = "v1.2.0" }`.
- Outbound HTTP in the project's own code uses aiohttp. Weigh a new direct dependency that brings in httpx or
  httpx2; a transitive or development-only one is fine.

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
`docker buildx imagetools inspect python:3.14-slim` prints. How the workspace image is built is not decided; this
shape works for one member and the members it depends on.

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
    uv sync --frozen --no-install-workspace --package shop-server
COPY . /app
ARG VERSION
RUN --mount=type=cache,target=/root/.cache/uv \
    SETUPTOOLS_SCM_PRETEND_VERSION=${VERSION} uv sync --locked --no-editable --package shop-server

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

- Third-party dependencies install in their own layer. That step has no member `pyproject.toml`, so it takes
  `--frozen`; the second sync, with the whole tree, checks the lockfile with `--locked`.
- `.dockerignore` lists `.venv`, `.git`, and `dist`. With no Git metadata the build takes the version from `VERSION`,
  and `SETUPTOOLS_SCM_PRETEND_VERSION` stamps that one value on every member. The per-member
  `SETUPTOOLS_SCM_PRETEND_VERSION_FOR_<DIST>` form works only when the member sets
  `dist_name` under `[tool.hatch.version.raw-options]`. Which version the image carries is not decided.
- `--no-editable` installs the members into `.venv`, so the final stage needs neither the source nor uv. Both stages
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
  - run: uv run --no-sync ty check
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

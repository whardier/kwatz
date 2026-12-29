# Phase 1: Workspace and Guardrails - Research

**Researched:** 2026-12-22
**Domain:** uv workspace packaging, per-package Git-tag versions, import contracts, commit hooks, Git LFS
**Confidence:** HIGH for the open questions (each was run in a throwaway clone); MEDIUM for package legitimacy

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Packages and names
- **D-01:** Seven packages under `packages/`, one directory per package named for it: `kwatz-core`,
  `kwatz-ingest-github`, `kwatz-ingest-jira-cloud`, `kwatz-ingest-confluence-cloud`, `kwatz-storage-filesystem`,
  `kwatz-server`, `kwatz-cli`.
- **D-02:** Flat import names (`kwatz_core`, `kwatz_ingest_github`). — **Reversibility:** costly — a shared namespace
  later means rewriting imports in every package.
- **D-03:** `kwatz-server` holds the composition root, settings, and connector factories. `kwatz-cli` is a client of
  the server. Source and storage packages do not import each other, and `kwatz-core` imports no adapter.

#### Root and versions
- **D-04:** The workspace root is virtual (not a package). Shared tool settings, import contracts, and dev tools sit
  in the root `pyproject.toml`.
- **D-05:** Each package has its own version from its own Git tags, `<package>/v<version>`, through hatch-vcs.
  — **Reversibility:** costly — published tags and versions cannot be merged back into one series cleanly.
- **D-06:** Each package has its own `tests/` (unit, integration, functional as the testing record describes).
  Tests that cross packages live in a root `tests/`.

#### The check command
- **D-07:** poethepoet is the task runner, a dev dependency, with tasks in `pyproject.toml`.
- **D-08:** `uv run poe check` is the one documented command for lint, format, type check, import contracts, and tests.
- **D-09:** Every commit runs Ruff, the import contracts, `ty check`, and the tests, as local prek hooks through
  `uv run --no-sync`.
- **D-10:** `uv run poe setup` sets up a clone (environment, prek hooks, Git LFS) without overwriting the LFS hooks.
  It replaces a setup script.

#### Rules and records
- **D-11:** No project code imports `httpx` or `httpx2`, test code included. Either may appear in `uv.lock` as a
  dependency of something else.
- **D-12 [informational]:** Record statuses set on 2026-12-22, already written: commit hooks, HTTP client, and binary
  assets adopted; workspace, project layout, and check command provisional.

#### Answered during planning (2026-12-23, after this research)
- **D-13:** deptry, run once per package from a test, catches a package importing a Kwatz package it does not declare.
- **D-14:** `kwatz-cli` may depend on `kwatz-core`, and declares it when it imports it.
- **D-15:** A dependency between Kwatz packages is written with a `~=` range, as the dependencies record says, although
  uv does not check it between workspace members.
- **D-16:** `importlib.import_module("httpx")` and similar dynamic imports are an accepted limit of the ban.
- **D-17:** A failing-test (TDD red) commit uses `SKIP=pytest,ty git commit`; every other hook still runs. This narrows
  D-09 for those commits only.

D-14 and D-15 overrule recommendations made below. Those places are marked.

### Claude's Discretion
None was delegated. Unasked implementation detail (file contents, contract wording, hook order) is the planner's.

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description (REQUIREMENTS.md) | Research support |
|----|-------------------------------|------------------|
| WORK-01 | uv workspace with `kwatz-core` and one package per ingest source, storage backend, server, and CLI; `uv sync` builds it from a clean clone | Q1, Q2, Patterns 1 and 2 |
| WORK-02 | Import contracts fail the build when a layer or package imports one it must not | Q3, Pattern 3, Pattern 6 |
| WORK-03 | Lint, format, type check, and tests run from one documented command and from the commit hooks | Patterns 4 and 5, Pitfalls 1-4, 6-8 |
| WORK-04 | Git LFS installed, project image stored through it under `docs/assets/`, LFS hooks and prek hooks both run | Q4, Pitfalls 9 and 10 |
| WORK-05 | No project code imports `httpx` or a fork of it | Pattern 3 (Ruff `TID251` plus contract), Pattern 6 |
| DOCS-01 | README updated in every phase and shows the project image | "Documentation and record tasks" |
| DOCS-02 | Each decision that outlives its phase is recorded in `knowledge/decisions/` | "Documentation and record tasks" |
</phase_requirements>

## Summary

All three open questions are settled by running them. A plain `uv sync` installs every member of a virtual root
with uv 0.14.0, so no `--all-packages` is needed. Per-package tags work with hatch-vcs 0.5.0 when each package sets
`tag-pattern`, a `git describe --match` command limited to its own tags, `root = "../.."`, and its own
`cache-keys`. The package rules fit in one import-linter `layers` contract plus three small ones, but import-linter
cannot see test files, so Ruff's banned-API rule is what keeps `httpx` out of tests.

The whole stack was assembled over a clone of this repository: seven packages, `uv run poe check`, and every prek
hook passed in under a second. Getting there needed changes the plan must include. The two existing Python scripts
fail Ruff and ty. Ruff 0.17 formats Python blocks inside Markdown by default, which would rewrite `knowledge/` and
`.planning/`. Hooks pass excluded files to Ruff explicitly, so they need `--force-exclude`.

Two workflow conflicts matter beyond this phase. A commit in a new Git worktree fails until `uv sync` has run there
(GSD is configured to use worktrees). Tests on every commit reject the failing-test commit that GSD's TDD mode
requires.

**Primary recommendation:** Build in this order: packages and tags, tool settings, script fixes, contracts and
violation tests, then the local prek hooks last, once `uv run poe check` passes.

## Answers to the Open Questions

Probes ran in `/tmp/claude-1001/s/331963909204/scratchpad/ws/` with uv 0.14.0, Git 2.56.1, Python 3.14.4.

### Q1. Does plain `uv sync` reach every member of a virtual root?

**Yes.** [VERIFIED: throwaway run] Root `pyproject.toml` had only `[tool.uv]` and `[tool.uv.workspace]`, no
`[project]` and no root dependencies. `uv sync` printed:

```text
Resolved 7 packages in 823ms
Installed 7 packages in 0.60ms
 + kwatz-cli==0.1.dev1+ge436cc1a5 (from file:///.../ws/a/packages/kwatz-cli)
 + kwatz-core==0.1.dev1+ge436cc1a5 (...)
 ... all seven
```

With a root `[dependency-groups] dev`, the dev group installed by default too (31 packages, no flags). uv's source
resolves "no `--package`, no root project" to a whole-workspace target [CITED:
github.com/astral-sh/uv/blob/main/crates/uv-environment-operations/src/install_target.rs]. The uv guide's
"`uv sync` acts on the root" describes a root that is a package, and the `python-uv` skill repeats it.

Related: `uv sync --package kwatz-core` **uninstalls** the other six; the next `uv run` or `uv sync` restores them.

### Q2. hatch-vcs in a subdirectory with `<package>/v<version>` tags

**Works, with four settings per package.** [VERIFIED: throwaway run]

| Situation | Version built |
|-----------|---------------|
| No tag for the package anywhere | `0.1.devN+g<hash>` (N is the commit count) |
| Tag `kwatz-core/v0.1.0` on HEAD | `0.1.0` |
| One commit after it | `0.1.1.dev1+g<hash>` |
| Dirty tree | adds `.d<yyyymmdd>` |
| Shallow clone, depth 1 | `0.1.dev1+g<hash>`, silently: the older tag is not seen |
| No `.git` (`git archive`) | `LookupError`, the build fails |
| Another package's tag is nearest and there is no `--match` | `ValueError: Can't parse version from tag 'kwatz-cli/v9.9.9'` |

- **`tag-pattern` is required.** setuptools-scm's default tag regex does not parse a `/` prefix:
  `Can't parse version from tag 'kwatz-core/v0.1.0'`.
- **`--match` is required**, or `git describe` picks the nearest tag of any package and the build fails.
- **Use `scm = { git = { describe_command = [...] } }`**, not `git_describe_command`, which warns as deprecated.
- **`tag.prefix`** (the newer monorepo option) cannot be used: hatch-vcs calls `get_version()`, which rejects it
  (`unexpected keyword argument 'tag'`).
- **`tag-pattern` itself emits a `DeprecationWarning`** (hatch-vcs forwards it as `tag_regex`). It works with
  setuptools-scm 10.3.4; a later major may remove it. Build requirements are not in `uv.lock`, so add
  `"setuptools-scm~=10.0"` to `[build-system] requires`.
- **`cache-keys` must be in each member's `pyproject.toml`.** Without it, `uv sync` after a new tag prints
  `Checked 7 packages` and keeps the old version. A root-only `cache-keys` had no effect. In the member it rebuilt
  to `0.3.0` on the next `uv sync`, and `uv run` picked up new commits.
  **Correction, 2026-12-23:** that probe was a SHA-1 repository. This repository uses Git's SHA-256 object format, and
  there uv 0.14.0 cannot read the commit or the tags (`The discovered commit has an invalid length (expected 40
  characters)`, shown only with `-v`), so the Git part of `cache-keys` has no effect. A first install still gets the
  right version. After a new tag, run `uv sync --reinstall-package kwatz-core` [VERIFIED: throwaway clone of this
  repository].
- `uv.lock` records no version for editable members, so tagging never dirties the lockfile.
- `--match` also keeps GSD's `v1.0`-style milestone tags (`git.create_tag` is on) out of package versions
  [ASSUMED: follows from the glob; a plain `v*` tag was not planted].
- Do not set `fallback-version`: it turns a broken checkout into a silent `0.0.0`.
- For the later container phase: `SETUPTOOLS_SCM_PRETEND_VERSION_FOR_KWATZ_CORE=7.7.7` was ignored by the build
  [VERIFIED: throwaway run]. Per-package versions in an image need another method.

### Q3. Import contracts across seven packages, and undeclared member imports

**Contracts:** see Pattern 3. Every planted violation below was rejected [VERIFIED: throwaway run]:

| Planted | Rejected by |
|---------|-------------|
| core imports a source, under `TYPE_CHECKING` | layers contract |
| source imports source | layers contract |
| source imports storage, inside a function | layers contract |
| cli imports server | layers contract |
| domain imports use_cases | core layers contract |
| package imports `httpx` (not installed) or `httpx2` | httpx contract and Ruff `TID251` |
| package test or root test imports `httpx` / `httpxyz.cli` | Ruff `TID251` only |
| `importlib.import_module("httpx")` | nothing (limit accepted by the project owner, D-16) |
| cli imports `kwatz_core`, which it does not declare | nothing in import-linter |
| a source imports `aiohttp`, which it does not declare | nothing in import-linter |

**Undeclared members:** import-linter checks the rules you write, not what each package declares. `deptry`, run once
per member, catches it [VERIFIED: throwaway run]:

```bash
deptry packages/<name>/src --config packages/<name>/pyproject.toml --ignore DEP002
```

```text
packages/kwatz-cli/src/kwatz_cli/bad.py:1:8: DEP003 'kwatz_core' imported but it is a transitive dependency
packages/kwatz-ingest-github/src/kwatz_ingest_github/bad.py:1:8: DEP003 'kwatz_ingest_jira_cloud' imported but ...
```

The clean tree reports nothing. `deptry .` at the virtual root crashes (`DependencySpecificationNotFoundError`).
`DEP002` (declared but unused) is ignored because skeletons declare `kwatz-core` without importing it; say so in a
comment and remove the flag when the packages have code. deptry is **not an approved tool** and has no version-target
row: the plan needs an owner checkpoint. The alternative is a small root test comparing `ast` imports with each
member's `dependencies`, which the hexagonal record disfavors for layering rules. **Settled by D-13: deptry.**

### Q4. The LFS note

The roadmap's "JPEG named `.png`" is out of date: `git lfs ls-files` prints `35e6e73622 * docs/assets/kwatz.jpg`
and `file` reports JPEG data [VERIFIED: this repository]. No rename is needed. WORK-04 is done in this clone; what
remains is proving it for a new clone through `uv run poe setup`.

## Project Constraints (from CLAUDE.md)

- Check `knowledge/decisions/` before a significant choice; record significant choices there with `x-adr-status`,
  add them to `index.md` and `log.md`, validate with
  `uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict`, and commit
  the record with the change. Only the owner moves a record out of `draft` or changes its status.
- A record that has left `draft` is not edited; adjust it with a new dated record.
- Do not run mdformat on `knowledge/`.
- Look libraries up in Context7 before writing code or configuration that uses them, and warn if it is unavailable.
- Do not edit `.reference/skills.sh/`, `.claude/skills/`, or (outside a sync run) `okf-generate` and `okf-consume`.
- Interfaces others depend on get a registration in `knowledge/integrations/`. Skeleton packages publish none
  [ASSUMED]; the CLI registration is scheduled for Phase 4 by the roadmap.
- `.planning/` stays in GSD formats; copy lasting decisions into the bundle.

## Architectural Responsibility Map

| Capability | Primary tier | Secondary tier | Rationale |
|------------|--------------|----------------|-----------|
| Member layout, versions, lockfile | Build and packaging | -- | uv and hatch-vcs own it |
| Layer and package rules | Static analysis | Test suite | import-linter and Ruff; tests prove they reject |
| One check command | Developer tooling (poe) | -- | D-08 |
| Enforcement on commit | Git hooks (prek) | -- | D-09; same tools as the command |
| Image storage | Git repository (LFS) | Setup task | `.gitattributes` plus per-clone install |
| Test guards | Test runner config | root `conftest.py` | One setting covers all seven packages |

## Standard Stack

All are dev dependencies in the root `[dependency-groups] dev`, except the build backend. Versions are what
`uv sync` resolved under the 3-day cooldown [VERIFIED: throwaway run].

### Core

| Tool | Specifier | Resolved | Purpose |
|------|-----------|----------|---------|
| uv | `required-version = "~=0.14.0"` | 0.14.0 | workspace, lock, run |
| hatchling, hatch-vcs | `~=1.0`, `~=0.5.0` (build requires) | 1.33.0, 0.5.0 | build, version from tags |
| setuptools-scm | `~=10.0` (build requires, new line) | 10.3.4 | hold the major hatch-vcs runs on |
| ruff | `~=0.17.0` | 0.17.8 | lint, format, `httpx` ban |
| ty | `~=1.0` | 1.5.0 | type check |
| import-linter | `~=2.0` | 2.18 | contracts |
| pytest | `~=9.0` | 9.2.0 | tests and doctests |
| poethepoet | `~=0.49.0` | 0.49.0 | tasks (needs a version-target row) |
| prek | `~=0.6.0` | 0.6.1 | hooks (0.6.2 is inside the cooldown today) |

### Supporting

| Tool | Specifier | Resolved | Purpose |
|------|-----------|----------|---------|
| pytest-asyncio | `~=1.0` | 1.5.0 | strict-mode async tests |
| pytest-socket | `~=0.8.0` | 0.8.1 | network guard |
| typeguard | `~=4.0` | 4.7.0 | runtime type checks in tests |
| pytest-cov | `~=7.0` | 7.1.0 | coverage report |
| hypothesis | `~=6.0` | 6.177.1 | property tests (none exist yet) |
| deptry | `~=0.25.0` | 0.25.1 | undeclared dependencies (D-13) |

No runtime dependency is added to any package in this phase.

### Alternatives Considered

| Instead of | Could use | Tradeoff |
|------------|-----------|----------|
| one `layers` contract for packages | separate `forbidden` and `independence` contracts | more text, same checks; layers also reports indirect chains |
| deptry | `ast` comparison test | no new tool, but hand-written import parsing |
| Ruff `TID251` for tests | make `tests/` importable for import-linter | would need `__init__.py`, which the testing record forbids |

## Package Legitimacy Audit

`gsd-tools query package-legitimacy check --ecosystem pypi` returned `SUS` for **every** package. The reason in each
case includes `unknown-downloads`: the check returned no PyPI download counts. Treat the verdicts as unproven, not
as evidence of a bad package. Release dates and source links come from the PyPI JSON API on 2026-12-22. Wheels run
no postinstall script.

| Package | Latest release | Source repo | Extra reasons | Disposition |
|---------|----------------|-------------|---------------|-------------|
| poethepoet | 0.49.0, 2026-10-15 | github.com/nat-n/poethepoet | -- | Flagged; locked by D-07 |
| import-linter | 2.18, 2026-12-17 | not listed on PyPI | too-new, no-repository | Flagged; approved in version targets |
| ruff | 0.17.8, 2026-12-17 | github.com/astral-sh/ruff | too-new | Flagged; approved |
| ty | 1.5.0, 2026-12-17 | github.com/astral-sh/ty | too-new | Flagged; approved |
| hatchling | 1.33.0, 2026-10-28 | github.com/pypa/hatch | -- | Flagged; approved |
| hatch-vcs | 0.5.0, 2025-05-27 | github.com/ofek/hatch-vcs | -- | Flagged; approved |
| setuptools-scm | 10.3.4, 2026-09-23 | github.com/pypa/setuptools-scm | not run through the check | Already pulled in by hatch-vcs |
| pytest | 9.2.0, 2026-10-27 | github.com/pytest-dev/pytest | -- | Flagged; approved |
| prek | 0.6.2, 2026-12-21 | github.com/j178/prek (Context7 `/j178/prek`) | too-new | Flagged; approved |
| pytest-socket | 0.8.1, 2026-08-19 | github.com/miketheman/pytest-socket | -- | Flagged; approved |
| typeguard | 4.7.0, 2026-12-06 | github.com/agronholm/typeguard | too-new, no-repository | Flagged; approved |
| pytest-asyncio | 1.5.0, 2026-11-12 | github.com/pytest-dev/pytest-asyncio | -- | Flagged; approved |
| pytest-cov | 7.1.0, 2026-03-21 | not listed on PyPI | no-repository | Flagged; approved |
| hypothesis | 6.177.3, 2026-12-22 | not listed on PyPI | too-new, no-repository | Flagged; approved |
| deptry | 0.25.1, 2026-03-18 | github.com/osprey-oss/deptry | no-repository | Flagged; chosen in D-13 |

**Packages removed due to SLOP verdict:** none.
**Planner:** add one `checkpoint:human-verify` before the first `uv lock` that lists these packages, deptry included.

## Architecture Patterns

### Flow from clone to commit

```text
git clone --> uv run poe setup
               |  (uv run syncs first: builds 7 packages, versions from tags)
               +--> uv sync --locked
               +--> git lfs install --local --> git lfs pull     (pointer becomes image; LFS hook files)
               +--> prek install                                  (hook registered in .git/config)

uv run poe check --> ruff check --> ruff format --check --> ty check --> lint-imports --> pytest
                                                                                          |
                                                                  contract tests, guard tests, smoke tests

git commit --> prek: file checks --> uv lock --check --> ruff --> contracts --> ty --> pytest --> commit
git push   --> .git/hooks/pre-push (LFS)
```

### Recommended Project Structure

```text
pyproject.toml              # virtual root: workspace, tools, contracts, tasks
uv.lock
.python-version             # 3.14
conftest.py                 # guards for every package; imports no kwatz module
packages/
  kwatz-core/
    pyproject.toml
    src/kwatz_core/{__init__.py, py.typed, domain/__init__.py, use_cases/__init__.py}
    tests/unit/{test_package.py, domain/.gitkeep, use_cases/.gitkeep}
    tests/{integration,functional}/.gitkeep
  kwatz-<other>/
    pyproject.toml
    src/kwatz_<other>/{__init__.py, py.typed}
    tests/unit/test_package.py
    tests/{integration,functional}/.gitkeep
tests/functional/{test_contracts.py, test_guards.py, test_dependencies.py, test_workspace.py}
```

`domain/` and `use_cases/` exist so the core's own layer contract has something to check. `ports` live in `domain/`
per the hexagonal record. Every package gets `tests/unit/`, `tests/integration/`, and `tests/functional/` from the
start, per D-06. Git does not track an empty directory, so an empty `.gitkeep` holds one until its first test.
(Corrected on 2026-12-23: this research first advised waiting for the first test, which no record says.)

**Declared member dependencies:** the four capability packages declare `kwatz-core`; `kwatz-server` declares
`kwatz-core` and the four capability packages; `kwatz-core` and `kwatz-cli` declare none. For the CLI that holds only
while it imports nothing from the core. D-14 allows the import, and the CLI declares `kwatz-core` in the change that
first makes it.

### Pattern 1: Member `pyproject.toml`

```toml
# packages/kwatz-ingest-github/pyproject.toml   [VERIFIED: throwaway run]
[project]
name = "kwatz-ingest-github"
dynamic = ["version"]
description = "GitHub ingest adapter for Kwatz."
requires-python = ">=3.14"
dependencies = ["kwatz-core~=0.1"]

[build-system]
requires = ["hatchling~=1.0", "hatch-vcs~=0.5.0", "setuptools-scm~=10.0"]
build-backend = "hatchling.build"

[tool.hatch.version]
source = "vcs"
tag-pattern = "^kwatz-ingest-github/v(?P<version>.+)$"

[tool.hatch.version.raw-options]
root = "../.."
scm = { git = { describe_command = ["git", "describe", "--dirty", "--tags", "--long", "--abbrev=40", "--match", "kwatz-ingest-github/v[0-9]*"] } }

[tool.uv.sources]
kwatz-core = { workspace = true }

[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]
```

The package name appears three times; a copy-paste slip silently versions one package from another's tags, so the
workspace guard test (Pattern 6) should check it. Hatchling finds `src/<import_name>` with no wheel setting.

**Member dependencies carry a `~=` range (D-15).** This research recommended bare names; the project owner chose to
follow the dependencies record. The limit stands and has to be recorded: uv does not check the range between
workspace members. `kwatz-core>=5` synced against `0.1.devN` without complaint, `uv.lock` does not show the range,
and `uv lock --check` does not notice a change to it, yet it goes into the wheel's `Requires-Dist`. Until a
package has its first tag it builds as `0.1.devN`, which is below `~=0.1`, so `uv pip check` reports a mismatch
[VERIFIED: throwaway run].

### Pattern 2: Root `pyproject.toml`, tool settings

```toml
# [VERIFIED: throwaway run; deptry line added by a later `uv add` in the same clone]
[dependency-groups]
dev = [
    "deptry~=0.25.0", "hypothesis~=6.0", "import-linter~=2.0", "poethepoet~=0.49.0", "prek~=0.6.0",
    "pytest~=9.0", "pytest-asyncio~=1.0", "pytest-cov~=7.0", "pytest-socket~=0.8.0", "ruff~=0.17.0",
    "ty~=1.0", "typeguard~=4.0",
]

[tool.uv]
required-version = "~=0.14.0"
exclude-newer = "3 days"

[tool.uv.workspace]
members = ["packages/*"]

[tool.ruff]
line-length = 120
target-version = "py314"
src = ["packages/*/src", "packages/*/tests", "tests"]
# Vendored and tool-installed files, and Markdown: Ruff formats Python blocks in *.md by default,
# which would rewrite decision records that must not change.
extend-exclude = [".reference", ".claude", "*.md"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "D", "UP", "B", "C4", "SIM", "TID", "DTZ", "ANN", "ASYNC", "RUF"]
ignore = ["E501"]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.lint.flake8-tidy-imports.banned-api]
"httpx".msg = "Outbound HTTP uses aiohttp."
"httpx2".msg = "Outbound HTTP uses aiohttp."
"httpxyz".msg = "Outbound HTTP uses aiohttp."

[tool.ruff.lint.per-file-ignores]
"**/tests/**" = ["D"]

[tool.ruff.format]
docstring-code-format = true

[tool.ty.src]
exclude = [".reference", ".claude"]

[tool.pytest]
minversion = "9.0"
testpaths = ["packages", "tests"]
addopts = [
    "-ra", "--import-mode=importlib", "--doctest-modules", "--disable-socket",
    "--allow-hosts=127.0.0.1,::1", "--cov", "--cov-report=term-missing",
]
strict = true
filterwarnings = ["error"]
doctest_optionflags = ["ELLIPSIS", "NORMALIZE_WHITESPACE"]
markers = [
    "unit: one layer, against in-memory fakes",
    "integration: a real adapter against its dependency or an emulator",
    "functional: a real entry point with the real composition root",
]
typeguard-packages = [
    "kwatz_core", "kwatz_ingest_github", "kwatz_ingest_jira_cloud", "kwatz_ingest_confluence_cloud",
    "kwatz_storage_filesystem", "kwatz_server", "kwatz_cli",
]
asyncio_mode = "strict"
asyncio_default_fixture_loop_scope = "function"
asyncio_default_test_loop_scope = "function"

[tool.coverage.run]
source = [
    "kwatz_core", "kwatz_ingest_github", "kwatz_ingest_jira_cloud", "kwatz_ingest_confluence_cloud",
    "kwatz_storage_filesystem", "kwatz_server", "kwatz_cli",
]
branch = true
```

`testpaths = ["packages", "tests"]` collects source doctests too; modules import under their real names
(`kwatz_core.domain.probe`), typeguard checks them, and same-named test files in different packages do not collide.
Banned names are `httpx` and its two forks on PyPI with their own import names: `httpx2` and `httpxyz`
[VERIFIED: wheel contents]. D-11 names the first two; WORK-05 says "a fork of it", which covers the third.

### Pattern 3: Import contracts

```toml
# [VERIFIED: throwaway run, "Contracts: 5 kept, 0 broken"]
[tool.importlinter]
root_packages = [
    "kwatz_core", "kwatz_ingest_github", "kwatz_ingest_jira_cloud", "kwatz_ingest_confluence_cloud",
    "kwatz_storage_filesystem", "kwatz_server", "kwatz_cli",
]
include_external_packages = true

[[tool.importlinter.contracts]]
id = "packages"
name = "Packages depend inward and siblings stay independent"
type = "layers"
layers = [
    "kwatz_server | kwatz_cli",
    "kwatz_ingest_github | kwatz_ingest_jira_cloud | kwatz_ingest_confluence_cloud | kwatz_storage_filesystem",
    "kwatz_core",
]

[[tool.importlinter.contracts]]
id = "cli-is-a-client"
name = "The CLI imports no server-side adapter"
type = "forbidden"
source_modules = ["kwatz_cli"]
forbidden_modules = [
    "kwatz_ingest_github", "kwatz_ingest_jira_cloud", "kwatz_ingest_confluence_cloud", "kwatz_storage_filesystem",
]

[[tool.importlinter.contracts]]
id = "core-layers"
name = "Use cases depend on the domain, never the reverse"
type = "layers"
containers = ["kwatz_core"]
layers = ["use_cases", "domain"]

[[tool.importlinter.contracts]]
id = "core-no-outside-libraries"
name = "The core names no outside library"
type = "forbidden"
source_modules = ["kwatz_core"]
forbidden_modules = ["aiohttp", "fastapi", "starlette", "pydantic", "pydantic_settings", "sqlalchemy"]

[[tool.importlinter.contracts]]
id = "no-httpx"
name = "Nothing imports httpx or a fork of it"
type = "forbidden"
source_modules = [
    "kwatz_core", "kwatz_ingest_github", "kwatz_ingest_jira_cloud", "kwatz_ingest_confluence_cloud",
    "kwatz_storage_filesystem", "kwatz_server", "kwatz_cli",
]
forbidden_modules = ["httpx", "httpx2", "httpxyz"]
allow_indirect_imports = true
```

`|` makes packages on one line independent of each other [CITED:
github.com/import-linter/import-linter/blob/main/docs/contract_types/layers.md]. A layers contract lets a higher
layer import any lower one, hence the separate CLI contract. Do not set `exclude_type_checking_imports`.

### Pattern 4: Tasks

```toml
[tool.poe.tasks]
lint = "ruff check ."
format = "ruff format --check ."
types = "ty check"
imports = "lint-imports"
test = "pytest"
check = ["lint", "format", "types", "imports", "test"]
setup = [
    { cmd = "uv sync --locked" },
    { cmd = "git lfs install --local" },
    { cmd = "git lfs pull" },
    { cmd = "prek install" },
]
```

[VERIFIED: throwaway run] `check` passed in 0.7 s and `setup` ran twice with no error. `check` only reports; the
hooks use `--fix` and rewrite, as the adopted code style record says. If deptry is approved, run it from a test
(Pattern 6), so neither `check` nor the hooks need another entry.

### Pattern 5: Local hooks (append to `prek.toml`)

The existing local block holds only `knowledge-attributes` [VERIFIED: prek.toml:39-44]:
`{ id = "knowledge-attributes", name = "check knowledge attributes", language = "system", entry = "python3 scripts/check-knowledge-attributes.py", files = '^(knowledge/|scripts/check-knowledge-attributes\.py$)', pass_filenames = false },`.
Add these, and rewrite the header comment (lines 6-7) that says they will join.

```toml
# [VERIFIED: throwaway run, `prek run --all-files` passed]
[[repos]]
repo = "local"
hooks = [
  { id = "uv-lock", name = "uv lock --check", language = "system", entry = "uv lock --check", files = '(^|/)pyproject\.toml$|^uv\.lock$', pass_filenames = false },
  { id = "ruff-check", name = "ruff check", language = "system", entry = "uv run --no-sync ruff check --fix --force-exclude", types = ["python"] },
  { id = "ruff-format", name = "ruff format", language = "system", entry = "uv run --no-sync ruff format --force-exclude", types = ["python"] },
  { id = "import-contracts", name = "import contracts", language = "system", entry = "uv run --no-sync lint-imports", always_run = true, pass_filenames = false },
  { id = "ty", name = "ty check", language = "system", entry = "uv run --no-sync ty check", always_run = true, pass_filenames = false },
  { id = "pytest", name = "pytest", language = "system", entry = "uv run --no-sync pytest", always_run = true, pass_filenames = false },
]
```

The `files` pattern for `uv-lock` must match member `pyproject.toml` files; the `python-code-style` skill's
root-only pattern would miss them. Hooks call tools directly, not `poe`, so `--no-sync` holds.

### Pattern 6: Tests that keep the guardrails honest

A permanent test proves the contracts reject violations without touching the real tree. It ran in 0.56 s and failed
as expected when the contracts were removed [VERIFIED: throwaway run].

```python
"""A planted violation is rejected. The real tree is never edited."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("package", "line"),
    [
        pytest.param("kwatz-core", "import kwatz_ingest_github", id="core-imports-adapter"),
        pytest.param("kwatz-ingest-github", "import kwatz_ingest_jira_cloud", id="source-imports-source"),
        pytest.param("kwatz-server", "import httpx", id="httpx"),
        pytest.param("kwatz-core", "from httpx2 import AsyncClient", id="httpx2"),
    ],
)
def test_import_contract_rejects(tmp_path: Path, package: str, line: str) -> None:
    shutil.copy(ROOT / "pyproject.toml", tmp_path)
    shutil.copytree(ROOT / "packages", tmp_path / "packages", ignore=shutil.ignore_patterns("__pycache__"))
    module = package.replace("-", "_")
    (tmp_path / "packages" / package / "src" / module / "planted.py").write_text(f"{line}\n", encoding="utf-8")
    env = os.environ | {"PYTHONPATH": os.pathsep.join(str(p) for p in tmp_path.glob("packages/*/src"))}
    lint_imports = Path(sys.executable).parent / "lint-imports"
    result = subprocess.run(
        [lint_imports, "--no-cache"], cwd=tmp_path, env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == 1, result.stdout
    assert f"{module}.planted" in result.stdout


@pytest.mark.parametrize("name", ["httpx", "httpx2", "httpxyz"])
def test_ruff_rejects_in_test_code(name: str) -> None:
    ruff = Path(sys.executable).parent / "ruff"
    command = [ruff, "check", "--stdin-filename", "packages/kwatz-core/tests/unit/test_planted.py", "-"]
    result = subprocess.run(command, cwd=ROOT, input=f"import {name}\n", capture_output=True, text=True, check=False)
    assert result.returncode == 1, result.stdout
    assert "TID251" in result.stdout
```

Guard tests (`test_guards.py`). The skills' canary calls an annotated function with a wrong type; skeletons have
none, so check the hook is installed instead [VERIFIED: throwaway run]:

```python
def test_typeguard_hook_is_installed() -> None:
    finders = [f for f in sys.meta_path if isinstance(f, TypeguardFinder)]  # from typeguard
    assert finders
    assert "kwatz_core" in (finders[0].packages or [])


def test_network_is_blocked() -> None:
    with pytest.raises(Exception, match=r"socket"), socket.socket() as s:
        s.connect(("192.0.2.1", 80))
```

Recommended, not run: `test_workspace.py` reads the root `pyproject.toml` with `tomllib` and fails when a directory
under `packages/` is missing from `root_packages`, the layers contract, `no-httpx` `source_modules`,
`typeguard-packages`, or coverage `source`, or when a member's `tag-pattern` or `--match` does not carry its own
name. Without it, an eighth package is silently unchecked. `test_dependencies.py` (deptry, D-13) runs
the Q3 command per member via `subprocess` and asserts exit status 0; the command was run from a shell, not from
pytest.

Root `conftest.py`: the testing record requires an autouse fixture that removes credentials and sets fake ones. With
no provider chosen, strip the `KWATZ_` prefix now. It must not import any `kwatz_*` module: doing so ends the run
with `INTERNALERROR` [VERIFIED: throwaway run].

### Anti-Patterns to Avoid

- **Hooks added early:** this clone already has a prek hook installed, so every local hook applies to the next
  commit as soon as it is in `prek.toml`. Add them after `uv run poe check` passes.
- **`--all-packages` in documentation:** unneeded with a virtual root.
- **`prek install --force`:** never needed, and the pitfalls research warns it can remove an LFS hook file.
- **`# noqa: TID251` or `ignore_imports`:** treat either as a decision, not a fix.

## Don't Hand-Roll

| Problem | Don't build | Use instead | Why |
|---------|-------------|-------------|-----|
| Layer and package rules | grep or AST scripts | import-linter | handles `TYPE_CHECKING`, function-level and indirect imports |
| Banning `httpx` in tests | a lockfile grep | Ruff `TID251` | D-11 allows it in the lockfile |
| Version strings | a version file or bump script | hatch-vcs | D-05 |
| Setup | a shell script | `poe setup` | D-10 |
| LFS hooks | hand-written hook files | `git lfs install --local` | maintained by LFS |

## Common Pitfalls

1. **Existing scripts fail the new checks.** Ruff: `D101`/`D103`, five findings in
   `scripts/check-knowledge-attributes.py` and `scripts/skill-drift.py`; `ruff format` would rewrite
   `skill-drift.py`. ty: two errors in `check-knowledge-attributes.py` (lines 75 and 76), because narrowing
   `registered[key].values` does not survive the second subscript. Bind it to a local:
   `elif (allowed := registered[key].values) is not None and value not in allowed:` and join `allowed`
   [VERIFIED: throwaway run]. Plan a task for this before the hooks.
2. **Ruff rewrites Markdown.** Without `*.md` in `extend-exclude`, Ruff's formatter included `.planning/*.md`, and
   `ruff format --check .` reported that it would reformat a planted `knowledge/*.md` code block.
3. **Excluded files reach Ruff through hooks.** A vendored `.py` passed by name gave `Found 13 errors`; with
   `--force-exclude` it passed.
4. **A new worktree cannot commit.** `uv run --no-sync` created an empty `.venv`; `ruff`, `ty`, and `lint-imports`
   failed to spawn, and `pytest` **ran a different pytest from `PATH`** (`unrecognized arguments:
   --disable-socket`). After `uv sync` in the worktree the hooks ran normally. Executors in worktrees must run
   `uv sync` (or `uv run poe setup`) first; say so in the README and in plan instructions. A tool missing from
   `.venv` can silently resolve to a global one.
5. **TDD RED commits are rejected.** `.planning/config.json` has `tdd_mode: true`; GSD requires a `test(...)` commit
   that fails, forbids `--no-verify` by default, and D-09 runs tests on every commit. In this phase, avoid
   `type: tdd` plans, or write and commit RED before the hooks exist. For later phases, D-17 settles it (Open
   Question 1).
6. **`cache-keys` in the root does nothing** for members (Q2).
7. **No `--match` or `tag-pattern`** breaks every build once a second package is tagged (Q2).
8. **`.import_linter_cache/` is not ignored** by the current `.gitignore` [VERIFIED: `git check-ignore`]. Add it.
   `.hypothesis/`, `.coverage`, `.ruff_cache/`, `.pytest_cache/`, and `.venv` are already there.
9. **prek 0.6 does not write `.git/hooks/pre-commit` on a new clone.** On Git 2.54 or later it registers
   `hook.prek-managed-pre-commit` in `.git/config`. An existing shim (this clone's, from prek 0.5.3) is updated in
   place instead. Verify with `git hook list pre-commit`, which prints `prek-managed-pre-commit` on a new clone and
   `hook from hookdir` where a shim already existed [VERIFIED: throwaway run; CITED:
   github.com/j178/prek/blob/main/docs/faq.md]. The LFS hooks remain files, so the two cannot overwrite each
   other.
10. **A clone without LFS set up gets a pointer file.** With all Git config disabled, the image was the
    `version https://git-lfs.github.com/spec/v1` text; `git lfs install --local` then `git lfs pull` restored it and
    left the tree clean [VERIFIED: throwaway run]. Hence `git lfs pull` in `setup`. `git-lfs` itself must be
    installed; the README lists it as a prerequisite.
11. **A package with no test.** pytest exits 5 when it collects nothing [ASSUMED]; give every package a smoke test.
12. **Later phases:** Git exports variables such as `GIT_DIR` to hooks [CITED: git-scm.com/docs/githooks]. Once
    tests run Git commands (Phase 7), the conftest must strip `GIT_*`, or a test can act on the real repository.

## Documentation and record tasks

- README: setup (prerequisites Git, Git LFS, uv 0.14; `git clone`; `uv run poe setup`), `uv run poe check`, the
  worktree note, `packages/` and `tests/` in the layout table, and the status line that says there is no
  application code.
- `TODO.md`: remove the Python hooks and setup script items. commitizen and CI stay; neither is a Phase 1
  requirement.
- `knowledge/standards/version-targets.md`: a row for poethepoet, and for deptry if approved.
- Records the phase must write are listed under "Decisions this research raises".
- DOCS-02 statuses in success criterion 5 are already set (D-12): verify, do not redo.

## Decisions this research raises

| # | Choice | Recommendation | Rejected |
|---|--------|----------------|----------|
| 1 | Undeclared member imports | deptry per member, from a test. **Chosen, D-13** | `ast` test; contracts only |
| 2 | Enforcing the `httpx` ban | Ruff `TID251` everywhere plus an import contract on packages; include `httpxyz` | contract only (cannot see tests); lockfile grep |
| 3 | Package rules | one layers contract plus CLI, core, and library contracts | many forbidden contracts |
| 4 | Tag matching | `tag-pattern` + `scm.git.describe_command`, `setuptools-scm~=10.0`, per-member `cache-keys` (no effect in this SHA-256 repository, see Q2) | `tag.prefix` (not reachable); `fallback-version` |
| 5 | Ruff and Markdown | exclude `*.md` | format Markdown code blocks |
| 6 | Member dependency ranges | bare names. **Overruled, D-15: `~=` ranges** | `~=` ranges uv does not check |

## State of the Art

| Old | Current | Impact |
|-----|---------|--------|
| `git_describe_command` | `scm.git.describe_command` | use the new key |
| `tag_regex` | `tag.regex` / `tag.prefix` | not reachable through hatch-vcs 0.5.0 |
| hook files in `.git/hooks` | Git config hooks (Git 2.54+, prek 0.6) | verify with `git hook list` |
| `ruff format` on Python only | Markdown code blocks too (Ruff 0.16+) | exclude `*.md` [CITED: github.com/astral-sh/ruff/blob/main/BREAKING_CHANGES.md] |

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|-------|---------|---------------|
| A1 | A plain `v*` tag does not affect package versions | Q2 | a milestone tag breaks a build |
| A2 | Skeleton packages publish no interface needing an ICR | Project Constraints | a missing registration |
| A3 | pytest exit 5 on an empty collection | Pitfall 11 | none if every package has a test |

## Open Questions (RESOLVED)

The project owner answered 1 to 3 on 2026-12-23, and 4 on 2026-12-29. The answers are in `01-CONTEXT.md`.

1. **How does a TDD RED commit pass tests-on-commit?** `SKIP=pytest,ty git commit` skips just those hooks and keeps
   the rest [VERIFIED: throwaway run], but it narrows D-09. `xfail` markers would not satisfy `ty` for names that do
   not exist yet [ASSUMED].
   **RESOLVED by D-17:** a failing-test commit uses `SKIP=pytest,ty git commit`, and only those commits do.
2. **Is deptry approved?** See Q3.
   **RESOLVED by D-13:** yes, run once per package from a test. It is in the package list the owner reviews before
   the first lock, like every other package.
3. **May `kwatz-cli` import `kwatz_core`?** This research recommended that it declare no dependency.
   **RESOLVED by D-14:** it may, and it declares `kwatz-core` when it imports it.
4. **Container image versions** with per-package tags: the per-distribution override did not work.
   **RESOLVED by D-18:** left to Phase 4, which builds the first image. No image is built in this phase.

## Environment Availability

| Dependency | Required by | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| uv | everything | yes | 0.14.0 | -- |
| Python 3.14 | packages | yes | 3.14.4 system (3.14.11 downloadable) | uv installs it |
| Git | versions, hooks | yes | 2.56.1 | -- |
| git-lfs | WORK-04 | yes | 3.8.1 | -- |
| prek | hooks | yes, global 0.5.3 (target 0.6) | dev dependency 0.6.1 | -- |
| PyPI access | first lock | yes | -- | -- |

No blocking gaps. Docker is not needed in this phase.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 9.2.0, with asyncio, socket, typeguard, cov plugins |
| Config file | root `pyproject.toml` `[tool.pytest]` (none yet) |
| Quick run command | `uv run pytest --no-cov -q` |
| Full suite command | `uv run poe check` |

### Phase Requirements to Test Map

| Req ID | Behavior | Type | Automated command | Exists? |
|--------|----------|------|-------------------|---------|
| WORK-01 | seven packages build and import | smoke | `uv run pytest packages -q --no-cov` | Wave 0 |
| WORK-01 | from a clean clone | smoke, run once at the gate | `git clone . "$(mktemp -d)/c" && uv sync --locked --directory <that dir>` | gate step |
| WORK-02 | violations rejected | functional | `uv run pytest tests/functional/test_contracts.py --no-cov` | Wave 0 |
| WORK-03 | one command, same on commit | smoke | `uv run poe check && uv run --no-sync prek run --all-files` | Wave 0 |
| WORK-04 | LFS image and both hook kinds | smoke | `git lfs ls-files \| grep docs/assets/kwatz.jpg && git hook list pre-commit && test -x .git/hooks/pre-push` | repository state |
| WORK-05 | `httpx` and forks rejected | functional | same file as WORK-02 | Wave 0 |
| DOCS-01 | README shows image and setup | manual | review; `grep -n 'docs/assets/kwatz.jpg\|poe setup' README.md` | -- |
| DOCS-02 | records valid, statuses as chosen | smoke | the `validate.py knowledge --strict` command above | exists |

### Sampling Rate

- **Per task commit:** `uv run pytest --no-cov -q`
- **Per wave merge:** `uv run poe check`
- **Phase gate:** `uv run poe check`, `prek run --all-files`, and the clean-clone step

### Wave 0 Gaps

- [ ] root `pyproject.toml`, members, `uv.lock`, `.python-version` (nothing Python exists yet)
- [ ] root `conftest.py`
- [ ] `packages/*/tests/unit/test_package.py`
- [ ] `tests/functional/test_contracts.py` (write before the contracts for a red start)
- [ ] `tests/functional/test_guards.py`, `test_workspace.py`, `test_dependencies.py`

## Security Domain

### Applicable ASVS Categories

| Category | Applies | Control |
|----------|---------|---------|
| V2 Authentication | no | none in scope (security posture record) |
| V3 Session Management | no | -- |
| V4 Access Control | no | -- |
| V5 Input Validation | no | no inputs: skeletons only |
| V6 Cryptography | no | -- |
| Dependency and build configuration | yes | lockfile, 3-day cooldown, ranges, human check before first lock |

### Known Threat Patterns

| Pattern | STRIDE | Mitigation |
|---------|--------|------------|
| Malicious or squatted package | Tampering | checkpoint above; `uv.lock`; `exclude-newer` |
| Unlocked build requirements | Tampering | bounded `requires`; cooldown is expected to apply [ASSUMED] |
| A test reaching a real service with developer credentials | Spoofing | pytest-socket, environment fixture |
| Committed secret | Information disclosure | existing `detect-private-key` hook [VERIFIED: prek.toml:27] |
| Hooks bypassed | Repudiation | no CI yet; only clones with hooks are checked |

## Sources

### Primary (HIGH confidence)
- Throwaway runs under `/tmp/claude-1001/s/331963909204/scratchpad/ws/` (`a/` versions and sync; `k/` a clone of
  this repository with the full skeleton; `shim/`, `nolfs/` hooks and LFS). Scratch space; may not persist.
- Installed `vcs_versioning` 2.6.0 source (`_get_version_impl.py`)

### Secondary (MEDIUM confidence)
- Context7 `/astral-sh/uv` (workspaces, install target, cache keys), `/ofek/hatch-vcs` (version source options),
  `/pypa/setuptools-scm` (deprecations, `tag.prefix`), `/import-linter/import-linter` (contracts, root packages),
  `/nat-n/poethepoet` (uv executor), `/astral-sh/ruff` (banned API, Markdown), `/j178/prek` (config hooks),
  `/osprey-oss/deptry` (rules, configuration)
- PyPI JSON API (versions, dates, wheel contents of httpx and forks)

### Tertiary (LOW confidence)
- WebSearch for httpx forks, confirmed against the PyPI wheels

## Metadata

**Confidence breakdown:**
- Standard stack: MEDIUM -- resolved and run, but every package is flagged by the legitimacy check
- Architecture: HIGH -- the configuration shown was run end to end, except where marked
- Pitfalls: HIGH -- reproduced, except where marked

**Not checked:** CI, arm64, macOS, Git older than 2.54, ty's own documentation (behavior was run instead).
**Research date:** 2026-12-22
**Valid until:** about 2027-01-21; recheck prek and setuptools-scm versions sooner

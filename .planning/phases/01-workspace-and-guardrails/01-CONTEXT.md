# Phase 1: Workspace and Guardrails - Context

**Gathered:** 2026-12-22
**Status:** Ready for planning

<domain>
## Phase Boundary

A clean clone builds every package, and the agreed rules are enforced on commit. Packages are skeletons: no server,
journal, or ingest behaviour.

</domain>

<decisions>
## Implementation Decisions

### Packages and names
- **D-01:** Seven packages under `packages/`, one directory per package named for it: `kwatz-core`,
  `kwatz-ingest-github`, `kwatz-ingest-jira-cloud`, `kwatz-ingest-confluence-cloud`, `kwatz-storage-filesystem`,
  `kwatz-server`, `kwatz-cli`.
- **D-02:** Flat import names (`kwatz_core`, `kwatz_ingest_github`). — **Reversibility:** costly — a shared namespace
  later means rewriting imports in every package.
- **D-03:** `kwatz-server` holds the composition root, settings, and connector factories. `kwatz-cli` is a client of
  the server. Source and storage packages do not import each other, and `kwatz-core` imports no adapter.

### Root and versions
- **D-04:** The workspace root is virtual (not a package). Shared tool settings, import contracts, and dev tools sit
  in the root `pyproject.toml`.
- **D-05:** Each package has its own version from its own Git tags, `<package>/v<version>`, through hatch-vcs.
  — **Reversibility:** costly — published tags and versions cannot be merged back into one series cleanly.
- **D-06:** Each package has its own `tests/` (unit, integration, functional as the testing record describes).
  Tests that cross packages live in a root `tests/`.

### The check command
- **D-07:** poethepoet is the task runner, a dev dependency, with tasks in `pyproject.toml`.
- **D-08:** `uv run poe check` is the one documented command for lint, format, type check, import contracts, and tests.
- **D-09:** Every commit runs Ruff, the import contracts, `ty check`, and the tests, as local prek hooks through
  `uv run --no-sync`.
- **D-10:** `uv run poe setup` sets up a clone (environment, prek hooks, Git LFS) without overwriting the LFS hooks.
  It replaces a setup script.

### Rules and records
- **D-11:** No project code imports `httpx` or `httpx2`, test code included. Either may appear in `uv.lock` as a
  dependency of something else.
- **D-12 [informational]:** Record statuses set on 2026-12-22, already written: commit hooks, HTTP client, and binary
  assets adopted; workspace, project layout, and check command provisional.

### Answered during planning (2026-12-23)
- **D-13:** deptry, run once per package from a test, catches a package importing a Kwatz package it does not declare.
- **D-14:** `kwatz-cli` may depend on `kwatz-core`, and declares it when it imports it.
- **D-15:** A dependency between Kwatz packages is written with a `~=` range, as the dependencies record says, although
  uv does not check it between workspace members.
- **D-16:** `importlib.import_module("httpx")` and similar dynamic imports are an accepted limit of the ban.
- **D-17:** A failing-test (TDD red) commit uses `SKIP=pytest,ty git commit`; every other hook still runs. This narrows
  D-09 for those commits only.

- **D-18 [informational]:** (2026-12-29) How container image versions work with per-package tags is left to Phase 4,
  which builds the first image.
- **D-19:** (2026-12-29) Tests are not run under `bwrap`: "just remove bwrap.. that's fine to keep out." This replaces
  that part of the answer to UAT test 5. Subprocesses and libraries that bypass Python's `socket` are accepted.

- **D-20 [informational]:** (2026-12-29) No socket guards in tests, pytest-socket included; mock where needed, and use
  an environment with no network if a lockdown is ever needed. This replaces the answer to UAT test 5 and D-19.
  See `knowledge/decisions/2026-12-29-no-socket-guards.md`.

### Claude's Discretion
None was delegated. Unasked implementation detail (file contents, contract wording, hook order) is the planner's.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase scope
- `.planning/ROADMAP.md` (Phase 1) — goal and success criteria
- `.planning/REQUIREMENTS.md` — WORK-01 to WORK-05, DOCS-01, DOCS-02

### Layout and packaging
- `knowledge/decisions/2026-12-22-uv-workspace.md` — virtual root, versions, tests
- `knowledge/decisions/2026-12-22-project-layout.md` — packages, names, wiring
- `knowledge/decisions/2026-12-22-hexagonal-architecture.md` — layers and import contracts
- `knowledge/decisions/2026-12-21-python-toolchain-targets.md` — tool choices
- `knowledge/standards/version-targets.md` — versions; poethepoet needs a row
- `knowledge/decisions/2026-12-22-dependencies-and-pinning.md` — ranges, lockfile, cooldown

### Checks
- `knowledge/decisions/2026-12-22-check-command.md` — poe tasks, checks on commit
- `knowledge/decisions/2026-12-22-python-code-style-and-checks.md` — Ruff, hooks, CI
- `knowledge/decisions/2026-12-22-commit-hooks.md` — the file checks already in place
- `knowledge/decisions/2026-12-22-python-testing.md` — layout, guards, doctests
- `knowledge/decisions/2026-12-22-python-async-testing.md` — pytest-asyncio strict
- `knowledge/decisions/2026-12-22-preferred-http-client.md` — aiohttp, the httpx ban
- `knowledge/decisions/2026-12-22-binary-assets.md` — Git LFS

### Research (decisions above win where they differ)
- `.planning/research/STACK.md`, `.planning/research/ARCHITECTURE.md`
- `.planning/research/PITFALLS.md` Pitfall 26 — LFS and hooks

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `prek.toml` — built-in file checks and the knowledge attribute hook; add the Python hooks as local hooks.
- `.gitattributes`, `docs/assets/kwatz.jpg` — the image is in LFS and shown by `README.md`; `pre-commit`, `pre-push`,
  and the `post-*` LFS hooks are installed in this clone. Most of WORK-04 is done; verify it, do not redo it.

### Established Patterns
- No Python code, `pyproject.toml`, or lockfile exists.

### Integration Points
- `TODO.md` "Once the Python project exists": the Python hooks and a setup step belong to this phase. commitizen and
  CI are listed there too and are not in the Phase 1 requirements.

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond the decisions above.

Open items for research and planning:
- Whether plain `uv sync` reaches every member of a virtual root (success criterion 1 says `uv sync`), or
  `--all-packages` or another setting is needed.
- hatch-vcs in a subdirectory with `<package>/v<version>` tags: the repository root, tag matching per package, and the
  version before any tag exists.
- The import contracts across seven packages, and a check for a package importing a member it does not declare.
- The LFS note in the roadmap about a JPEG named `.png` is out of date: the file is `kwatz.jpg`.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 01-workspace-and-guardrails*
*Context gathered: 2026-12-22*

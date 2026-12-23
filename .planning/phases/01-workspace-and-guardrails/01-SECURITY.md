---
phase: "01"
slug: "workspace-and-guardrails"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-23"
---

# Phase 01 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description |
|----------|-------------|
| PyPI to developer machine | Third-party packages are resolved, locked, and run |
| Git tags to package version | A tag name decides the version a build carries |
| Adapter packages to core | Code that will handle untrusted upstream content must not be pulled into the core |
| Test run to network | A test could reach a real service |
| Developer environment to test run | Real settings and credentials sit in environment variables |
| Source package to source package | Each will hold one upstream's credentials and untrusted content |
| Source packages to storage package | Untrusted upstream content will reach the disk only through a port of the core |
| CLI to server | The CLI acts only through the server, which is the single writer to the store |
| Package metadata to installed environment | What a package declares can differ from what happens to be installed |
| Working tree to commit | Unchecked code becomes history here |
| Clone to developer machine | Hooks and tasks from the repository run with the developer's rights |
| Agent-written record to owner's agreement | A record can claim an approval nobody gave |
| README to a new developer's machine | People run the commands they find there |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|---|---|---|---|---|---|---|
| T-01-01 | Tampering | `uv.lock`, first resolution | high | mitigate | Owner reviews the package list in Task 1; `exclude-newer = "3 days"`; the lockfile is committed and installs use `--locked` | closed |
| T-01-02 | Tampering | `[build-system] requires` | medium | mitigate | Every build requirement has a bounded range; build requirements are not in `uv.lock`, so the range is the only control | closed |
| T-01-03 | Spoofing | `tag-pattern` and `--match` in `packages/kwatz-core/pyproject.toml` | medium | mitigate | Only `kwatz-core/v*` tags set the version; the clean-clone command plants two other tags | closed |
| T-01-04 | Tampering | `[tool.importlinter]` contracts | medium | mitigate | Each contract has a test that plants a violation and expects that contract, by id, to break | closed |
| T-01-05 | Elevation of privilege | `kwatz_core` importing an adapter or a client library | medium | mitigate | `packages` and `core-no-outside-libraries` reject it, imports under `TYPE_CHECKING` included | closed |
| T-01-06 | Spoofing | Tests acting with a developer's credentials | medium | mitigate | `no_ambient_configuration` in `conftest.py` strips `KWATZ_` variables, proved by a planted one | closed |
| T-01-07 | Information disclosure | Tests sending data to an outside host | medium | mitigate | `--disable-socket` with loopback allowed only, proved by `test_network_is_blocked` | open — below high threshold (non-blocking) |
| T-01-08 | Spoofing | `tag-pattern` and `--match` copied from another package | medium | mitigate | Acceptance criteria forbid the copied name; plan 06 tests it for every package | closed |
| T-01-09 | Information disclosure | One source reaching another's client code | low | mitigate | The `packages` contract makes sources independent, with a rejected case per pair direction added here | closed |
| T-01-10 | Tampering | A source writing to storage directly, past the use cases | medium | mitigate | The `packages` contract keeps sources and storage independent; the rejected case uses an import inside a function | closed |
| T-01-11 | Elevation of privilege | A lower package importing the composition root | low | mitigate | `kwatz_server` is the top layer; a rejected case plants the import in storage | closed |
| T-01-12 | Tampering | `kwatz_cli` writing to the store past the server | medium | mitigate | `cli-is-a-client` forbids storage and the sources, with a rejected case | closed |
| T-01-13 | Tampering | An undeclared outside library in a package | medium | mitigate | `test_dependencies.py` runs deptry over every package (D-13), and a planted import proves it reports one | closed |
| T-01-14 | Repudiation | A package missing from the root settings escapes every contract | medium | mitigate | `test_root_settings_name_every_package` compares the directories with all five lists | closed |
| T-01-15 | Tampering | Hook entries in `prek.toml` | medium | mitigate | Local hooks only, run with `uv run --no-sync` from the locked environment; nothing is fetched at commit time | closed |
| T-01-16 | Denial of service | `setup` overwriting the Git LFS hooks, so that images no longer upload | medium | mitigate | LFS installs first, no `--force`, and the check compares the hook files after a second run | closed |
| T-01-17 | Repudiation | `git commit --no-verify` skips every check | low | accept | A local hook cannot prevent it; `uv run poe check` still finds the problem, and CI is listed in `TODO.md` | closed |
| T-01-18 | Repudiation | ADR statuses in `knowledge/decisions/` | medium | mitigate | New records stay drafts; the owner sets each status in the human check; the attributes script checks that file and index agree | closed |
| T-01-19 | Tampering | Skipping hooks for a failing-test commit | low | mitigate | D-17 allows it for `pytest` and `ty` only, and `DEVELOPMENT.md` states the limit; the next commit without the skip runs both over the whole tree | closed |
| T-01-SC | Tampering | uv installs | high | mitigate | Owner approved the 15 direct packages before any install; `uv.lock` committed, installs use `--locked` | closed |

Verified at ASVS level 1: each control was found in the code or configuration, and `uv run poe check` passes.

## Open and residual risks

- **T-01-07, open.** Only `socket.connect` is blocked. `connect_ex`, `sendto`, DNS lookups, subprocesses and collection-time code are not covered, and `--disable-socket` has no effect while `--allow-hosts` is set. The owner has not accepted this. It matters most before Phase 7 brings real credentials.
- **T-01-05, residual.** `importlib.import_module` gets past the package and core contracts. D-16 accepted that for the `httpx` ban only.

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---|---|---|---|---|
| AR-01-01 | T-01-17 | A local hook cannot stop `git commit --no-verify`; `uv run poe check` still finds the problem, and CI is in `TODO.md` | Disposition set in plan 01-07; not separately confirmed by the owner | 2026-12-23 |

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---|---|---|---|
| 2026-12-23 | 20 | 19 | 1 | orchestrator (L1) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-23

---
phase: 01-workspace-and-guardrails
verified: 2026-12-23T01:36:46Z
status: gaps_found
score: 22/27 must-haves verified
covered_files:
  - .planning/phases/01-workspace-and-guardrails/01-01-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-01-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-02-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-02-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-03-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-03-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-04-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-04-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-05-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-05-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-06-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-06-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-07-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-07-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-08-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-08-SUMMARY.md
  - .python-version
  - DEVELOPMENT.md
  - README.md
  - TODO.md
  - conftest.py
  - knowledge/decisions/2026-12-22-binary-assets.md
  - knowledge/decisions/2026-12-22-check-command.md
  - knowledge/decisions/2026-12-22-commit-hooks.md
  - knowledge/decisions/2026-12-22-http-client.md
  - knowledge/decisions/2026-12-22-project-layout.md
  - knowledge/decisions/2026-12-22-uv-workspace.md
  - knowledge/decisions/2026-12-23-cli-dependencies.md
  - knowledge/decisions/2026-12-23-failing-test-commits.md
  - knowledge/decisions/2026-12-23-guardrail-self-checks.md
  - knowledge/decisions/2026-12-23-httpx-ban-enforcement.md
  - knowledge/decisions/2026-12-23-import-contracts.md
  - knowledge/decisions/2026-12-23-package-versions.md
  - knowledge/decisions/2026-12-23-python-testing.md
  - knowledge/decisions/2026-12-23-ruff-markdown.md
  - knowledge/decisions/2026-12-23-undeclared-imports.md
  - knowledge/decisions/2026-12-23-workspace-dependency-ranges.md
  - knowledge/decisions/index.md
  - knowledge/log.md
  - knowledge/standards/version-targets.md
  - packages/kwatz-cli/pyproject.toml
  - packages/kwatz-cli/src/kwatz_cli/__init__.py
  - packages/kwatz-cli/src/kwatz_cli/py.typed
  - packages/kwatz-cli/tests/unit/test_package.py
  - packages/kwatz-core/pyproject.toml
  - packages/kwatz-core/src/kwatz_core/__init__.py
  - packages/kwatz-core/src/kwatz_core/domain/__init__.py
  - packages/kwatz-core/src/kwatz_core/py.typed
  - packages/kwatz-core/src/kwatz_core/use_cases/__init__.py
  - packages/kwatz-core/tests/unit/test_package.py
  - packages/kwatz-ingest-confluence-cloud/pyproject.toml
  - packages/kwatz-ingest-confluence-cloud/src/kwatz_ingest_confluence_cloud/__init__.py
  - packages/kwatz-ingest-confluence-cloud/src/kwatz_ingest_confluence_cloud/py.typed
  - packages/kwatz-ingest-confluence-cloud/tests/unit/test_package.py
  - packages/kwatz-ingest-github/pyproject.toml
  - packages/kwatz-ingest-github/src/kwatz_ingest_github/__init__.py
  - packages/kwatz-ingest-github/src/kwatz_ingest_github/py.typed
  - packages/kwatz-ingest-github/tests/unit/test_package.py
  - packages/kwatz-ingest-jira-cloud/pyproject.toml
  - packages/kwatz-ingest-jira-cloud/src/kwatz_ingest_jira_cloud/__init__.py
  - packages/kwatz-ingest-jira-cloud/src/kwatz_ingest_jira_cloud/py.typed
  - packages/kwatz-ingest-jira-cloud/tests/unit/test_package.py
  - packages/kwatz-server/pyproject.toml
  - packages/kwatz-server/src/kwatz_server/__init__.py
  - packages/kwatz-server/src/kwatz_server/py.typed
  - packages/kwatz-server/tests/unit/test_package.py
  - packages/kwatz-storage-filesystem/pyproject.toml
  - packages/kwatz-storage-filesystem/src/kwatz_storage_filesystem/__init__.py
  - packages/kwatz-storage-filesystem/src/kwatz_storage_filesystem/py.typed
  - packages/kwatz-storage-filesystem/tests/unit/test_package.py
  - prek.toml
  - pyproject.toml
  - scripts/check-knowledge-attributes.py
  - scripts/skill-drift.py
  - tests/functional/test_contracts.py
  - tests/functional/test_dependencies.py
  - tests/functional/test_guards.py
  - tests/functional/test_hooks.py
  - tests/functional/test_workspace.py
  - uv.lock
covered_digest: "v4:sha256:f7e50f88c045a3608ab30d28601551fec15520224806fc58aa57cc618e3f00e3"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
gaps:
  - truth: "One documented command runs lint, format, type check, import contracts, and tests, and a commit runs the same checks (WORK-03)"
    status: partial
    reason: "The command and ordinary commits work. A merge commit made without conflict runs no hook, so a broken import contract reached main in a scratch clone with nothing reported. Merging is how this project's work lands (8 merge commits in this phase), and there is no CI."
    artifacts:
      - path: "prek.toml"
        issue: "default_stages is pre-commit only, and no default_install_hook_types is set, so setup never installs a pre-merge-commit hook"
      - path: "tests/functional/test_hooks.py"
        issue: "The parity test does not look at hook stages, so it cannot notice this (WR-05)"
      - path: "README.md"
        issue: "'A commit runs the same checks' is not true of a merge commit"
      - path: "DEVELOPMENT.md"
        issue: "'A commit runs the same checks' is not true of a merge commit, and cherry-pick and rebase are not mentioned"
    missing:
      - "Set default_install_hook_types and default_stages to pre-commit and pre-merge-commit in prek.toml (tried in a scratch clone: the bad merge was then refused)"
      - "Make test_a_commit_runs_every_check require both stages"
      - "Run setup again in existing clones, the main checkout included, so that the second hook is installed"
      - "Say in DEVELOPMENT.md which paths stay unchecked until CI exists, such as cherry-pick and rebase"
  - truth: "A test run never sees the developer's own KWATZ_ settings"
    status: partial
    reason: "The guard is a function-scoped fixture. With KWATZ_PROBE set, code that ran at import time and a module-scoped fixture both read it. A lowercase kwatz_probe also stayed visible inside a test."
    artifacts:
      - path: "conftest.py"
        issue: "no_ambient_configuration runs per test and compares names with regard to case"
      - path: "tests/functional/test_guards.py"
        issue: "The canary covers an uppercase variable inside a test function only"
    missing:
      - "Remove the variables once in pytest_configure, before any test module or fixture loads, ignoring case"
      - "Extend the canary to an import-time read, a module-scoped fixture, and a lowercase name"
  - truth: "A test that opens a connection to an outside host fails at once"
    status: partial
    reason: "Only socket.connect is guarded. connect_ex and sendto to a host outside the allowed list were not stopped. asyncio.open_connection and socket.create_connection are stopped, so usual clients are covered. The adopted testing record says tests can never reach the network, and the project owner has not accepted the difference (T-01-07 is open)."
    artifacts:
      - path: "pyproject.toml"
        issue: "--allow-hosts guards socket.connect only, and --disable-socket has no effect beside it"
      - path: "knowledge/decisions/2026-12-23-python-testing.md"
        issue: "States the limit as a draft and says nobody has decided whether to close or accept it"
    missing:
      - "Either guard connect_ex and sendto too, each with a canary, or the project owner accepts the limit as an override and settles the draft record"
coincidental_reliance_items:
  - truth: "`uv run poe setup` turns a fresh clone into a working one: packages, LFS hooks, the image, and the prek hook"
    reason: undeclared-precondition
    harden: "The knowledge-attributes hook needs a system python3, which the README does not list. Without one, a commit that touches knowledge/ stops with 'No such file or directory'. Run the hook through `uv run --no-sync python`, or list python3 as a prerequisite."
---

# Phase 1: Workspace and Guardrails Verification Report

**Phase Goal:** A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Verified:** 2026-12-23T01:36:46Z, at commit `8ee0824`
**Status:** gaps_found
**Re-verification:** No, initial verification

The first two parts of the goal hold: a clean local clone installs and builds all seven packages. The third part holds
for ordinary commits, but not for merges, which is how work reaches `main` here. Two test guards also stop less than the
plan says. All three gaps are small.

**Context7 was not available to the verifier.** No statement below about how a library behaves was checked against
current documentation. Each rests on running the installed version: uv 0.14.0, prek 0.6.1, Git 2.56.1, pytest 9.2.0,
and pytest-socket 0.8.1.

All runs were in throwaway clones, since deleted. The main checkout was only read.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC). The rest come from the plans. Plan truths that restate a
criterion are merged into it.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | `uv sync --locked` exit 0, with 7 `kwatz-*` packages. With one tag per package and a stray `v9.9`, each took its own version. `uv build --all-packages --wheel` built 7 wheels |
| 2 | SC2: one command runs every check, and a commit runs the same checks | ✗ FAILED (partial) | `uv run poe check` exit 0, 58 passed. An ordinary commit runs all five. **A clean merge runs none:** see Gap 1 |
| 3 | SC3: a deliberate violation is rejected | ✓ VERIFIED | Commits with a source importing a source, the core importing an adapter, and a test importing `httpx` were all refused. The contract tests cover `httpx2` and `httpxyz` |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists `docs/assets/kwatz.jpg`, a valid JPEG, and the README links to it. A trace showed `git-lfs pre-push` running on a push. prek ran on commit |
| 5 | SC5: README explains setup, and the three records carry the owner's status | ✓ VERIFIED | Setup is under Contributing. Workspace and layout are `provisional`, commit hooks `adopted`, as `knowledge/log.md` records for 2026-12-22 |
| 6 | The owner approved the package list before anything was locked | ? UNCERTAIN | Only agent-written records say so (01-01-SUMMARY, `version-targets.md`). See human check 4 |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Both contract cases pass |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | `core-imports-pydantic` passes. The contract names six libraries |
| 9 | Adapters and the server declare Kwatz packages with `~=`, and the built package carries it | ✓ VERIFIED | Wheel metadata: one requirement per adapter, five for the server |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Both contract cases pass |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | The import was planted in each of the five packages, and in the CLI. All rejected |
| 12 | The server may import every adapter | ✓ VERIFIED | Core and all four adapters planted. All allowed |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✗ FAILED (partial) | See Gap 2 |
| 14 | A test that opens a connection to an outside host fails at once | ✗ FAILED (partial) | See Gap 3 |
| 15 | If the network guard or runtime type checks stop working, a test fails | ✓ VERIFIED | With each guard switched off, its canary failed |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | All 21 directories hold a tracked file |
| 17 | A package forgotten in the root settings fails a test | ✓ VERIFIED | An eighth package failed two workspace tests |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | Five rejected cases and one allowed case pass |
| 19 | An undeclared import fails a test | ✓ VERIFIED | deptry tests pass, with two planted imports reported |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Refused without it. Accepted with it, with Ruff and the contracts still running |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | An added task gave `assert ['extra'] == []` |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | A clone holding an LFS pointer got the image, packages, and hooks. It relies on a system `python3` |
| 23 | Running setup again changes nothing | ✓ VERIFIED | Hook files had the same checksum after the second run, and the tree was clean |
| 24 | A newcomer can set up a clone and run every check from the README alone | ? UNCERTAIN | The commands work on a local clone. The README's GitHub URL still serves `aad1b87`, which has no `pyproject.toml`. See human check 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | ✓ VERIFIED | Ten records dated 2026-12-23: four provisional, six draft. The strict validator reports 0 errors and 0 warnings |
| 26 | The ranges record says uv does not check them, and builds on the dependencies record | ✓ VERIFIED | Read in `2026-12-23-workspace-dependency-ranges.md` |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |

**Score:** 22/27 truths verified (0 present, behavior-unverified). 3 failed in part, 2 uncertain.

### Prohibitions

Both are judgment-tier. The verdicts here are not authoritative: **unverified-prohibition, human review recommended**
(human check 3).

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | Held | Neither appears in `packages/`, `tests/`, `scripts/`, `conftest.py`, or the root settings |
| No record shows a status, reason, or approval the owner did not give | Appears held | The six drafts say the owner has not been asked. The four provisional ones cite D-13 to D-17 and say the reasons were not stated |

### Required Artifacts

`verify.artifacts` passed for every plan, 23 of 23. All are substantive and wired. The packages hold only docstrings,
which the phase intends and the README states.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `pyproject.toml`, `uv.lock` | Workspace, tools, contracts, tasks | ✓ VERIFIED | 5 contracts kept; `uv lock --check` exit 0 |
| `packages/*/pyproject.toml` (7) | Metadata and own tag series | ✓ VERIFIED | All build |
| `tests/functional/*.py` (5) | Proof that the rules hold | ✓ VERIFIED | Run by `poe check` and the hooks |
| `conftest.py` | Settings guard | ⚠️ PARTIAL | Works for each test function only (Gap 2) |
| `prek.toml` | Every check on commit | ⚠️ PARTIAL | Not on merge commits (Gap 1) |
| `README.md`, `DEVELOPMENT.md`, `version-targets.md` | Setup, how to work, versions | ✓ VERIFIED | One sentence is inaccurate for merges (Gap 1) |

### Key Link Verification

`verify.key-links` passed for every plan, 17 of 17.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| Root settings | Seven packages | Workspace members and contract lists | ✓ WIRED | A forgotten package fails a test |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ⚠️ PARTIAL | Wired for `pre-commit`, not for `pre-merge-commit` |
| `test_hooks.py` | `prek.toml` | Reads both files | ✓ WIRED | Compares tool names only (WR-05) |
| README | `setup`, `check`, the image | Commands and link | ✓ WIRED | Commands run |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Full check in a clone | `poe check` | exit 0, 58 passed, 5 contracts kept | ✓ PASS |
| All hooks | `prek run --all-files` | 17 passed | ✓ PASS |
| Commit with a source importing a source | `git commit` | Refused, `import contracts` Failed | ✓ PASS |
| Merge of two branches that each pass | `git merge --no-ff` | Merged with no hook run; `lint-imports` then showed 1 broken | ✗ FAIL |
| The same merge with the proposed fix | `git merge --no-ff` | Refused, `import contracts` Failed | ✓ PASS |
| `KWATZ_PROBE` at import time and in a module fixture | probe test | Visible in both | ✗ FAIL |
| `connect_ex` and `sendto` to 127.0.0.2, not an allowed host | probe test | Neither stopped | ✗ FAIL |
| `asyncio.open_connection` and `socket.create_connection`, same host | probe test | Both stopped | ✓ PASS |

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs of the phase are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 18. A merge escapes them until the next check |
| WORK-03 | 01, 03, 07 | One command, and the same from the commit hooks | ✗ BLOCKED (partial) | Gap 1. Marked complete in `REQUIREMENTS.md` |
| WORK-04 | 07, 08 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truth 4 |
| WORK-05 | 01, 06 | No `httpx` or fork; aiohttp for outbound HTTP | ✓ SATISFIED for this phase | The ban works. The aiohttp half belongs to Phase 4, as the roadmap and `REQUIREMENTS.md` say |
| DOCS-01 | 08 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4 and 5. Clarity is human check 1 |
| DOCS-02 | 08 | Lasting decisions are recorded | ✓ SATISFIED for this phase | Truth 25. Six drafts wait for the owner |

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16 of 16). The gate matches text and does not see
that D-09, "every commit", fails for merge commits.

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02, WORK-05 | 28 | 0 | No | Behavioral | Strong: each case names the contract it breaks |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 9 | 0 | No | Value | Good, but see WR-08 |
| `test_guards.py` | WORK-03 | 4 | 0 | No | Behavioral | Narrower than the truths it stands for (Gaps 2 and 3) |
| `test_hooks.py` | WORK-03 | 1 | 0 | No | Value | Weak: tool names only (WR-05) |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 1 (WARNING, `test_hooks.py`).

### Review Findings Judged Against the Goal

The question was whether any of the nine open warnings defeats "rely on the agreed rules being enforced automatically".
WR-01 does. WR-07 breaks a plan truth. The others weaken a guard or its upkeep, and break no must-have.

| Finding | Checked here | Severity | Judgment |
| --- | --- | --- | --- |
| WR-01 merges run no check | Reproduced | 🛑 Blocker | Gap 1 |
| WR-02 hook needs a system `python3` | Reproduced | ⚠️ Warning | Fails loudly, for commits that touch `knowledge/`. Listed under `coincidental_reliance_items` |
| WR-03 wrong `type` skips the decision checks | Reproduced (exit 0) | ⚠️ Warning | A real hole in the ADR status rule. The script predates this phase, and no must-have covers it |
| WR-04 frontmatter cut at any `---` | Not rerun | ⚠️ Warning | Same script |
| WR-05 parity test accepts a weakened hook | Reproduced | ⚠️ Warning | The planned case, a forgotten check, is caught. Fix with Gap 1 |
| WR-06 `uv run` refreshes a stale lock before `--locked` | Reproduced | ⚠️ Warning | `--locked` in `setup` cannot refuse a stale lock when run as documented. The security register relies on it (T-01-01, T-01-SC) |
| WR-07 settings guard is too narrow | Reproduced | 🛑 Blocker | Gap 2 |
| WR-08 a leftover directory fails every commit | Reproduced (4 tests fail) | ⚠️ Warning | Fails on the safe side, with an unclear cause |
| WR-09 `skill-drift.py` misses a skill with no source | Not rerun | ⚠️ Warning | Outside this phase's goal |

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `TODO`, `noqa`, or `type: ignore` in the phase's Python or TOML files. No stubs beyond the
intended package skeletons.

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| `prek.toml` | 11 | `default_stages` is `pre-commit` only | 🛑 Blocker | Gap 1 |
| `conftest.py` | 16 | Function-scoped, case-sensitive guard | 🛑 Blocker | Gap 2 |
| `.git/hooks/pre-commit` (main checkout, not tracked) | - | Runs a separately installed prek 0.5.3, not the locked 0.6.1 | ℹ️ Info | The hooks do run. Running setup there again may change it |

### Human Verification Required

These do not go away when the gaps are closed.

#### 1. The README, from GitHub

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment. `main` is 67 commits ahead of `origin/main`, and until it is pushed the documented steps fail for anyone else.

#### 2. ADR status of the six drafts

**Test:** Read each record that this phase left as a draft. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

- `2026-12-23-httpx-ban-enforcement.md`
- `2026-12-23-import-contracts.md`: a dynamic import escapes the package and core rules, accepted so far for `httpx` only
- `2026-12-23-package-versions.md`
- `2026-12-23-ruff-markdown.md`
- `2026-12-23-guardrail-self-checks.md`: Ruff can rewrite Python files that Git does not track
- `2026-12-23-python-testing.md`: the network guard's limit (Gap 3)

#### 3. The two prohibitions

**Test:** Confirm that the `httpx` ban has no escape you did not agree to, and that no record claims an approval or reason you did not give.
**Expected:** Both hold.
**Why human:** Both are judgment-tier, and only the owner knows what the owner approved.

#### 4. Approval of the package list

**Test:** Confirm that you approved the 15 direct packages, deptry included, before the first lock.
**Expected:** Yes.
**Why human:** The only evidence is written by agents.

### Gaps Summary

**Gap 1: merges reach `main` unchecked (WR-01).** Two branches each passed every hook. One added a contract, the other an
import that breaks it. `git merge --no-ff` then succeeded with no hook run and left a broken contract. The next ordinary
commit was refused, because the hooks check the whole tree. So the problem surfaces late and blames the wrong commit,
and a merge that is pushed first goes out broken. The accepted risk T-01-17 covers `--no-verify` only.

**Gaps 2 and 3: the test guards stop less than the plan says.** They share one cause: the canaries test one path each,
and the truths claim all paths. Nothing leaks today, because no settings class, credential, or network client exists.
No later phase in the roadmap picks this up, so neither is deferred. Phase 2 can be built without them, but they should
be closed before real credentials arrive in Phase 7.

**Gap 3 looks intentional.** `DEVELOPMENT.md` and a draft record state the limit, and the usual clients are stopped. If
the owner accepts it, no code is needed. Add this to the frontmatter above:

```yaml
overrides:
  - must_have: "A test that opens a connection to an outside host fails at once"
    reason: "{why stopping socket.connect only is enough}"
    accepted_by: "{name}"
    accepted_at: "{ISO timestamp}"
```

---

_Verified: 2026-12-23T01:36:46Z_
_Verifier: Claude (gsd-verifier)_

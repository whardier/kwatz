---
phase: 01-workspace-and-guardrails
verified: 2026-12-23T06:08:55Z
status: gaps_found
score: 41/45 must-haves verified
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
  - .planning/phases/01-workspace-and-guardrails/01-09-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-09-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-10-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-10-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-11-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-11-SUMMARY.md
  - .planning/phases/01-workspace-and-guardrails/01-12-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-12-SUMMARY.md
  - .python-version
  - DEVELOPMENT.md
  - README.md
  - TODO.md
  - conftest.py
  - docs/assets/kwatz.jpg
  - knowledge/decisions/2026-12-22-binary-assets.md
  - knowledge/decisions/2026-12-22-check-command.md
  - knowledge/decisions/2026-12-22-commit-hooks.md
  - knowledge/decisions/2026-12-22-http-client.md
  - knowledge/decisions/2026-12-22-project-layout.md
  - knowledge/decisions/2026-12-22-uv-workspace.md
  - knowledge/decisions/2026-12-23-cli-dependencies.md
  - knowledge/decisions/2026-12-23-commit-hooks.md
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
covered_digest: "v4:sha256:e39b052799819362a689cbc4b5215e8eab544c5baaf68ea70fa76a2bcbd01301"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
re_verification:
  previous_status: gaps_found
  previous_score: 35/39
  gaps_closed:
    - "A check of `uv run poe check` that runs on commits but not on merges, or that covers less than its task there, fails a test"
  gaps_remaining: []
  regressions: []
gaps:
  - truth: "With DEVELOPMENT.md alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes"
    status: partial
    reason: "Holds when Ruff rewrote files that the merge changed. It does not hold when the merge changes Ruff's settings, because Ruff then rewrites files outside the merge. A merge that only set line-length to 80 was refused; `git merge --abort` succeeded and left 8 rewritten files behind, and `uv run poe check` failed. The guide speaks only of files marked in both columns (MM, AM, RM), and these are marked ` M`, like the reader's own edits. A file that held an own edit ended up with both. The rules stay enforced, so this fails on the safe side."
    artifacts:
      - path: "DEVELOPMENT.md"
        issue: "The paragraph on `git merge --abort` leaves out files that Ruff rewrote outside the merge (WR-12), and which name to restore for a renamed file (IN-09)"
      - path: "knowledge/decisions/2026-12-23-commit-hooks.md"
        issue: "The same omission, in the draft record"
    missing:
      - "Say that a merge which changes Ruff's settings or version can also rewrite files outside the merge, that they show as ` M` and survive the abort, and that each is looked at with `git diff <file>` and restored by name when it holds only Ruff's changes"
      - "Advise committing or stashing own work before such a merge, because Ruff's changes and one's own can end up in the same file"
      - "For `RM`, say to use the name after the arrow"
coincidental_reliance_items:
  - truth: "`uv run poe setup` turns a fresh clone into a working one: packages, LFS hooks, the image, and the prek hook"
    reason: undeclared-precondition
    harden: "The knowledge-attributes hook needs a system python3, which the README does not list. Run the hook through `uv run --no-sync python`, or list python3 as a prerequisite (WR-02)."
---

# Phase 1: Workspace and Guardrails Verification Report

**Phase Goal:** A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Verified:** 2026-12-23T06:08:55Z, at commit `b59a266`
**Status:** gaps_found
**Re-verification:** Yes, after gap-closure plan 01-12

The gap from the last report is closed: 19 different edits that weaken a hook, a check, or the setup task each fail a
test now. The roadmap's success criteria hold, apart from what only a person can judge.

One new gap remains, in the documentation. Plan 12 promises that the guide leads out of a merge that was refused after
Ruff rewrote a file. It does so for files of the merge, and not for files outside it. No rule goes unenforced because of
it. The project owner can also accept it as it is; see the Gaps Summary.

All runs that commit, merge, or change a file were in scratch clones, made from the local repository and not from GitHub.
The main checkout was only read, apart from this report.

**Library documentation:** Context7 was used for prek (`/j178/prek`) and Git (`/git/htmldocs`). It confirms that prek
appends file names unless `pass_filenames` is false, what `env` and `default_env` do, and that `git merge` runs
`pre-merge-commit`. Other statements about tools rest on running the installed versions.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC). Truths 1 to 39 keep their earlier numbers, and 40 to 45 come from
plan 12. Its first truth is number 30. "Unchanged" means that the files behind a truth have not changed since the last
report; the tests that cover them were run again and pass.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | 7 `kwatz-*` packages installed in a fresh clone, and 7 wheels built |
| 2 | SC2: one command runs every check, and a commit runs the same checks, a merge commit included | ✓ VERIFIED | `uv run poe check`: exit 0, 81 passed, 5 contracts kept. All five checks ran on a commit and on a merge |
| 3 | SC3: a deliberate violation is rejected | ✓ VERIFIED | Real commits refused: the core importing an adapter, a source importing a source, `httpx` in the server, `httpxyz` in a test |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists the image, a valid JPEG. LFS and prek hooks are installed by setup in a clone, and present in the main checkout |
| 5 | SC5: README explains setup, and the three records carry the owner's status | ✓ VERIFIED | Workspace and layout are `provisional`, commit hooks `adopted` |
| 6 | The owner approved the package list before anything was locked | ? UNCERTAIN | Only agent-written records say so. Human check 4 |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Contract cases pass |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | Contract case passes |
| 9 | Adapters and the server declare Kwatz packages with `~=` | ✓ VERIFIED | Unchanged |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Contract cases pass |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | Unchanged |
| 12 | The server may import every adapter | ✓ VERIFIED | Unchanged |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✓ VERIFIED | Unchanged. Its canaries pass |
| 14 | A test that opens a connection to an outside host fails at once | ? UNCERTAIN | True for every Python socket call that takes an address (truth 33), and not for a subprocess, among others. Whether that is enough is the owner's decision. Human check 5 |
| 15 | If the network guard or runtime type checks stop working, a test fails | ✓ VERIFIED | Audit hook taken out again: 5 failed, 1 error |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | Unchanged |
| 17 | A package forgotten in the root settings fails a test | ✓ VERIFIED | A leftover package directory failed 4 tests |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | Contract cases pass |
| 19 | An undeclared import in a package fails a test | ✓ VERIFIED | deptry tests pass |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Commit went in; `ty` and `pytest` Skipped, Ruff and the contracts Passed |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | Added a sixth check: the parity test failed |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | Run in a fresh clone this time: exit 0, packages, image, LFS hooks, and both prek hooks. It relies on a system `python3` |
| 23 | Running setup again changes nothing, and the LFS hooks stay | ✓ VERIFIED | Run a second time: hook files and Git settings identical |
| 24 | A newcomer can set up a clone and run every check from the README alone | ? UNCERTAIN | The commands work. `main` is 112 commits ahead of `origin/main`, so the README's own URL does not serve this work yet. Human check 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | ✓ VERIFIED | 12 records dated 2026-12-23: four provisional, eight draft. The strict validator reports 0 errors and 0 warnings |
| 26 | The ranges record says uv does not check them | ✓ VERIFIED | Unchanged |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |
| 28 | A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean | ✓ VERIFIED | Refused, HEAD unchanged, abort exit 0, clean tree |
| 29 | A merge that changes dependencies is checked with the packages of the merged lockfile | ✓ VERIFIED | Unchanged. In a trial, the merge installed the branch's package before the tests ran |
| 30 | A check that runs on commits but not on merges, or that covers less than its task there, fails a test | ✓ VERIFIED | 17 edits to the hooks, the file settings, or the tasks, each noticed. **Was the gap** |
| 31 | `DEVELOPMENT.md` says which ways of adding a commit run no check | ✓ VERIFIED | `git am` is there now |
| 32 | The hook change has its own draft record, and the adopted one is unedited | ✓ VERIFIED | The 2026-12-22 record was last changed that day |
| 33 | `connect`, `connect_ex`, `sendto`, and `sendmsg` reach only the allowed hosts, for the whole run | ✓ VERIFIED | Unchanged. All 19 guard tests pass |
| 34 | Each of these guards has a test that fails when the guard is gone | ✓ VERIFIED | As truth 15. No canary covers IPv6 alone (IN-05) |
| 35 | Tests can still use sockets on 127.0.0.1 and ::1 | ✓ VERIFIED | Unchanged |
| 36 | The draft record and the guide say what the guards stop and what they do not, and that nobody has accepted the rest | ✓ VERIFIED | Both read |
| 37 | In the main checkout, Git runs every check before a merge commit | ✓ VERIFIED | `git hook list pre-merge-commit` shows prek's hook |
| 38 | The Git LFS hooks of the main checkout are still in place | ✓ VERIFIED | All four files call `git lfs` |
| 39 | The commit hook in the main checkout runs the prek that `uv.lock` names | ✓ VERIFIED | It names `.venv/bin/prek`, which is 0.6.1 |
| 40 | Each change found to weaken a hook has a test case, which fails when the comparison stops noticing it | ✓ VERIFIED | Removed each of the seven conditions from the test in turn: the matching case failed every time |
| 41 | A setup task that no longer runs plain `prek install` fails a test | ✓ VERIFIED | Step deleted, and step narrowed with `--hook-type`: both noticed |
| 42 | The test module says what the comparison cannot see | ✓ VERIFIED | The docstring names `SKIP`, `PREK_SKIP`, `PYTEST_ADDOPTS`, `--no-verify`, missing hooks, and tool settings |
| 43 | With `DEVELOPMENT.md` alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes | ✗ FAILED (partial) | Works for files of the merge. See the gap below |
| 44 | `DEVELOPMENT.md` says that an aborted merge leaves its packages installed, and that `uv sync --locked` puts that right | ✓ VERIFIED | It does, and the behavior is as described: installed after the abort and after `uv run`, gone after the sync |
| 45 | `DEVELOPMENT.md` names `git am` among the commands that run no check | ✓ VERIFIED | Also with `--continue` |

**Score:** 41/45 truths verified (0 present, behavior-unverified). 1 failed in part, 3 uncertain.

### Prohibitions

All are judgment-tier. The verdicts here are not authoritative: **unverified-prohibition, human review recommended**
(human check 3).

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | Held | Neither appears in the code, tests, or settings |
| No record shows a status, reason, or approval the owner did not give | Appears held | All eight drafts are still drafts, and plan 12's log entries say the owner has not been asked |
| No text says that tests can never reach the network, or that a limit is accepted | Held for what this phase wrote | The adopted testing record still says "can never reach the network". It is older, and the draft says that this is too much |
| Setup was not run in the main checkout before the owner said so | Appears held | `01-11-SUMMARY.md` says the owner replied "run it" |
| The guide offers no command that discards the reader's unstaged changes without saying so | Held | It says what `git restore <file>` discards, and warns against `git restore .` |

### Advisory (New Scope, Unevidenced)

None. Every finding below was reproduced, or is marked as not rerun.

### Required Artifacts

`verify.artifacts` passed for all 12 plans, 35 of 35. The packages hold only docstrings, which the phase intends and the
README states.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | Proof that commits and merges run every check in full | ✓ VERIFIED | 9 tests |
| `DEVELOPMENT.md` | The way out of a refused merge, and what stays unchecked | ⚠️ PARTIAL | The gap |
| `knowledge/decisions/2026-12-23-commit-hooks.md` | The limits of an aborted merge, as a draft | ⚠️ PARTIAL | The gap |
| `knowledge/decisions/2026-12-23-guardrail-self-checks.md` | Which hook settings the test allows, as a draft | ✓ VERIFIED | Names `args`, `env`, and `default_env` |
| `prek.toml`, `pyproject.toml`, `uv.lock`, `conftest.py`, `packages/*` | Workspace, contracts, tasks, hooks, guards | ✓ VERIFIED | Unchanged |

### Key Link Verification

`verify.key-links` passed for all 12 plans, 25 of 25.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ✓ WIRED | At `pre-commit` and `pre-merge-commit` |
| `setup` task | `prek.toml` | `prek install` reads `default_install_hook_types` | ✓ WIRED | Both hooks were installed in a fresh clone |
| `test_hooks.py` | `prek.toml` | Reads every hook and the file's own settings | ✓ WIRED | Was PARTIAL |
| `test_hooks.py` | `pyproject.toml` | Reads `[tool.poe]` | ✓ WIRED | From the tasks to the hooks only (WR-14) |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Setup in a fresh clone, twice | `uv run poe setup` | exit 0 both times, second run changed nothing | ✓ PASS |
| Full check | `uv run --no-sync poe check` | exit 0, 81 passed | ✓ PASS |
| All hooks | `prek run --all-files` | none failed | ✓ PASS |
| Six deliberate violations | `git commit` | All refused, HEAD unchanged | ✓ PASS |
| Clean change, and a good merge | `git commit`, `git merge --no-ff` | Both went in | ✓ PASS |
| 19 weakening edits, both from the last report among them | `pytest test_hooks.py` | All noticed | ✓ PASS |
| Refused merge, Ruff rewrote a file of the merge | The guide's steps | Undone, own edit in `TODO.md` kept | ✓ PASS |
| Refused merge that sets `line-length = 80` | The guide's steps, then `uv run poe check` | 8 files left rewritten, check fails | ✗ FAIL (the gap) |
| Aborted merge that adds a package | The guide's steps, then an unrelated commit | Commit refused, 4 tests fail | ✗ FAIL (WR-13) |
| `test` dropped from `check`, or `check = []` | `pytest test_hooks.py` | 9 passed | ✗ FAIL (WR-14) |

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned. `REQUIREMENTS.md` still shows all
seven as unchecked, with "Gaps Found" in the traceability table.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 18 |
| WORK-03 | 01, 03, 07, 09, 10, 11, 12 | One command, and the same from the commit hooks | ✓ SATISFIED | Truths 2, 30, 37 |
| WORK-04 | 07, 08, 11 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truths 4, 22, 38 |
| WORK-05 | 01, 06 | No `httpx` or fork; aiohttp for outbound HTTP | ✓ SATISFIED for this phase | The ban works. The aiohttp half belongs to Phase 4 |
| DOCS-01 | 08, 09, 10 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4, 5. Clarity is human check 1 |
| DOCS-02 | 08, 09, 10, 12 | Lasting decisions are recorded | ✓ SATISFIED for this phase | Truth 25. The drafts wait for the owner |

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16 of 16).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02, WORK-05 | 28 | 0 | No | Behavioral | Strong |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 9 | 0 | No | Value | Good, but see WR-13 |
| `test_guards.py` | WORK-03 | 19 | 0 | No | Behavioral | Strong. IPv6 has no canary (IN-05) |
| `test_hooks.py` | WORK-03 | 9 | 0 | No | Value | Strong in one direction (WR-14). Two conditions have no case (IN-08) |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 0.

### Review Findings Judged Against the Goal

| Finding | Checked here | Severity | Judgment |
| --- | --- | --- | --- |
| WR-12 the way out leaves Ruff's rewrites of other files | Reproduced, with and without an own edit | 🛑 Blocker | The gap: plan 12 promised this way out |
| WR-13 after an aborted merge that adds a package, every commit fails | Reproduced, 4 tests fail | ⚠️ Warning | Fails on the safe side, and no must-have covers it. The errors name a package that is no longer there, and `git status` shows nothing. Same cause as WR-08 |
| WR-14 a check can be dropped from `uv run poe check` unnoticed | Reproduced, both edits | ⚠️ Warning | The command holds all five checks today, and the hooks would still run the dropped one. The must-haves cover the other direction only |
| WR-06 `uv run` refreshes a stale lock before `--locked` | Reproduced | ⚠️ Warning | `uv.lock` was rewritten without a message |
| WR-02, WR-03, WR-04, WR-09 | Files unchanged, not rerun | ⚠️ Warning | No must-have covers them. For WR-02 see `coincidental_reliance_items` |
| IN-08 two conditions of the parity test have no case | Reproduced | ℹ️ Info | The conditions themselves are right |
| IN-09 the guide does not say which name to restore for `RM` | Reproduced | ℹ️ Info | The old name gives an error, the new one works. Part of the gap's fix |

WR-01, WR-05, WR-07, WR-10, IN-06, and IN-07 are fixed, and WR-11 is documented as planned.
`01-REVIEW-DISPOSITION.md` still lists all of them as open.

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `noqa`, or `type: ignore` in the Python and TOML files. No skipped tests, and no stubs beyond the
intended package skeletons.

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| `DEVELOPMENT.md` | 62-66 | Way out of a refused merge covers one of two cases | 🛑 Blocker | The gap |
| `tests/functional/test_hooks.py` | 47-66 | Compared in one direction only | ⚠️ Warning | WR-14 |
| `tests/functional/test_workspace.py`, `test_dependencies.py` | 17, 18 | Every directory under `packages/` counts as a package | ⚠️ Warning | WR-13, WR-08 |

### Human Verification Required

These do not go away when the gap is closed. Nothing here has been answered or accepted.

#### 1. The README, from GitHub

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment. Until `main` is pushed, the documented steps do not get this work for anyone else.

#### 2. ADR status of the drafts

**Test:** Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

- `2026-12-23-commit-hooks.md`: new text since the last report. A merge runs the branch's code before the merge commit exists (T-01-22). Cherry-pick, revert, rebase, `git am`, and merges on GitHub run no check (T-01-23). An aborted merge leaves its packages installed (T-01-32)
- `2026-12-23-guardrail-self-checks.md`: new text since the last report. Ruff can rewrite Python files that Git does not track
- `2026-12-23-httpx-ban-enforcement.md`
- `2026-12-23-import-contracts.md`: a dynamic import escapes the package and core rules, accepted so far for `httpx` only
- `2026-12-23-package-versions.md`
- `2026-12-23-ruff-markdown.md`
- `2026-12-23-python-testing.md`: see check 5

An eighth draft, `2026-12-23-agent-documentation-access.md`, is about GSD's tools and came from outside the phase's plans.
It waits for you too.

T-01-33 is in `01-SECURITY.md` only: someone stuck in a refused merge can discard their own work. It needs an answer as
well.

#### 3. The prohibitions

**Test:** Confirm the five rows of the Prohibitions table.
**Expected:** All five hold.
**Why human:** All are judgment-tier, and only the owner knows what the owner approved.

#### 4. Approval of the package list

**Test:** Confirm that you approved the 15 direct packages, deptry included, before the first lock.
**Expected:** Yes.
**Why human:** The only evidence is written by agents.

#### 5. What a test can still do to reach the outside

**Test:** Read "Consequences" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up.
**Expected:** You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, "ok", or "pass" accepts nothing: a limit you did not name stays open.
**Why human:** Only the project owner can accept a risk.

The six limits, as `01-10-SUMMARY.md` numbers them:

1. A DNS lookup of an outside name
2. A subprocess
3. A library that opens connections without Python's `socket` module
4. A refused call whose error a library swallows, so that the test passes. Nothing is sent
5. A `conftest.py` that pytest imports before the guards are set, such as `tests/conftest.py`. None exists today
6. A Unix socket

### Gaps Summary

**The guide's way out of a refused merge misses one case (WR-12).** The hooks run Ruff over the whole tree. When a merge
changes Ruff's own settings, Ruff rewrites files that the merge does not touch, and the abort keeps them. The plan's own
measure for this truth is that only the reader's own edit differs from HEAD afterwards. Here, 8 other files did. Restoring
them by name made `uv run poe check` pass again. No later phase in the roadmap picks this up, so it is not deferred.

The fix is a few sentences in `DEVELOPMENT.md` and in the draft record. Two small code changes belong in the same round,
because they concern the same page and the same test. The code review tried both:

- WR-13: count a directory under `packages/` only when it holds a `pyproject.toml`, in `test_workspace.py` and
  `test_dependencies.py`. This also closes WR-08
- WR-14 and IN-08: compare the hooks and `check` in both directions, and add the two missing cases

If the project owner would rather leave the guide as it is, this entry in the frontmatter closes the gap without a change.
Only the owner can decide that. The phase then still waits for the five human checks.

```yaml
overrides:
  - must_have: "With DEVELOPMENT.md alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes"
    reason: "{why covering the files of the merge is enough}"
    accepted_by: "{name}"
    accepted_at: "{ISO timestamp}"
```

---

_Verified: 2026-12-23T06:08:55Z_
_Verifier: Claude (gsd-verifier)_

---
phase: 01-workspace-and-guardrails
verified: 2026-12-23T07:44:50Z
status: human_needed
score: 49/52 must-haves verified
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
  - .planning/phases/01-workspace-and-guardrails/01-13-PLAN.md
  - .planning/phases/01-workspace-and-guardrails/01-13-SUMMARY.md
  - .python-version
  - DEVELOPMENT.md
  - README.md
  - TODO.md
  - conftest.py
  - docs/assets/kwatz.jpg
  - knowledge/decisions/2026-12-22-binary-assets.md
  - knowledge/decisions/2026-12-22-check-command.md
  - knowledge/decisions/2026-12-22-commit-hooks.md
  - knowledge/decisions/2026-12-22-preferred-http-client.md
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
covered_digest: "v4:sha256:23a816e0e8a9ee1072fd8a9d70259e02df49bd832256bb171f1bd6208007a4aa"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
re_verification:
  previous_status: gaps_found
  previous_score: 41/45
  gaps_closed:
    - "With DEVELOPMENT.md alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes"
  gaps_remaining: []
  regressions: []
coincidental_reliance_items:
  - truth: "`uv run poe setup` turns a fresh clone into a working one: packages, LFS hooks, the image, and the prek hook"
    reason: undeclared-precondition
    harden: "The knowledge-attributes hook needs a system python3, which the README does not list. Run the hook through `uv run --no-sync python`, or list python3 as a prerequisite (WR-02)."
human_verification:
  - test: "Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory."
    expected: "The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet."
    why_human: "Whether a page is clear to a newcomer is a judgment. Until `main` is pushed, the documented steps do not get this work for anyone else."
  - test: "Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted."
    expected: "Each record says what you decided, and carries the status you gave it."
    why_human: "Only the project owner moves a decision to another ADR status."
  - test: "Confirm the five rows of the Prohibitions table in this report."
    expected: "All five hold."
    why_human: "All are judgment-tier, and only the owner knows what the owner approved."
  - test: "Confirm that you approved the 15 direct packages, deptry included, before the first lock."
    expected: "Yes."
    why_human: "The only evidence is written by agents."
  - test: "Read \"Consequences\" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up."
    expected: "You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, \"ok\", or \"pass\" accepts nothing: a limit you did not name stays open."
    why_human: "Only the project owner can accept a risk."
---

# Phase 1: Workspace and Guardrails Verification Report

**Phase Goal:** A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Verified:** 2026-12-23T07:44:50Z, at commit `72e6d9c`
**Status:** human_needed
**Re-verification:** Yes, after gap-closure plan 01-13

The last gap is closed, and no blocker is left. Everything that can be checked without a person holds. The phase now
waits for the project owner: five checks are open, and none of them has been answered.

Three warnings concern the tests of plan 13. All were reproduced, and none lets a broken rule through today. See
"Findings Judged Against the Goal".

All runs that commit, merge, or change a file were in scratch clones, made from the local repository and not from GitHub.
The main checkout was only read, apart from this report.

**Library documentation:** Context7 was used for Git (`/git/htmldocs`) and prek (`/j178/prek`), for how hooks are
registered and listed. Other statements about tools rest on running the installed versions: Git 2.56.1, prek 0.6.1, and
the uv and Ruff that the lockfile and settings name.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC). Truths 1 to 45 keep their earlier numbers. Truth 43 has the wider
wording of plan 13, and 46 to 52 come from that plan. "Unchanged" means that the files behind a truth have not changed
since the last report. The test suite, which passes, was run again; other trials for these truths were not.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | 7 `kwatz-*` packages installed in a fresh clone, and 7 wheels built |
| 2 | SC2: one command runs every check, and a commit runs the same checks, a merge commit included | ✓ VERIFIED | `uv run poe check`: exit 0, 85 passed, 5 contracts kept. All five checks ran on a merge commit too |
| 3 | SC3: a deliberate violation is rejected | ✓ VERIFIED | Real commits refused: the core importing an adapter, a source importing a source, `httpx`, `httpx2`, and `httpxyz` in the server, `httpx` in a test |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists the image, a valid JPEG. Setup installs the LFS and prek hooks in a clone, and both are present in the main checkout |
| 5 | SC5: README explains setup, and the three records carry the owner's status | ✓ VERIFIED | Workspace and layout are `provisional`, commit hooks `adopted` |
| 6 | The owner approved the package list before anything was locked | ? UNCERTAIN | Only agent-written records say so. Human check 4 |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Unchanged. Contract cases pass |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | Unchanged. Contract case passes |
| 9 | Adapters and the server declare Kwatz packages with `~=` | ✓ VERIFIED | Unchanged |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Unchanged. A merge that made a source import storage was refused |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | Unchanged |
| 12 | The server may import every adapter | ✓ VERIFIED | Unchanged |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✓ VERIFIED | Unchanged. Its canaries pass |
| 14 | A test that opens a connection to an outside host fails at once | ? UNCERTAIN | True for every Python socket call that takes an address (truth 33), and not for a subprocess, among others. Whether that is enough is the owner's decision. Human check 5 |
| 15 | If the network guard or runtime type checks stop working, a test fails | ✓ VERIFIED | Unchanged. All 19 guard tests pass |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | Unchanged |
| 17 | A package that is added and left out of the root settings fails a test | ✓ VERIFIED | Run again, because the test changed: refused on a merge and on an ordinary commit, by both registration tests |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | A commit that made the CLI import storage was refused |
| 19 | An undeclared import in a package fails a test | ✓ VERIFIED | deptry tests pass, over all seven packages |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Commit went in; `ty` and `pytest` Skipped, Ruff and the contracts Passed |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | Each of the five hooks removed in turn: noticed every time |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | Exit 0, with packages, image, LFS hooks, and both prek hooks. It relies on a system `python3` |
| 23 | Running setup again changes nothing, and the LFS hooks stay | ✓ VERIFIED | Run a second time: hook files and Git settings identical |
| 24 | A newcomer can set up a clone and run every check from the README alone | ? UNCERTAIN | The commands work. `main` is 127 commits ahead of `origin/main`, so the README's own URL does not serve this work yet. Human check 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | ✓ VERIFIED | 12 records dated 2026-12-23: four provisional, eight draft. The strict validator reports 0 errors and 0 warnings. One draft leaves out two small rules (IN-10) |
| 26 | The ranges record says uv does not check them | ✓ VERIFIED | Unchanged |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |
| 28 | A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean | ✓ VERIFIED | Refused, HEAD unchanged, abort exit 0, clean tree |
| 29 | A merge that changes dependencies is checked with the packages of the merged lockfile | ✓ VERIFIED | Unchanged, not rerun |
| 30 | A check that runs on commits but not on merges, or that covers less than its task there, fails a test | ✓ VERIFIED | `args`, `always_run = false`, no merge stage, and a narrowed task: each noticed |
| 31 | `DEVELOPMENT.md` says which ways of adding a commit run no check | ✓ VERIFIED | Read |
| 32 | The hook change has its own draft record, and the adopted one is unedited | ✓ VERIFIED | The 2026-12-22 record was last changed that day |
| 33 | `connect`, `connect_ex`, `sendto`, and `sendmsg` reach only the allowed hosts, for the whole run | ✓ VERIFIED | Unchanged. Guard tests pass |
| 34 | Each of these guards has a test that fails when the guard is gone | ✓ VERIFIED | Unchanged, removal not rerun. No canary covers IPv6 alone (IN-05) |
| 35 | Tests can still use sockets on 127.0.0.1 and ::1 | ✓ VERIFIED | Unchanged |
| 36 | The draft record and the guide say what the guards stop and what they do not, and that nobody has accepted the rest | ✓ VERIFIED | Unchanged |
| 37 | In the main checkout, Git runs every check before a merge commit | ✓ VERIFIED | `git hook list pre-merge-commit` shows prek's hook |
| 38 | The Git LFS hooks of the main checkout are still in place | ✓ VERIFIED | All four files call `git lfs` |
| 39 | The commit hook in the main checkout runs the prek that `uv.lock` names | ✓ VERIFIED | It names `.venv/bin/prek`, which is 0.6.1 |
| 40 | Each change found to weaken a hook has a test case, which fails when the comparison stops noticing it | ✓ VERIFIED | Each condition removed in turn: the matching case failed. One edit to the comparison itself is no longer caught (V-01) |
| 41 | A setup task that no longer runs plain `prek install` fails a test | ✓ VERIFIED | Step deleted: noticed |
| 42 | The test module says what the comparison cannot see | ✓ VERIFIED | Read |
| 43 | With `DEVELOPMENT.md` alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes, also when Ruff rewrote files that the merge does not touch | ✓ VERIFIED | Followed step by step in a harder case than the plan's: one new and one renamed file in the merge, 7 files outside it, and an own edit in one of those. Only the two own edits were left. **Was the gap** |
| 44 | `DEVELOPMENT.md` says that an aborted merge leaves its packages installed, and that `uv sync --locked` puts that right | ✓ VERIFIED | Unchanged text |
| 45 | `DEVELOPMENT.md` names `git am` among the commands that run no check | ✓ VERIFIED | Unchanged text |
| 46 | The guide advises committing or stashing one's own work, untracked files included, before a merge that changes Ruff's settings or version | ✓ VERIFIED | It does. Tried in the documented order: two own edits and an untracked file came back byte for byte |
| 47 | The guide says which of the two names of a renamed file to restore | ✓ VERIFIED | "the one after the arrow". The old name gives an error, the new one works |
| 48 | After an aborted merge that added a package, an unrelated commit goes in | ✓ VERIFIED | The leftover directory was there, and the commit went in |
| 49 | A commit is refused while a directory under `packages/` holds a file that Git does not ignore and no `pyproject.toml` | ✓ VERIFIED | All five check hooks refused it. A directory named with a dot was refused by the new test |
| 50 | A check dropped from `uv run poe check` while its hook stays fails a test, as does a check with no hook | ✓ VERIFIED | Each of the five dropped in turn, and `check = []`: noticed every time |
| 51 | Each condition that a commit hook has to meet has a test case that fails when the condition is lost | ✓ VERIFIED | 8 conditions tried, the locked environment and `pass_filenames = false` among them |
| 52 | The test module says that a check taken out of both lists goes unnoticed | ✓ VERIFIED | In its docstring, and in the draft record |

**Score:** 49/52 truths verified (0 present, behavior-unverified). None failed, 3 uncertain.

### Prohibitions

All are judgment-tier. The verdicts here are not authoritative: **unverified-prohibition, human review recommended**
(human check 3).

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | Held | Neither appears in the root settings or the test modules |
| No record shows a status, reason, or approval the owner did not give | Appears held | All eight drafts are still drafts, and plan 13's log entries say the owner has not been asked |
| No text says that tests can never reach the network, or that a limit is accepted | Held for what this phase wrote | The adopted testing record, which is older, says "can never reach the network". The draft says that this is too much |
| Setup was not run in the main checkout before the owner said so | Appears held | `01-11-SUMMARY.md` says the owner replied "run it" |
| The guide offers no command that discards the reader's own changes without saying so | Held | It says to look at each file first, warns against `git restore .`, and says what to do when one part of `git restore -p` holds both kinds of change |

### Advisory (New Scope, Unevidenced)

None. Every finding below was reproduced, or is marked as not rerun.

### Required Artifacts

`verify.artifacts` passed for all 13 plans, 41 of 41. The packages hold only docstrings, which the phase intends and the
README states.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | Proof that the checks of the command and those of the hooks are the same, both ways | ✓ VERIFIED | 12 tests |
| `tests/functional/test_workspace.py`, `test_dependencies.py` | Tests over every directory that holds a package | ✓ VERIFIED | 19 tests |
| `DEVELOPMENT.md` | The way out of a refused merge, for files of the merge and outside it | ✓ VERIFIED | Was PARTIAL |
| `knowledge/decisions/2026-12-23-commit-hooks.md` | What an aborted merge leaves behind, as a draft | ✓ VERIFIED | Was PARTIAL |
| `knowledge/decisions/2026-12-23-guardrail-self-checks.md` | What the comparison covers and cannot see, as a draft | ✓ VERIFIED | Leaves out two rules on packages (IN-10) |
| `prek.toml`, `pyproject.toml`, `uv.lock`, `conftest.py`, `packages/*` | Workspace, contracts, tasks, hooks, guards | ✓ VERIFIED | Unchanged |

### Key Link Verification

`verify.key-links` passed for all 13 plans, 28 of 28.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ✓ WIRED | At `pre-commit` and `pre-merge-commit` |
| `setup` task | `prek.toml` | `prek install` reads `default_install_hook_types` | ✓ WIRED | Both hooks were installed in a fresh clone |
| `test_hooks.py` | `prek.toml`, `pyproject.toml` | Reads both and compares them both ways | ✓ WIRED | Was one direction only |
| `test_workspace.py` | `pyproject.toml` | Compares the packages with the five lists | ✓ WIRED | |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Setup in a fresh clone, twice | `uv run poe setup` | exit 0 both times, second run changed nothing | ✓ PASS |
| Full check | `uv run --no-sync poe check` | exit 0, 85 passed | ✓ PASS |
| All hooks | `prek run --all-files` | all passed | ✓ PASS |
| Build | `uv build --all-packages --wheel` | 7 wheels | ✓ PASS |
| Ten deliberate violations | `git commit` | All refused, HEAD unchanged | ✓ PASS |
| Clean change, and a good merge | `git commit`, `git merge --no-ff` | Both went in | ✓ PASS |
| 17 edits that weaken the command, the hooks, or setup | `pytest test_hooks.py` | All noticed | ✓ PASS |
| Refused merge that sets `line-length = 80` | The guide's steps, then the lint and format checks | Only own edits left, both checks pass | ✓ PASS (was the gap) |
| The guide's claim that a passing check can hide a leftover | A merge that adds a Ruff rule, then abort | Lint and format pass with one rewritten file still there | ✓ PASS |
| Aborted merge that adds a package | Then an unrelated commit | Went in | ✓ PASS (was WR-13) |
| `format = "ruff format ."`, or `lint` with `--fix` | `pytest test_hooks.py` | 12 passed | ✗ FAIL (WR-15) |
| Ignored `packages/.ruff_cache/`, then an unrelated commit | `git commit` | Refused | ✗ FAIL (WR-16) |
| Comparison looks from the hooks to the command only | `pytest test_hooks.py` | 12 passed | ✗ FAIL (V-01) |

No must-have covers the three that fail. "Findings Judged Against the Goal" says why they do not block.

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned. `REQUIREMENTS.md` still shows all
seven as unchecked, with "Gaps Found" in the traceability table, which is out of date now.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06, 13 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 17, 18, 49 |
| WORK-03 | 01, 03, 07, 09, 10, 11, 12, 13 | One command, and the same from the commit hooks | ✓ SATISFIED | Truths 2, 30, 37, 48, 50 |
| WORK-04 | 07, 08, 11 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truths 4, 22, 38 |
| WORK-05 | 01, 06 | No `httpx` or fork; aiohttp for outbound HTTP | ✓ SATISFIED for this phase | The ban works. The aiohttp half belongs to Phase 4 |
| DOCS-01 | 08, 09, 10 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4, 5. Clarity is human check 1 |
| DOCS-02 | 08, 09, 10, 12, 13 | Lasting decisions are recorded | ✓ SATISFIED for this phase | Truth 25. The drafts wait for the owner |

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16 of 16).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02, WORK-05 | 28 | 0 | No | Behavioral | Strong |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 10 | 0 | No | Value | Good, but see WR-16 |
| `test_guards.py` | WORK-03 | 19 | 0 | No | Behavioral | Strong. IPv6 has no canary (IN-05) |
| `test_hooks.py` | WORK-03 | 12 | 0 | No | Value | Strong, but see WR-15 and V-01 |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 0.

### Findings Judged Against the Goal

V-01 is new in this report. The others are from `01-REVIEW.md` or earlier reviews.

| Finding | Checked here | Severity | Judgment |
| --- | --- | --- | --- |
| WR-15 the hook test passes when `uv run poe check` repairs files instead of reporting them | Reproduced, both edits | ⚠️ Warning | Takes an edit to `pyproject.toml`. Today the command only reports. After such an edit the format check could no longer fail, and the hooks would still stop a commit |
| WR-16 a tool's ignored cache such as `packages/.ruff_cache/` blocks every commit | Reproduced | ⚠️ Warning | Fails on the safe side. The error names the directory, but `git status` does not show it |
| V-01 no test case fails when the comparison looks from the hooks to the command only | Reproduced. Before plan 13, all six cases of a weakened hook failed on a comparison that returned nothing | ⚠️ Warning | Takes an edit to the comparison line itself. The cases now test `hooked` and no longer the comparison |
| WR-06 `uv run` refreshes a stale lock before `--locked` | Not rerun; the review reproduced it | ⚠️ Warning | No must-have covers it |
| WR-02, WR-03, WR-04, WR-09 | Files unchanged, not rerun | ⚠️ Warning | No must-have covers them. For WR-02 see `coincidental_reliance_items` |
| IN-10 the draft record leaves out what counts as a package, and the rule on dot directories | Read | ℹ️ Info | Code comments give both reasons |
| IN-03 the guide says `.reference/local/` is empty | Checked: Git tracks a file there | ℹ️ Info | A wrong sentence, outside the phase's subject |

For V-01, one more assertion in `test_a_hook_that_may_check_less_does_not_count` is enough. It was tried: 12 tests pass
as the files are, and 8 fail with the comparison turned around.

```python
assert unmatched(config, TASKS["check"]) == {normalized(TASKS[name]) for name in TASKS["check"]}
```

WR-08, WR-12, WR-13, WR-14, IN-08, and IN-09 are closed. `01-REVIEW-DISPOSITION.md` still lists all 26 findings as open,
the closed ones included.

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `noqa`, or `type: ignore` in the changed files, the settings, or the test modules. No skipped
tests, and no stubs beyond the intended package skeletons.

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | 44-46 | `--fix` and `--check` dropped from both sides | ⚠️ Warning | WR-15 |
| `tests/functional/test_hooks.py` | 70-74 | One direction of the comparison has no case | ⚠️ Warning | V-01 |
| `tests/functional/test_workspace.py` | 52-54 | Counts directories that Git ignores | ⚠️ Warning | WR-16 |

### Human Verification Required

Nothing here has been answered or accepted. The phase stays open until the project owner has done these.

#### 1. The README, from GitHub

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment. Until `main` is pushed, the documented steps do not get this work for anyone else.

#### 2. ADR status of the drafts

**Test:** Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

- `2026-12-23-commit-hooks.md`: new text since the last report. Four risks in it wait for your answer:
  - A merge runs the branch's code before the merge commit exists (T-01-22)
  - Cherry-pick, revert, rebase, `git am`, and merges on GitHub run no check (T-01-23)
  - An aborted merge leaves its packages installed (T-01-32)
  - What Ruff rewrote outside an aborted merge can go into a later commit unnoticed (T-01-37). The record now lists an
    alternative that avoids this: on merges, Ruff only reports and rewrites nothing
- `2026-12-23-guardrail-self-checks.md`: new text since the last report. Ruff can rewrite Python files that Git does not
  track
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

No gaps. The three warnings on plan 13's tests need no further gap round. Each is a change of a few lines, and WR-16 is
the one a developer could run into without editing a check: `ruff check --isolated .` run in `packages/` leaves such a
directory, and the review saw pytest with a Hypothesis test leave another.

---

_Verified: 2026-12-23T07:44:50Z_
_Verifier: Claude (gsd-verifier)_

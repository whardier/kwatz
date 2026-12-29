---
phase: 01-workspace-and-guardrails
verified: 2026-12-29T20:02:23Z
status: human_needed
score: 52/53 must-haves verified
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
  - knowledge/decisions/2026-12-22-preferred-http-client.md
  - knowledge/decisions/2026-12-22-project-layout.md
  - knowledge/decisions/2026-12-22-uv-workspace.md
  - knowledge/decisions/2026-12-23-python-testing.md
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
covered_digest: "v5:sha256:f9de61ad0333622aff6fd918bd26ecd325d9b4b31129e7889a3c046fa571d413"
behavior_unverified: 0
overrides_applied: 5
overrides:
  - must_have: "An import statement naming httpx, httpx2, or httpxyz is rejected in package code by an import contract and in test code by Ruff; a dynamic import through importlib is not, a limit the project owner accepted (D-11, D-16)"
    reason: "The project owner removed tool enforcement on 2026-12-23: 'We don't need to enforce HTTPX via tools. It should just simply be context.' aiohttp is now a recorded preference (knowledge/decisions/2026-12-22-preferred-http-client.md), and WORK-05 in REQUIREMENTS.md says no tool enforces it. The no-httpx contract, the Ruff banned-api entries, and their tests were removed in commit d35f706."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T16:54:00Z"
  - must_have: "tests/functional/test_contracts.py copies the root settings and runs lint-imports --contract no-httpx over the copy"
    reason: "Same decision of the project owner on 2026-12-23: the no-httpx contract no longer exists, so no test runs it. The other contracts are still tested the same way."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T16:54:00Z"
  - must_have: "The httpx ban must not be escaped with a noqa comment or an ignore_imports entry unless the project owner decides so"
    reason: "The project owner decided on 2026-12-23 to remove the ban itself, so there is nothing to escape."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T16:54:00Z"
  - must_have: "knowledge/decisions/2026-12-23-commit-hooks.md, knowledge/decisions/2026-12-23-guardrail-self-checks.md, knowledge/decisions/2026-12-22-check-command.md, knowledge/decisions/2026-12-22-commit-hooks.md and the other decision records this phase wrote for tool settings and workflow rules"
    reason: "The project owner directed on 2026-12-23 that decision records hold architectural decisions only, and that these records be consolidated into DEVELOPMENT.md, TODO.md, and comments beside the settings, then removed (commits d89a5f2 and 5423a34). Their content is in DEVELOPMENT.md; the unaccepted risks are in TODO.md. CLAUDE.md now states the rule."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T19:40:00Z"
  - must_have: "The README explains how to set up a clone, and the workspace, project layout, and commit hooks records carry the status the project owner chose instead of `draft` (DOCS-01, DOCS-02)"
    reason: "Same direction of the project owner on 2026-12-23: the commit hooks records were consolidated into DEVELOPMENT.md and removed. The workspace and project layout records still exist and are adopted."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T19:40:00Z"
  - must_have: "The records for the workspace, project layout, check command, and commit hooks carry the status the owner chose, and none is a draft (D-12)"
    reason: "Same direction of the project owner on 2026-12-23: the check command and commit hooks records were consolidated into DEVELOPMENT.md and removed. The workspace and project layout records are adopted."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T19:40:00Z"
  - must_have: "Every choice made in this phase that outlives it has a record, the five owner answers D-13 to D-17 included, with the status the owner gave it or as a draft"
    reason: "Same direction of the project owner on 2026-12-23: decision records hold architectural decisions only, and choices about tools and workflow are in DEVELOPMENT.md and in comments beside the settings. CLAUDE.md now states the rule."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T19:40:00Z"
  - must_have: "The record on ranges between Kwatz packages says that uv does not check them, and builds on the dependencies record (D-15)"
    reason: "Same direction of the project owner on 2026-12-23: the record was removed. DEVELOPMENT.md, Dependencies between packages, says that uv does not check the range."
    accepted_by: "project owner"
    accepted_at: "2026-12-23T19:40:00Z"
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
re_verification:
  previous_status: gaps_found
  previous_score: 51/53
  gaps_closed:
    - "The change to the commit hooks has its own draft record, which builds on the adopted one and leaves it unedited"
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
**Verified:** 2026-12-29T20:02:23Z, at commit `4b3924c` plus uncommitted changes to documentation
**Status:** human_needed
**Re-verification:** Yes, a focused renewal after the one gap was closed

No gap is left. The code does what the phase set out to do: a clean clone sets up, builds all seven packages, and
refuses every violation tried. The phase waits for one answer from the project owner, on the limits of the test network
guard (human check 5).

This renewal checked what changed since the full pass earlier the same day, at 19:59 UTC: `TODO.md`, `DEVELOPMENT.md`,
`01-SECURITY.md`, `ROADMAP.md`, and `STATE.md`. It read those changes and ran `uv run poe check` again. No code, setting,
or test changed, so the other results below are those of the full pass. Its runs that commit, merge, or change a file
were in scratch clones, made from the local repository and not from GitHub.

**Library documentation:** Context7 was not used in this pass. Statements about tools rest on running the installed
versions: Git 2.56.1, uv 0.14.0, prek 0.6.1, and the tools that `uv.lock` names.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC), in their current wording. Truths 1 to 52 keep their earlier
numbers. Truth 53 is plan 01-01's truth about `httpx`, which was part of SC3 until SC3 was reworded. "Not rerun" means
that the text or code behind a truth is unchanged and only its presence was checked.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | 7 `kwatz-*` packages installed in a fresh clone, and 7 wheels built |
| 2 | SC2: one command runs every check, and a commit runs the same checks, a merge commit included | ✓ VERIFIED | `uv run poe check`: exit 0, 79 passed, 4 contracts kept. All five checks ran on commits and on a merge |
| 3 | SC3: a deliberate violation is rejected, and the aiohttp preference is recorded with no tool enforcing it | ✓ VERIFIED | Commits refused: the core importing an adapter, a source importing a source. The preference record is adopted, and no tool setting or test names `httpx` |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists the image, a valid JPEG. Setup installs the LFS and prek hooks in a clone, and both are present in the main checkout |
| 5 | SC5: README explains setup, and the three records carry the owner's status | PASSED (override) | README explains it. Workspace and layout are `adopted`. The commit hooks records were removed: consolidated into `DEVELOPMENT.md`, accepted by the project owner on 2026-12-23 |
| 6 | The owner approved the package list before anything was locked | ✓ VERIFIED | The owner's answer: UAT test 4, pass |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Commit refused. Contract cases pass both ways |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | Contract case passes |
| 9 | Adapters and the server declare Kwatz packages with `~=` | ✓ VERIFIED | The built server wheel requires all five with `~=0.1` |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Contract cases pass. A merge that made a source import storage was refused |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | Contract case passes, and the server is the top layer |
| 12 | The server may import every adapter | ✓ VERIFIED | Allowed case passes |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✓ VERIFIED | Canaries pass, and fail when either removal is taken out |
| 14 | A test that opens a connection to an outside host fails at once | ? UNCERTAIN | True for every Python socket call that takes an address (truth 33), and not for a subprocess, among others. Whether that is enough is the owner's decision. Human check 5 is pending |
| 15 | If the network guard or runtime type checks stop working, a test fails | ✓ VERIFIED | Audit hook, pytest-socket, and typeguard taken out in turn: tests failed each time |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | Tracked in all seven |
| 17 | A package that is added and left out of the root settings fails a test | ✓ VERIFIED | Refused on an ordinary commit and on a merge |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | A commit that made the CLI import storage was refused. The other cases pass |
| 19 | An undeclared import in a package fails a test | ✓ VERIFIED | 9 deptry tests pass, over all seven packages |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Commit went in; `ty` and `pytest` Skipped, Ruff and the contracts Passed |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | Each of the five hooks removed in turn: noticed every time |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | Exit 0, with packages, image, LFS hooks, and both prek hooks. It relies on a system `python3` |
| 23 | Running setup again changes nothing, and the LFS hooks stay | ✓ VERIFIED | Run a second time: hook files and Git settings identical |
| 24 | A newcomer can set up a clone and run every check from the README alone | ✓ VERIFIED | The documented commands work, `main` is level with `origin/main`, and the owner passed UAT test 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | PASSED (override) | Choices about tools and workflow are in `DEVELOPMENT.md` and beside the settings, as `CLAUDE.md` now says; accepted by the project owner on 2026-12-23. See "Removed Records" |
| 26 | The ranges record says uv does not check them | PASSED (override) | Record removed; accepted by the project owner on 2026-12-23. `DEVELOPMENT.md`, "Dependencies between packages", says it |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |
| 28 | A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean | ✓ VERIFIED | Refused by the contracts, HEAD unchanged, abort exit 0, clean tree |
| 29 | A merge that changes dependencies is checked with the packages of the merged lockfile | ✓ VERIFIED | A branch that added a package merged, and the merge installed it from the cache |
| 30 | A check that runs on commits but not on merges, or that covers less than its task there, fails a test | ✓ VERIFIED | No merge stage, no merge hook, and a narrowed entry: each noticed |
| 31 | `DEVELOPMENT.md` says which ways of adding a commit run no check | ✓ VERIFIED | Read. A cherry-pick of a violating commit went in, as it says |
| 32 | The hook change has its own draft record, and the adopted one is unedited | PASSED (override) | Both records were removed; accepted by the project owner on 2026-12-23. Their content is in `DEVELOPMENT.md`, "Commit hooks", and the unaccepted risks, T-01-22 included, are in `TODO.md`. **Was the gap** |
| 33 | `connect`, `connect_ex`, `sendto`, and `sendmsg` reach only the allowed hosts, for the whole run | ✓ VERIFIED | 19 guard tests pass |
| 34 | Each of these guards has a test that fails when the guard is gone | ✓ VERIFIED | Four guards taken out in turn, all noticed. No canary covers IPv6 alone (IN-05) |
| 35 | Tests can still use sockets on 127.0.0.1 and ::1 | ✓ VERIFIED | Test passes for 127.0.0.1; `::1` is in the allowed list |
| 36 | The draft record and the guide say what the guards stop and what they do not, and that nobody has accepted the rest | ✓ VERIFIED | Both read. The record is still a draft, and `TODO.md` lists the open question |
| 37 | In the main checkout, Git runs every check before a merge commit | ✓ VERIFIED | `git hook list pre-merge-commit` shows prek's hook, which is set in `.git/config` |
| 38 | The Git LFS hooks of the main checkout are still in place | ✓ VERIFIED | All four files call `git lfs` |
| 39 | The commit hook in the main checkout runs the prek that `uv.lock` names | ✓ VERIFIED | It names `.venv/bin/prek`, which is 0.6.1 |
| 40 | Each change found to weaken a hook has a test case, which fails when the comparison stops noticing it | ✓ VERIFIED | Each condition removed in turn: a case failed. One edit to the comparison itself is not caught (V-01) |
| 41 | A setup task that no longer runs plain `prek install` fails a test | ✓ VERIFIED | Step deleted: noticed |
| 42 | The test module says what the comparison cannot see | ✓ VERIFIED | Read |
| 43 | With `DEVELOPMENT.md` alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes, also when Ruff rewrote files that the merge does not touch | ✓ VERIFIED | Followed step by step, with an own edit inside a file that Ruff also rewrote. Only the own edits were left, byte for byte |
| 44 | `DEVELOPMENT.md` says that an aborted merge leaves its packages installed, and that `uv sync --locked` puts that right | ✓ VERIFIED | Both happened as described |
| 45 | `DEVELOPMENT.md` names `git am` among the commands that run no check | ✓ VERIFIED | Read |
| 46 | The guide advises committing or stashing one's own work, untracked files included, before a merge that changes Ruff's settings or version | ✓ VERIFIED | Tried in the documented order: own edits and an untracked file came back |
| 47 | The guide says which of the two names of a renamed file to restore | ✓ VERIFIED | Not rerun |
| 48 | After an aborted merge that added a package, an unrelated commit goes in | ✓ VERIFIED | The leftover directory was there, and the commit went in |
| 49 | A commit is refused while a directory under `packages/` holds a file that Git does not ignore and no `pyproject.toml` | ✓ VERIFIED | All five check hooks refused it. The test refused a directory named with a dot |
| 50 | A check dropped from `uv run poe check` while its hook stays fails a test, as does a check with no hook | ✓ VERIFIED | Each of the five dropped in turn, on both sides: noticed every time |
| 51 | Each condition that a commit hook has to meet has a test case that fails when the condition is lost | ✓ VERIFIED | 7 conditions removed in turn, all noticed |
| 52 | The test module says that a check taken out of both lists goes unnoticed | ✓ VERIFIED | In its docstring, and in `DEVELOPMENT.md` |
| 53 | Imports of `httpx` and its forks are rejected by a contract and by Ruff (plan 01-01) | PASSED (override) | The project owner removed the enforcement on 2026-12-23; aiohttp is a recorded preference |

**Score:** 52/53 truths verified (47 verified, 5 by override; 0 present, behavior-unverified). None failed, 1 uncertain.

### Removed Records

Each removed record was read at its last committed version and compared with what is there now.

| Removed record | Where its substance is now | Result |
| --- | --- | --- |
| `2026-12-23-commit-hooks` | `DEVELOPMENT.md`, "Commit hooks"; `prek.toml` comments; `TODO.md` for the leftover environment and T-01-22 | Present |
| `2026-12-23-guardrail-self-checks` | `DEVELOPMENT.md`, "Checks" and "Commit hooks"; `test_hooks.py`; `TODO.md` for untracked files | Present |
| `2026-12-22-check-command` | `DEVELOPMENT.md`, "Checks", with the owner's choice and the cost | Present |
| `2026-12-22-commit-hooks` | `DEVELOPMENT.md`, "Commit hooks"; `prek.toml` comments | Present |
| `2026-12-23-failing-test-commits` | `DEVELOPMENT.md`, "A failing test first" | Present |
| `2026-12-23-workspace-dependency-ranges` | `DEVELOPMENT.md`, "Dependencies between packages" and "Versions" | Present |
| `2026-12-23-cli-dependencies` | `DEVELOPMENT.md`, "Import rules"; `pyproject.toml` comment | Present |
| `2026-12-23-undeclared-imports` | `DEVELOPMENT.md`, "Dependencies between packages" | Present |
| `2026-12-23-package-versions` | `DEVELOPMENT.md`, "Versions"; comments in each package | Present |
| `2026-12-23-import-contracts` | `DEVELOPMENT.md`, "Import rules"; `pyproject.toml` comments; `TODO.md` for dynamic imports | Present |
| `2026-12-23-ruff-markdown` | Comment beside `extend-exclude` in `pyproject.toml` | Present |
| `2026-12-23-httpx-ban-enforcement` | Nothing left to hold. The preference record tells the history | Not needed |
| `2026-12-23-agent-documentation-access` | `DEVELOPMENT.md`, "Claude Code setup", at GSD 1.26.0 | Present |
| `2026-12-22-python-async-testing` | `DEVELOPMENT.md`, "Tests"; the `python-testing` skill; pytest settings | Present |

`2026-12-22-decision-status` was already deprecated, and `2026-12-22-timestamps-utc` was merged into
`2026-12-22-timestamps`. No plan of this phase names either as an artifact.

### Prohibitions

All are judgment-tier. The verdicts here are not authoritative. The owner confirmed these five rows on 2026-12-23 (UAT
test 3); the evidence is brought up to date below.

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | PASSED (override) | The ban is gone, so there is nothing to escape. Neither appears in the settings or tests |
| No record shows a status, reason, or approval the owner did not give | Appears held | The five statuses match what the owner set on 2026-12-23. The testing record is still a draft |
| No text says that tests can never reach the network, or that a limit is accepted | Held for what this phase wrote | The adopted testing record, which is older, says "can never reach the network". The draft says that this is too much. The one risk `DEVELOPMENT.md` calls accepted is T-01-37, which the owner accepted |
| Setup was not run in the main checkout before the owner said so | Appears held | `01-11-SUMMARY.md` says the owner replied "run it" |
| The guide offers no command that discards the reader's own changes without saying so | Held | It says to look at each file first, warns against `git restore .`, and says what to do when one part of `git restore -p` holds both kinds of change |

### Advisory (New Scope, Unevidenced)

None.

### Required Artifacts

`verify.artifacts`: 36 of 41 passed. The other five name the two removed records.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `2026-12-23-commit-hooks.md` (plan 09) | The decision, for the project owner | PASSED (override) | Removed on the owner's word. The decision is in `DEVELOPMENT.md`, and T-01-22 is in `TODO.md` |
| `2026-12-23-commit-hooks.md` (plans 12, 13) | The limits of an aborted merge, and what it leaves behind | PASSED (override) | In `DEVELOPMENT.md` and `TODO.md` |
| `2026-12-23-guardrail-self-checks.md` (plans 12, 13) | What the comparison covers and cannot see | PASSED (override) | In `DEVELOPMENT.md` and the docstring of `test_hooks.py` |
| `tests/functional/*.py` | Proof that rules, guards, and hooks work | ✓ VERIFIED | 72 tests |
| `DEVELOPMENT.md`, `README.md` | Setup, checks, and the way out of a refused merge | ✓ VERIFIED | Followed in a clone. No broken link in either, nor in `TODO.md` or `CLAUDE.md` |
| `prek.toml`, `pyproject.toml`, `uv.lock`, `conftest.py`, `packages/*` | Workspace, contracts, tasks, hooks, guards | ✓ VERIFIED | The packages hold only docstrings, which the phase intends and the README states |

### Key Link Verification

`verify.key-links`: 27 of 28 passed.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ✓ WIRED | At `pre-commit` and `pre-merge-commit` |
| `setup` task | `prek.toml` | `prek install` reads `default_install_hook_types` | ✓ WIRED | Both hooks were registered in a fresh clone |
| `test_hooks.py` | `prek.toml`, `pyproject.toml` | Reads both and compares them both ways | ✓ WIRED | |
| `test_workspace.py` | `pyproject.toml` | Compares the packages with four lists, and the adapters with the CLI's | ✓ WIRED | The fifth list went with the `no-httpx` contract |
| `test_contracts.py` | `pyproject.toml` | `lint-imports --contract no-httpx` over a copy | PASSED (override) | The other contracts are still tested this way |
| `2026-12-23-commit-hooks.md` | `2026-12-22-commit-hooks.md` | "Builds on" | PASSED (override) | Both removed; one section of `DEVELOPMENT.md` covers both |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Setup in a fresh clone, twice | `uv run poe setup` | exit 0 both times, second run changed nothing | ✓ PASS |
| Full check, main checkout | `uv run --no-sync poe check` | exit 0, 79 passed, 4 contracts kept | ✓ PASS |
| All hooks | `prek run --all-files` | all passed | ✓ PASS |
| Build | `uv build --all-packages --wheel` | 7 wheels | ✓ PASS |
| Ten deliberate violations | `git commit` | All refused, HEAD unchanged | ✓ PASS |
| A comment of 125 columns, with nothing else wrong | `git commit` | Refused: `E501 Line too long (125 > 120)` | ✓ PASS |
| Clean change, and a good merge | `git commit`, `git merge --no-ff` | Both went in | ✓ PASS |
| Refused merge that sets `line-length = 80` | The guide's steps | Only own edits left | ✓ PASS |
| 14 edits that weaken the command, the hooks, or setup | `pytest test_hooks.py` | All noticed | ✓ PASS |
| Knowledge base | `validate.py --strict`, `check-knowledge-attributes.py` | 0 errors, 0 warnings. A changed status is reported, also with wrapped index lines | ✓ PASS |
| `format = "ruff format ."` | `pytest test_hooks.py` | 12 passed | ✗ FAIL (WR-15) |
| Directory `packages/.ruff_cache/` | `pytest test_workspace.py` | 1 failed | ✗ FAIL (WR-16) |
| Comparison looks from the hooks to the command only | `pytest test_hooks.py` | 12 passed | ✗ FAIL (V-01) |

The last three were known at the last report and no must-have covers them.

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06, 13 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 17, 18, 49 |
| WORK-03 | 01, 03, 07, 09, 10, 11, 12, 13 | One command, and the same from the commit hooks | ✓ SATISFIED | Truths 2, 30, 37, 48, 50 |
| WORK-04 | 07, 08, 11 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truths 4, 22, 38 |
| WORK-05 | 01, 06 | aiohttp for outbound HTTP, a preference no tool enforces | ✓ SATISFIED for this phase | The record is adopted, and `uv.lock` holds no `httpx` or `httpx2`. The first HTTP calls come in Phase 4 |
| DOCS-01 | 08, 09, 10 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4, 24 |
| DOCS-02 | 08, 09, 10, 12, 13 | Lasting decisions are recorded | ✓ SATISFIED for this phase | Read against `CLAUDE.md`: the architectural decisions have records. Unaccepted risks are in `TODO.md`, as it says |

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16 of 16).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02 | 22 | 0 | No | Behavioral | Strong |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 10 | 0 | No | Value | Good, but see WR-16 |
| `test_guards.py` | WORK-03 | 19 | 0 | No | Behavioral | Strong. IPv6 has no canary (IN-05) |
| `test_hooks.py` | WORK-03 | 12 | 0 | No | Value | Strong, but see WR-15 and V-01 |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 0.

### Findings Judged Against the Goal

| Finding | Checked here | Severity | Judgment |
| --- | --- | --- | --- |
| WR-15 the hook test passes when `uv run poe check` repairs files instead of reporting them | Reproduced | ⚠️ Warning | Takes an edit to `pyproject.toml`. Today the command only reports |
| WR-16 a tool's cache such as `packages/.ruff_cache/` blocks every commit | Reproduced | ⚠️ Warning | Fails on the safe side |
| V-01 no test case fails when the comparison looks from the hooks to the command only | Reproduced | ⚠️ Warning | Takes an edit to the comparison line itself |
| WR-02, WR-03, WR-04, WR-06, WR-09 | Not rerun | ⚠️ Warning | No must-have covers them. For WR-02 see `coincidental_reliance_items` |

IN-10 no longer applies: the record it is about was removed, and code comments give both reasons. IN-03 is fixed: the
guide now names the one skill in `.reference/local/`.

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `noqa`, or `type: ignore` in the settings, packages, scripts, tests, or guides. No skipped
tests, and no stubs beyond the intended package skeletons.

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | `normalized` | `--fix` and `--check` dropped from both sides | ⚠️ Warning | WR-15 |
| `tests/functional/test_hooks.py` | `unmatched` | One direction of the comparison has no case | ⚠️ Warning | V-01 |
| `tests/functional/test_workspace.py` | `test_no_directory_is_hidden_from_uv` | Counts directories that Git ignores | ⚠️ Warning | WR-16 |

### Human Verification Required

The first four are answered in `01-UAT.md` and need nothing more. The fifth is pending. No new item was added.

#### 1. The README, from GitHub (answered: pass)

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment. Until `main` is pushed, the documented steps do not get this work for anyone else.

#### 2. ADR status of the drafts (answered: pass)

**Test:** Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

Of the phase's drafts, only `2026-12-23-python-testing.md` is left. It waits for check 5.

#### 3. The prohibitions (answered: pass)

**Test:** Confirm the five rows of the Prohibitions table in this report.
**Expected:** All five hold.
**Why human:** All are judgment-tier, and only the owner knows what the owner approved.

#### 4. Approval of the package list (answered: pass)

**Test:** Confirm that you approved the 15 direct packages, deptry included, before the first lock.
**Expected:** Yes.
**Why human:** The only evidence is written by agents.

#### 5. What a test can still do to reach the outside (pending)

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

No gaps. The last one, T-01-22, is closed. Merging a branch runs that branch's code, its tests included, with the
developer's rights before the merge commit exists. `TODO.md` now says so under "Risks nobody has accepted", and
`01-SECURITY.md` points there. The risk is written down and not accepted.

---

_Verified: 2026-12-29T20:02:23Z_
_Verifier: Claude (gsd-verifier)_

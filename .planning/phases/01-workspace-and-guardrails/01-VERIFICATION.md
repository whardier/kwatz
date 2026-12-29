---
phase: 01-workspace-and-guardrails
verified: 2026-12-29T22:57:12Z
status: passed
score: 53/53 must-haves verified
covered_files:
  - .gitattributes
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
  - knowledge/decisions/2026-12-22-python-testing.md
  - knowledge/decisions/2026-12-22-uv-workspace.md
  - knowledge/decisions/2026-12-29-no-socket-guards.md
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
covered_digest: "v5:sha256:5edb52fbdc29c6cd3840e8f94bac8d5496e8e37e440bdd31b501f956041aebc7"
behavior_unverified: 0
overrides_applied: 10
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
  - must_have: "The change to the commit hooks has its own draft record, which builds on the adopted one and leaves it unedited"
    reason: "Same direction of the project owner on 2026-12-23: both commit hooks records were consolidated into DEVELOPMENT.md and removed."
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
  - must_have: "A test that opens a connection to an outside host fails at once"
    reason: "The project owner dropped the socket guards on 2026-12-29, pytest-socket included: 'I really don't think we need pytest-socket.' Tests mock what they need. Recorded in knowledge/decisions/2026-12-29-no-socket-guards.md (adopted) and CONTEXT D-20."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
  - must_have: "If the network guard or the runtime type checks stop working, a test fails and says so"
    reason: "Same decision of the project owner on 2026-12-29: there is no network guard to test. The half on runtime type checks still holds and was verified."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
  - must_have: "From `pytest_configure` to the end of the process, `connect`, `connect_ex`, `sendto`, and `sendmsg` on an internet socket reach only the hosts that `--allow-hosts` lists: during collection, in a test, and in the setup and teardown of a fixture of any scope"
    reason: "Same decision of the project owner on 2026-12-29: no socket guards in tests. The audit hook, pytest-socket, and its options were removed in commit 0792ddc."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
  - must_have: "Each of these guards has a test that fails when the guard is gone"
    reason: "Same decision of the project owner on 2026-12-29 for the socket guards. The settings guard still has such tests, which were verified."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
  - must_have: "The draft testing record and DEVELOPMENT.md say exactly what the guards stop and what they do not. What they do not stop is an open risk that nobody has accepted, and the project owner is asked about it before the phase closes"
    reason: "The project owner was asked (UAT test 5) and answered on 2026-12-29 by dropping the guards. The draft record was removed, and the no-socket-guards record states the accepted consequence."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
  - must_have: "knowledge/decisions/2026-12-23-python-testing.md, tests/functional/test_guards.py def test_network_is_blocked, and the links from pyproject.toml and conftest.py through --disable-socket and --allow-hosts"
    reason: "Same decision of the project owner on 2026-12-29: these artifacts and links exist only for the socket guards, which were removed."
    accepted_by: "project owner"
    accepted_at: "2026-12-29T21:44:01Z"
decision_coverage:
  honored: 16
  total: 17
  not_honored: ["D-19"]
re_verification:
  previous_status: human_needed
  previous_score: 52/53
  gaps_closed: []
  gaps_remaining: []
  regressions: []
coincidental_reliance_items:
  - truth: "`uv run poe setup` turns a fresh clone into a working one: packages, LFS hooks, the image, and the prek hook"
    reason: undeclared-precondition
    harden: "The knowledge-attributes hook needs a system python3, which the README does not list. Run the hook through `uv run --no-sync python`, or list python3 as a prerequisite (WR-18)."
human_verification:
  - test: "Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory."
    expected: "The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet."
    why_human: "Whether a page is clear to a newcomer is a judgment. Already answered: pass, 01-UAT.md test 1."
  - test: "Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted."
    expected: "Each record says what you decided, and carries the status you gave it."
    why_human: "Only the project owner moves a decision to another ADR status. Already answered: pass, 01-UAT.md test 2."
  - test: "Confirm the five rows of the Prohibitions table in this report."
    expected: "All five hold."
    why_human: "All are judgment-tier, and only the owner knows what the owner approved. Already answered: pass, 01-UAT.md test 3."
  - test: "Confirm that you approved the 15 direct packages, deptry included, before the first lock."
    expected: "Yes."
    why_human: "The only evidence is written by agents. Already answered: pass, 01-UAT.md test 4."
  - test: "Read \"Consequences\" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up."
    expected: "You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, \"ok\", or \"pass\" accepts nothing: a limit you did not name stays open."
    why_human: "Only the project owner can accept a risk. Already answered: pass, 01-UAT.md test 5. The owner dropped the guards, which accepts every limit, and the file named here was removed."
---

# Phase 1: Workspace and Guardrails Verification Report

**Phase Goal:** A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Verified:** 2026-12-29T22:57:12Z, at commit `d467a00`, clean tree
**Status:** human_needed, with every human check already answered in `01-UAT.md`
**Re-verification:** Yes, a full pass. The last report had no gaps, and went stale when the socket guards were removed

The phase goal is achieved, and there is no gap. A clean clone sets up, builds all seven packages, passes every check,
and refuses every deliberate violation tried.

**Nothing new is asked of the project owner.** The status is `human_needed` because this report has to carry every
human check the plans declare, answered or not, and a report that carries any cannot say `passed`. All five have the
result `pass` in `01-UAT.md`, and `phase uat-passed 01 --uat-only` reports `passed: true` with no blockers.

**How it was checked.** Runs that commit, merge, or change a file were in scratch clones made from the local
repository, not from GitHub. **Context7 was not used.** Statements about tools rest on running the installed versions:
uv 0.14, prek 0.6.1, pytest 9.2.0, Python 3.14.4, and the tools that `uv.lock` names.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC). The numbers are those of earlier reports.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | All 7 `kwatz-*` packages installed in a fresh clone, and 7 wheels built |
| 2 | SC2: one command runs every check, and a commit runs the same checks, a merge commit included | ✓ VERIFIED | `uv run poe check` in the clone: exit 0, 71 passed, 4 contracts kept. All five checks ran on commits and on a merge |
| 3 | SC3: a deliberate violation is rejected, and the aiohttp preference is recorded with no tool enforcing it | ✓ VERIFIED | Commits refused: the core importing an adapter, a source importing a source. The record is adopted, and no setting or test names `httpx` |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists the image, fetched as a valid JPEG. LFS and prek hooks are present in the clone and the main checkout |
| 5 | SC5: README explains setup, and the three records carry the owner's status | PASSED (override) | README explains it. Workspace and layout are `adopted`. The commit hooks records were consolidated into `DEVELOPMENT.md`, accepted by the project owner on 2026-12-23 |
| 6 | The owner approved the package list before anything was locked | ✓ VERIFIED | The owner's answer: UAT test 4, pass |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Contract cases pass both ways, and fail when the contract is removed |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | Contract case passes, and fails when the contract is removed |
| 9 | Adapters and the server declare Kwatz packages with `~=` | ✓ VERIFIED | The built server wheel requires all five with `~=0.1` |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Contract cases pass, for every pair of sources |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | Contract case passes, and the server is on the top layer |
| 12 | The server may import every adapter | ✓ VERIFIED | Allowed case passes |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✓ VERIFIED | Tests pass with a planted variable, and fail when either removal is taken out. A `tests/conftest.py` would load earlier (IN-12); none exists |
| 14 | A test that opens a connection to an outside host fails at once | PASSED (override) | No guard, by the owner's decision of 2026-12-29. **Was uncertain** |
| 15 | If the network guard or runtime type checks stop working, a test fails | PASSED (override) | Network half superseded on 2026-12-29. With typeguard's setting removed, a test failed |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | Tracked in all seven |
| 17 | A package that is added and left out of the root settings fails a test | ✓ VERIFIED | A copied, unregistered package was refused on a commit and on a merge |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | A commit that made the CLI import storage was refused. The other cases pass |
| 19 | An undeclared import in a package fails a test | ✓ VERIFIED | A commit with an undeclared import was refused, by pytest alone |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Commit went in; `ty` and `pytest` Skipped, Ruff and the contracts Passed |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | Each of the five hooks removed in turn: noticed every time |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | Exit 0, with packages, image, LFS hooks, and both prek hooks. It relies on a system `python3` |
| 23 | Running setup again changes nothing, and the LFS hooks stay | ✓ VERIFIED | Run twice: hook files and Git settings identical |
| 24 | A newcomer can set up a clone and run every check from the README alone | ✓ VERIFIED | The documented commands work as written, and the owner passed UAT test 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | PASSED (override) | Choices about tools and workflow are in `DEVELOPMENT.md` and beside the settings; accepted by the project owner on 2026-12-23 |
| 26 | The ranges record says uv does not check them | PASSED (override) | Record removed; accepted by the project owner on 2026-12-23. `DEVELOPMENT.md` says it |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |
| 28 | A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean | ✓ VERIFIED | Refused by the contracts and pytest, HEAD unchanged, abort exit 0, clean tree |
| 29 | A merge that changes dependencies is checked with the packages of the merged lockfile | ✓ VERIFIED | A branch that added a dependency merged, and the `uv sync --locked --offline` hook ran |
| 30 | A check that runs on commits but not on merges, or that covers less than its task there, fails a test | ✓ VERIFIED | Merge stage removed: 3 tests failed |
| 31 | `DEVELOPMENT.md` says which ways of adding a commit run no check | ✓ VERIFIED | Read. A cherry-pick of a violating commit went in, as it says |
| 32 | The hook change has its own draft record, and the adopted one is unedited | PASSED (override) | Both were consolidated into `DEVELOPMENT.md`, "Commit hooks"; accepted by the project owner on 2026-12-23 |
| 33 | `connect`, `connect_ex`, `sendto`, and `sendmsg` reach only the allowed hosts, for the whole run | PASSED (override) | Guard removed by the owner's decision of 2026-12-29. Nothing of it is left in settings, tests, or `uv.lock` |
| 34 | Each of these guards has a test that fails when the guard is gone | PASSED (override) | Socket half superseded on 2026-12-29. Settings guard: each half removed in turn, tests failed |
| 35 | Tests can still use sockets on 127.0.0.1 and ::1 | ✓ VERIFIED | Nothing restricts sockets any more |
| 36 | The draft record and the guide say what the guards stop and what they do not, and the owner is asked | PASSED (override) | The owner was asked and dropped the guards on 2026-12-29. The guide no longer claims any network guard |
| 37 | In the main checkout, Git runs every check before a merge commit | ✓ VERIFIED | `git hook list pre-merge-commit` shows prek's hook |
| 38 | The Git LFS hooks of the main checkout are still in place | ✓ VERIFIED | All four files call `git lfs` |
| 39 | The commit hook in the main checkout runs the prek that `uv.lock` names | ✓ VERIFIED | It names `.venv/bin/prek`, which is 0.6.1, as in the lockfile |
| 40 | Each change found to weaken a hook has a test case, which fails when the comparison stops noticing it | ✓ VERIFIED | Eight cases and one for `default_env`, all active. The file is unchanged since the last report, which removed each condition in turn |
| 41 | A setup task that no longer runs plain `prek install` fails a test | ✓ VERIFIED | Step deleted: noticed |
| 42 | The test module says what the comparison cannot see | ✓ VERIFIED | Read |
| 43 | With `DEVELOPMENT.md` alone, a developer can undo a merge that was refused after Ruff rewrote a file, and keeps their own unstaged changes | ✓ VERIFIED | A merge that set `line-length = 80` made Ruff rewrite 7 files outside it. After the guide's steps only the own edit was left |
| 44 | `DEVELOPMENT.md` says that an aborted merge leaves its packages installed, and that `uv sync --locked` puts that right | ✓ VERIFIED | Both happened as described |
| 45 | `DEVELOPMENT.md` names `git am` among the commands that run no check | ✓ VERIFIED | Read |
| 46 | The guide advises committing or stashing one's own work, untracked files included, before a merge that changes Ruff's settings or version | ✓ VERIFIED | Read |
| 47 | The guide says which of the two names of a renamed file to restore | ✓ VERIFIED | Read: the one after the arrow |
| 48 | After an aborted merge that added a package, an unrelated commit goes in | ✓ VERIFIED | The leftover directory was there, and the commit went in |
| 49 | A commit is refused while a directory under `packages/` holds a file that Git does not ignore and no `pyproject.toml` | ✓ VERIFIED | All five check hooks refused it |
| 50 | A check dropped from `uv run poe check` while its hook stays fails a test, as does a check with no hook | ✓ VERIFIED | Each of the five dropped in turn, on both sides: noticed every time |
| 51 | Each condition that a commit hook has to meet has a test case that fails when the condition is lost | ✓ VERIFIED | As truth 40 |
| 52 | The test module says that a check taken out of both lists goes unnoticed | ✓ VERIFIED | In its docstring, and in `DEVELOPMENT.md` |
| 53 | Imports of `httpx` and its forks are rejected by a contract and by Ruff (plan 01-01) | PASSED (override) | The project owner removed the enforcement on 2026-12-23; aiohttp is a recorded preference |

**Score:** 53/53 truths verified (43 verified, 10 by override; 0 present, behavior-unverified). None failed or uncertain.

Five of the ten overrides are new, all from one decision: `knowledge/decisions/2026-12-29-no-socket-guards.md`,
adopted, with the owner's words quoted. `CONTEXT.md` D-20 and UAT test 5 say the same.

### Prohibitions

All are judgment-tier, and the verdicts here are not authoritative. The owner confirmed these five rows (UAT test 3).

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | PASSED (override) | The ban is gone. Neither appears in the settings or tests |
| No record shows a status, reason, or approval the owner did not give | Appears held | The new record quotes the owner and names the session. The four remaining drafts belong to later phases |
| No text says that tests can never reach the network, or that a limit is accepted, unless the owner says so | Held | The testing record no longer says "can never reach the network". The new record says the risk is accepted, which the owner did say |
| Setup was not run in the main checkout before the owner said so | Appears held | `01-11-SUMMARY.md` says the owner replied "run it" |
| The guide offers no command that discards the reader's own changes without saying so | Held | It says to look at each file first and warns against `git restore .` |

### Advisory (New Scope, Unevidenced)

None.

### Required Artifacts

`verify.artifacts`: 34 of 41 passed. The other seven are covered by overrides.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `2026-12-23-commit-hooks.md` (plans 09, 12, 13) | The decision and the limits of an aborted merge | PASSED (override) | In `DEVELOPMENT.md` and `TODO.md` |
| `2026-12-23-guardrail-self-checks.md` (plans 12, 13) | What the comparison covers and cannot see | PASSED (override) | In `DEVELOPMENT.md` and the docstring of `test_hooks.py` |
| `2026-12-23-python-testing.md` (plan 10) | The reach of the guards | PASSED (override) | Removed with the guards |
| `test_guards.py` `test_network_is_blocked` (plan 03) | Network canary | PASSED (override) | Removed with the guards. The file's other canaries work |
| `tests/functional/*.py` | Proof that rules, guards, and hooks work | ✓ VERIFIED | 64 tests |
| `DEVELOPMENT.md`, `README.md` | Setup, checks, and the way out of a refused merge | ✓ VERIFIED | Followed in a clone. No broken relative link in either, nor in `TODO.md` or `CLAUDE.md` |
| `prek.toml`, `pyproject.toml`, `uv.lock`, `conftest.py`, `packages/*` | Workspace, contracts, tasks, hooks, guards | ✓ VERIFIED | The packages hold only docstrings, which the phase intends and the README states |

### Key Link Verification

`verify.key-links`: 25 of 28 passed. The other three are covered by overrides.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ✓ WIRED | At `pre-commit` and `pre-merge-commit` |
| `setup` task | `prek.toml` | `prek install` reads `default_install_hook_types` | ✓ WIRED | Both hooks were registered in a fresh clone |
| `test_hooks.py` | `prek.toml`, `pyproject.toml` | Reads both and compares them both ways | ✓ WIRED | |
| `test_workspace.py` | `pyproject.toml` | Compares the packages with four lists, and the adapters with the CLI's | ✓ WIRED | The fifth list went with the `no-httpx` contract |
| `test_contracts.py` | `pyproject.toml` | `lint-imports --contract` over a copy | ✓ WIRED | For the four contracts that exist. `no-httpx` is gone by override |
| `pyproject.toml` | `test_guards.py` | `--disable-socket`, `--allow-hosts` | PASSED (override) | Removed; the `typeguard-packages` part of the link is wired |
| `conftest.py` | `pyproject.toml` | `--allow-hosts` | PASSED (override) | Removed |
| `2026-12-23-commit-hooks.md` | `2026-12-22-commit-hooks.md` | "Builds on" | PASSED (override) | Both removed |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Setup in a fresh clone, twice | `uv run poe setup` | exit 0 both times, second run changed nothing | ✓ PASS |
| Full check in the clone | `uv run poe check` | exit 0, 71 passed, 4 contracts kept, 6.6 s | ✓ PASS |
| All hooks | `prek run --all-files` | all 17 passed | ✓ PASS |
| Build | `uv build --all-packages --wheel` | 7 wheels | ✓ PASS |
| Ten deliberate violations: three imports, type, test, lint, format, unregistered package, undeclared import, stray directory | `git commit` | All refused | ✓ PASS |
| Clean change, and a good merge | `git commit`, `git merge --no-ff` | Both went in | ✓ PASS |
| 12 edits that weaken the command, the hooks, or setup | `pytest test_hooks.py` | All noticed | ✓ PASS |
| Each of the four import contracts removed | `pytest test_contracts.py` | All noticed | ✓ PASS |
| Settings guard, each half, and typeguard removed | `pytest test_guards.py` | All noticed | ✓ PASS |
| Knowledge base | `validate.py --strict`, `check-knowledge-attributes.py` | 0 errors, 0 warnings; exit 0 | ✓ PASS |
| `format = "ruff format ."` in the check command | `pytest test_hooks.py` | 12 passed, so not noticed | ✗ FAIL (WR-22) |
| Ignored cache directory `packages/.ruff_cache/` | `pytest test_workspace.py` | 1 failed, so commits are blocked | ✗ FAIL (WR-23) |

The last two were known, and no must-have covers them.

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned. The traceability table there
still says "Gaps Found" for all seven, which is out of date.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06, 13 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 17, 18, 49 |
| WORK-03 | 01, 03, 07, 09, 10, 11, 12, 13 | One command, and the same from the commit hooks | ✓ SATISFIED | Truths 2, 30, 37, 48, 50 |
| WORK-04 | 07, 08, 11 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truths 4, 22, 38 |
| WORK-05 | 01, 06 | aiohttp for outbound HTTP, a preference no tool enforces | ✓ SATISFIED for this phase | The record is adopted, and `uv.lock` holds no `httpx`. The first HTTP calls come in Phase 4 |
| DOCS-01 | 08, 09, 10 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4, 24 |
| DOCS-02 | 08, 09, 10, 12, 13 | Lasting decisions are recorded | ✓ SATISFIED for this phase | The architectural decisions have records, the new one on socket guards included |

### Decision Coverage (warning)

16 of 17 decisions found in shipped artifacts. Not found: **D-19**, that tests are not run under `bwrap`. D-20 replaced
it the same day, so there is nothing to ship.

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02 | 22 | 0 | No | Behavioral | Strong |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 10 | 0 | No | Value | Good, but see WR-23 |
| `test_guards.py` | WORK-03 | 11 | 0 | No | Behavioral | Strong |
| `test_hooks.py` | WORK-03 | 12 | 0 | No | Value | Strong, but see WR-22 |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 0.

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `noqa`, or `type: ignore` in the settings, packages, scripts, tests, or guides. No stubs
beyond the intended package skeletons. The code review found 7 warnings, all open. None blocks the goal.

| File | Finding | Checked here | Severity | Impact |
| --- | --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | WR-22 | Reproduced | ⚠️ Warning | The parity test passes when the command repairs files instead of reporting them. Takes an edit to `pyproject.toml` |
| `tests/functional/test_workspace.py` | WR-23 | Reproduced | ⚠️ Warning | An ignored cache directory blocks every commit. Fails on the safe side |
| `DEVELOPMENT.md`, `README.md` | WR-21 | Not rerun | ⚠️ Warning | `uv run poe check` can update a stale `uv.lock` and still pass. The commit hook runs `uv lock --check` |
| `prek.toml` | WR-18 | Not rerun | ⚠️ Warning | One hook uses the system `python3`; see `coincidental_reliance_items` |
| `scripts/check-knowledge-attributes.py` | WR-17, WR-19, WR-20 | Not rerun | ⚠️ Warning | The knowledge checker can refuse a correct index and pass some malformed records |

### Human Verification Required

All five are answered in `01-UAT.md` with `pass`, and none needs to be asked again. The wording is that of the UAT, so
that the two files match.

#### 1. The README, from GitHub (answered: pass)

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment.

Local `main` is now 20 commits ahead of `origin/main`. The README, the packages, and `prek.toml` are the same in both.

#### 2. ADR status of the drafts (answered: pass)

**Test:** Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

No draft of this phase is left.

#### 3. The prohibitions (answered: pass)

**Test:** Confirm the five rows of the Prohibitions table in this report.
**Expected:** All five hold.
**Why human:** All are judgment-tier, and only the owner knows what the owner approved.

#### 4. Approval of the package list (answered: pass)

**Test:** Confirm that you approved the 15 direct packages, deptry included, before the first lock.
**Expected:** Yes.
**Why human:** The only evidence is written by agents.

#### 5. What a test can still do to reach the outside (answered: pass)

**Test:** Read "Consequences" in `knowledge/decisions/2026-12-23-python-testing.md`. It lists what a test can still do to reach the outside. For each limit, say whether you accept it or want it closed before the phase ends. DNS lookups matter most, before Phase 7 brings real credentials. The same hook can stop most of them with three more events, and the suite passed when that was tried. A name given directly to a send would still be looked up.
**Expected:** You have answered for each limit by name, and the record says what you answered. A limit you want closed is an issue, and gets a plan. An empty reply, "ok", or "pass" accepts nothing: a limit you did not name stays open.
**Why human:** Only the project owner can accept a risk.

The owner dropped the guards, which accepts every limit. The file named in the test was removed, and
`knowledge/decisions/2026-12-29-no-socket-guards.md` holds the answer.

### Gaps Summary

No gaps. The one truth that was uncertain, on tests that open a connection to an outside host, is settled by the
owner's decision, and the removal of the guards left nothing behind in the code.

---

_Verified: 2026-12-29T22:57:12Z_
_Verifier: Claude (gsd-verifier)_

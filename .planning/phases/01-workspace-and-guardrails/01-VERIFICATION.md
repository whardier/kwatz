---
phase: 01-workspace-and-guardrails
verified: 2026-12-23T04:46:25Z
status: gaps_found
score: 35/39 must-haves verified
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
covered_digest: "v4:sha256:185f2d0c89502367e67e3df51eddd33ccbd2585cdc6c91e9defdd5f08d3f6ff4"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
re_verification:
  previous_status: gaps_found
  previous_score: 22/27
  gaps_closed:
    - "One documented command runs lint, format, type check, import contracts, and tests, and a commit runs the same checks (WORK-03): merge commits are now checked"
    - "A test run never sees the developer's own KWATZ_ settings"
    - "A test that opens a connection to an outside host fails at once: connect_ex, sendto, and sendmsg are now guarded, as the gap asked. What the guard still lets through is open for the project owner (human check 5)"
  gaps_remaining: []
  regressions: []
gaps:
  - truth: "A check of `uv run poe check` that runs on commits but not on merges, or that covers less than its task there, fails a test"
    status: partial
    reason: "The first half holds. The second does not: two one-line edits to prek.toml make a hook cover less than its task, and the parity test still passes. With `pass_filenames = false` removed from the pytest hook, a commit went through while the suite had a failing test. With `args = [\"--exit-zero\"]` on the ty hook, a commit with a type error went through. The hooks as they are today are right; this is about noticing when they stop being right."
    artifacts:
      - path: "tests/functional/test_hooks.py"
        issue: "test_a_commit_runs_every_check compares the entry, always_run, and the stages, and ignores args and pass_filenames (WR-05)"
    missing:
      - "Count a hook only when it has no `args` and `pass_filenames` is false. Tried in a scratch clone: passes on the current prek.toml and reports `test` for the first edit"
coincidental_reliance_items:
  - truth: "`uv run poe setup` turns a fresh clone into a working one: packages, LFS hooks, the image, and the prek hook"
    reason: undeclared-precondition
    harden: "The knowledge-attributes hook needs a system python3, which the README does not list. Run the hook through `uv run --no-sync python`, or list python3 as a prerequisite (WR-02)."
---

# Phase 1: Workspace and Guardrails Verification Report

**Phase Goal:** A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Verified:** 2026-12-23T04:46:25Z, at commit `d244308`
**Status:** gaps_found
**Re-verification:** Yes, after gap-closure plans 01-09 to 01-11

All three earlier gaps are closed, and the roadmap's success criteria hold, apart from what only a person can judge. One
new gap remains, and it is small. Plan 09 promises that a test fails when a commit hook covers less than its check.
Two one-line edits get past that test. The hooks themselves are correct today.

**Context7 was not available to the verifier.** No statement below about how a library behaves was checked against
current documentation. Each rests on running the installed version: uv 0.14.0, prek 0.6.1, Git 2.56.1, pytest 9.2.0,
and pytest-socket 0.8.1.

All runs that commit, merge, or change a file were in scratch clones. The main checkout was only read, apart from this
report. `uv run poe setup` and `prek install` were not run anywhere, so the hooks were passed to single Git commands
with `git -c`. Truths 22 and 23, about setup, were therefore checked by reading only.

## Goal Achievement

### Observable Truths

Truths 1 to 5 are the roadmap's success criteria (SC). Truths 1 to 27 keep their earlier numbers, and 28 to 39 come from
plans 09 to 11. Plan truths that restate another are merged into it.

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | SC1: from a clean clone, `uv sync` installs all seven packages | ✓ VERIFIED | `uv sync --locked` installed 7 `kwatz-*` packages. 7 wheels built |
| 2 | SC2: one command runs every check, and a commit runs the same checks, a merge commit included | ✓ VERIFIED | `uv run poe check`: exit 0, 74 passed, 5 contracts kept. All five checks ran on a commit and on a merge. **Was Gap 1** |
| 3 | SC3: a deliberate violation is rejected | ✓ VERIFIED | A commit with the core importing an adapter was refused. The contract and Ruff tests cover the rest |
| 4 | SC4: README shows the image, LFS lists it, both kinds of hook run | ✓ VERIFIED | `git lfs ls-files` lists the image, a valid JPEG. All four LFS hooks and both prek hooks are installed in the main checkout |
| 5 | SC5: README explains setup, and the three records carry the owner's status | ✓ VERIFIED | Workspace and layout are `provisional`, commit hooks `adopted` |
| 6 | The owner approved the package list before anything was locked | ? UNCERTAIN | Only agent-written records say so. Human check 4 |
| 7 | The domain may not import a use case; the reverse is allowed | ✓ VERIFIED | Contract cases pass |
| 8 | The core importing an outside library such as pydantic is rejected | ✓ VERIFIED | Contract case passes |
| 9 | Adapters and the server declare Kwatz packages with `~=` | ✓ VERIFIED | Unchanged since the last report |
| 10 | Sources and storage may not import each other, even inside a function | ✓ VERIFIED | Contract cases pass |
| 11 | No source, storage, or core module may import the server | ✓ VERIFIED | Contracts unchanged since the last report |
| 12 | The server may import every adapter | ✓ VERIFIED | Contracts unchanged since the last report |
| 13 | A test run never sees the developer's own `KWATZ_` settings | ✓ VERIFIED | Three planted variables, in upper, lower, and mixed case, were gone at import, in module and session fixtures, and in a test. **Was Gap 2** |
| 14 | A test that opens a connection to an outside host fails at once | ? UNCERTAIN | True for every Python socket call that takes an address (truth 33). A subprocess still got out in a probe, and the test passed. Whether the narrower reach is enough is the owner's decision. **Was Gap 3.** Human check 5 |
| 15 | If the network guard or runtime type checks stop working, a test fails | ✓ VERIFIED | Audit hook off: 5 failed, 1 error. The type check canary is unchanged |
| 16 | Each package has `tests/unit`, `integration`, and `functional` | ✓ VERIFIED | Unchanged since the last report |
| 17 | A package forgotten in the root settings fails a test | ✓ VERIFIED | An extra directory failed 4 tests |
| 18 | The CLI may import the core, not the server, a source, or storage | ✓ VERIFIED | Contract cases pass |
| 19 | An undeclared import in a package fails a test | ✓ VERIFIED | deptry tests pass |
| 20 | `SKIP=pytest,ty git commit` lets a failing test in, and other hooks still run | ✓ VERIFIED | Hook ids unchanged since the last report |
| 21 | A check added to `poe check` and forgotten in the hooks fails a test | ✓ VERIFIED | The test still compares every task in `check` |
| 22 | `uv run poe setup` turns a fresh clone into a working one | ✓ VERIFIED (coincidental-reliance) | The setup task is unchanged. It relies on a system `python3` |
| 23 | Running setup again changes nothing, and the LFS hooks stay | ✓ VERIFIED | The setup task is unchanged. Plan 11 ran it a second time in the main checkout, and the LFS hooks are there |
| 24 | A newcomer can set up a clone and run every check from the README alone | ? UNCERTAIN | `main` is 96 commits ahead of `origin/main`, so the README's own URL does not serve this work yet. Human check 1 |
| 25 | Every lasting choice has a record, with the owner's status or as a draft | ✓ VERIFIED | Eleven records dated 2026-12-23: four provisional, seven draft. The strict validator reports 0 errors and 0 warnings |
| 26 | The ranges record says uv does not check them | ✓ VERIFIED | Unchanged since the last report |
| 27 | `DEVELOPMENT.md` says how a failing-test commit is made | ✓ VERIFIED | Section "A failing test first" |
| 28 | A merge that breaks an import contract is refused, and `git merge --abort` leaves the tree clean | ✓ VERIFIED | Refused with `import contracts` Failed, HEAD unchanged, abort exit 0, clean tree. The abort fails when Ruff also rewrote a file: see WR-10 |
| 29 | A merge that changes dependencies is checked with the packages of the merged lockfile | ✓ VERIFIED | A branch bringing `hypothesis` back merged into a checkout without it; `uv sync` and `pytest` Passed |
| 30 | A check that runs on commits but not on merges, or that covers less than its task there, fails a test | ✗ FAILED (partial) | See the gap below |
| 31 | `DEVELOPMENT.md` says which ways of adding a commit run no check | ✓ VERIFIED | Every way the plan names is there. `git am` is missing (IN-07) |
| 32 | The hook change has its own draft record, and the adopted one is unedited | ✓ VERIFIED | It builds on the 2026-12-22 record, which was last changed that day |
| 33 | `connect`, `connect_ex`, `sendto`, and `sendmsg` reach only the allowed hosts, for the whole run | ✓ VERIFIED | Own probes on IPv4 and IPv6, run from the root and from inside a package. The repository's tests cover collection and teardown |
| 34 | Each of these guards has a test that fails when the guard is gone | ✓ VERIFIED | Audit hook off: its six canaries fail. Early removal off: 4 fail. No canary covers IPv6 alone (IN-05) |
| 35 | Tests can still use sockets on 127.0.0.1 and ::1 | ✓ VERIFIED | The repository's test covers the first, an own probe the second |
| 36 | The draft record and the guide say what the guards stop and what they do not, and that nobody has accepted the rest | ✓ VERIFIED | Both read. The subprocess and swallowed-error limits were reproduced. The owner is asked in human check 5 |
| 37 | In the main checkout, Git runs every check before a merge commit | ✓ VERIFIED | The hook is installed. Its exact command, taken from `.git/config`, refused the bad merge in a clone |
| 38 | The Git LFS hooks of the main checkout are still in place | ✓ VERIFIED | All four files call `git lfs` |
| 39 | The commit hook in the main checkout runs the prek that `uv.lock` names | ✓ VERIFIED | It names `.venv/bin/prek`, which is 0.6.1, as in `uv.lock` |

**Score:** 35/39 truths verified (0 present, behavior-unverified). 1 failed in part, 3 uncertain.

### Prohibitions

All are judgment-tier. The verdicts here are not authoritative: **unverified-prohibition, human review recommended**
(human check 3).

| Prohibition | Verifier's reading | Evidence |
| --- | --- | --- |
| The `httpx` ban is not escaped by `noqa` or `ignore_imports` | Held | Neither appears in the code, tests, or settings |
| No record shows a status, reason, or approval the owner did not give | Appears held | All seven drafts are still drafts. `01-SECURITY.md` lists T-01-17 in its Accepted Risks Log, and says there that the owner has not confirmed it |
| No text says that tests can never reach the network, or that a limit is accepted | Held for what this phase wrote | The adopted testing record and its index line still say "can never reach the network". Both are older, and the draft says plainly that this is too much |
| Setup was not run in the main checkout before the owner said so | Appears held | `01-11-SUMMARY.md` says the owner replied "run it". That answered setup only, and none of the questions in human check 5 |

### Advisory (New Scope, Unevidenced)

None. Every finding reported here was reproduced, or is marked as not rerun.

### Required Artifacts

`verify.artifacts` passed for all 11 plans, 31 of 31. The packages hold only docstrings, which the phase intends and the
README states.

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `prek.toml` | Every check on commits and merges | ✓ VERIFIED | Both stages, both hook types, and the `uv-sync` hook |
| `conftest.py` | Guards for the whole run | ✓ VERIFIED | Set in `pytest_configure`, and shown to work by probes |
| `tests/functional/test_guards.py` | A canary for each guard | ✓ VERIFIED | 19 tests |
| `tests/functional/test_hooks.py` | Proof that commits and merges run every check in full | ⚠️ PARTIAL | "In full" is not proved (the gap) |
| `DEVELOPMENT.md`, `README.md` | What a merge runs, and what stays unchecked | ✓ VERIFIED | Inaccurate after a refused merge (WR-10, WR-11) |
| `knowledge/decisions/2026-12-23-commit-hooks.md` | Draft for the owner | ✓ VERIFIED | Same inaccuracy |
| `pyproject.toml`, `uv.lock`, `packages/*` | Workspace, contracts, tasks | ✓ VERIFIED | Unchanged since the last report |

### Key Link Verification

`verify.key-links` passed for all 11 plans, 23 of 23.

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `prek.toml` | `[tool.poe.tasks]` `check` | `uv run --no-sync` hooks | ✓ WIRED | At `pre-commit` and `pre-merge-commit` |
| `setup` task | `prek.toml` | `prek install` reads `default_install_hook_types` | ✓ WIRED | The result is in the main checkout's `.git/config` |
| `test_hooks.py` | `prek.toml` | Reads both files | ⚠️ PARTIAL | Ignores `args` and `pass_filenames` |
| `conftest.py` | `pyproject.toml` | Reads `--allow-hosts` | ✓ WIRED | One list of hosts |

### Data-Flow Trace (Level 4)

Not applicable. The phase renders no data.

### Behavioral Spot-Checks

| Behavior | Command or action | Result | Status |
| --- | --- | --- | --- |
| Full check in a clean clone | `uv run --no-sync poe check` | exit 0, 74 passed | ✓ PASS |
| All hooks | `prek run --all-files` | none failed | ✓ PASS |
| Merge that breaks a contract | `git merge --no-ff` | Refused, clean after abort | ✓ PASS |
| Good merge | `git merge --no-ff` | Every check Passed, merged | ✓ PASS |
| Merge that adds a dependency | `git merge --no-ff` | Merged, package installed | ✓ PASS |
| `default_stages` limited to `pre-commit` | `pytest test_hooks.py` | 1 failed | ✓ PASS |
| `pass_filenames = false` removed from the pytest hook | `pytest test_hooks.py`, then a commit | 2 passed. The commit went in, with 1 failing test in the suite | ✗ FAIL |
| `args = ["--exit-zero"]` on the ty hook | `pytest test_hooks.py`, then a commit | 2 passed. The commit went in, and `ty check` exits 1 | ✗ FAIL |
| `git merge --abort` after Ruff rewrote a file | `git merge --abort` | exit 128, merge still in progress | ✗ FAIL (WR-10) |
| `uv run poe check` after an aborted dependency merge | new test importing the refused package | exit 0, although `uv.lock` does not name the package | ✗ FAIL (WR-11) |

### Probe Execution

None. The phase declares no `probe-*.sh`, and `scripts/` holds none.

### Requirements Coverage

All seven IDs are claimed by a plan and present in `REQUIREMENTS.md`. None is orphaned. `REQUIREMENTS.md` still shows all
seven as unchecked, with "Gaps Found" in the traceability table.

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| WORK-01 | 01, 02, 04, 05, 06 | uv workspace that builds from a clean clone | ✓ SATISFIED | Truth 1 |
| WORK-02 | 01, 02, 04, 05, 06 | Import contracts fail the build | ✓ SATISFIED | Truths 3, 7, 8, 10 to 12, 18. Merges are covered now |
| WORK-03 | 01, 03, 07, 09, 10, 11 | One command, and the same from the commit hooks | ✓ SATISFIED | Truths 2, 37. The gap is in the test that protects this, not in the requirement |
| WORK-04 | 07, 08, 11 | LFS, the image, both kinds of hook | ✓ SATISFIED | Truths 4, 38 |
| WORK-05 | 01, 06 | No `httpx` or fork; aiohttp for outbound HTTP | ✓ SATISFIED for this phase | The ban works. The aiohttp half belongs to Phase 4 |
| DOCS-01 | 08, 09, 10 | README updated and shows the image | ✓ SATISFIED for this phase | Truths 4, 5. Clarity is human check 1 |
| DOCS-02 | 08, 09, 10 | Lasting decisions are recorded | ✓ SATISFIED for this phase | Truth 25. Seven drafts wait for the owner |

### Decision Coverage

All trackable CONTEXT.md decisions are honored by shipped artifacts (16 of 16).

### Test Quality Audit

| Test File | Linked Req | Active | Skipped | Circular | Assertion Level | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `test_contracts.py` | WORK-02, WORK-05 | 28 | 0 | No | Behavioral | Strong |
| `test_dependencies.py` | WORK-02 | 9 | 0 | No | Behavioral | Good |
| `test_workspace.py` | WORK-01, WORK-02 | 9 | 0 | No | Value | Good, but see WR-08 |
| `test_guards.py` | WORK-03 | 19 | 0 | No | Behavioral | Strong. IPv6 has no canary (IN-05) |
| `test_hooks.py` | WORK-03 | 2 | 0 | No | Value | Two fields not compared (the gap) |
| `packages/*/test_package.py` | WORK-01 | 7 | 0 | No | Existence | Enough for a package with no code |

**Disabled tests on requirements:** 0. **Circular patterns detected:** 0. **Insufficient assertions:** 1 (`test_hooks.py`).

### Review Findings Judged Against the Goal

| Finding | Checked here | Severity | Judgment |
| --- | --- | --- | --- |
| WR-05 parity test accepts a weakened hook | Reproduced, both edits | 🛑 Blocker | The gap. A warning last time, because no must-have covered it. Plan 09 then promised it |
| WR-10 `git merge --abort` fails after Ruff rewrote a file | Reproduced | ⚠️ Warning | The bad merge is still refused, so the rule is enforced. The guide's way out is wrong for this case. Its other way out, add the change and commit, worked. So did `git restore <file>` before the abort |
| WR-11 an aborted merge leaves its packages installed | Reproduced, and wider than reported | ⚠️ Warning | `uv run poe check` passes too, not only the hooks, until `uv sync --locked` is run. The rules still run, but against the wrong packages. No must-have covers it. It is a false pass caused by the hook that plan 09 added, so it should be fixed with the gap |
| WR-02 hook needs a system `python3` | Entry unchanged, not rerun | ⚠️ Warning | Fails loudly. See `coincidental_reliance_items` |
| WR-06 `uv run` refreshes a stale lock before `--locked` | Reproduced | ⚠️ Warning | `uv.lock` was rewritten without a message |
| WR-08 a leftover directory fails every commit | Reproduced (4 tests fail) | ⚠️ Warning | Fails on the safe side. It now stops merges too |
| WR-03, WR-04, WR-09 | Scripts unchanged, not rerun | ⚠️ Warning | No must-have covers them |
| IN-05, IN-06, IN-07 | Reproduced | ℹ️ Info | With `prek install` deleted from the setup task, the test named for it still passes. `git am` runs no check and is not listed |

WR-01 and WR-07 are fixed. `01-REVIEW-DISPOSITION.md` still lists both as open.

### Anti-Patterns Found

No `TBD`, `FIXME`, `XXX`, `noqa`, or `type: ignore` in the Python and TOML files. No stubs beyond the intended package
skeletons.

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| `tests/functional/test_hooks.py` | 38-45 | `args` and `pass_filenames` not compared | 🛑 Blocker | The gap |
| `DEVELOPMENT.md` | 59-60 | `git merge --abort` offered without its limits | ⚠️ Warning | WR-10, WR-11 |

### Human Verification Required

These do not go away when the gap is closed. Nothing here has been answered or accepted.

#### 1. The README, from GitHub

**Test:** Push `main`, then read the README from the top as someone who has never seen the project, and follow its setup steps in a new directory.
**Expected:** The image shows, the steps work in the order given, and it is clear what works today and what does not exist yet.
**Why human:** Whether a page is clear to a newcomer is a judgment. Until `main` is pushed, the documented steps do not get this work for anyone else.

#### 2. ADR status of the seven drafts

**Test:** Read each record that this phase left as a draft. The summary lists them. For each one, say which ADR status it gets: draft, provisional, or adopted.
**Expected:** Each record says what you decided, and carries the status you gave it.
**Why human:** Only the project owner moves a decision to another ADR status.

- `2026-12-23-commit-hooks.md`: new. A merge runs the branch's code before the merge commit exists (T-01-22), and cherry-pick, revert, rebase, and merges on GitHub run no check (T-01-23)
- `2026-12-23-httpx-ban-enforcement.md`
- `2026-12-23-import-contracts.md`: a dynamic import escapes the package and core rules, accepted so far for `httpx` only
- `2026-12-23-package-versions.md`
- `2026-12-23-ruff-markdown.md`
- `2026-12-23-guardrail-self-checks.md`: Ruff can rewrite Python files that Git does not track
- `2026-12-23-python-testing.md`: see check 5

#### 3. The prohibitions

**Test:** Confirm the four rows of the Prohibitions table.
**Expected:** All four hold.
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

**The test that protects the hooks can be fooled (WR-05).** `test_a_commit_runs_every_check` exists so that nobody has to
notice by eye when a hook stops doing its job. It compares the command, but not two other fields that change what runs.
Leaving out `pass_filenames = false` is an easy slip when a hook is added, because it has to be written by hand each
time. After it, the pytest hook ran only the tests in the commit's own files and passed. No later phase in the roadmap
picks this up, so it is not deferred.

The fix is two conditions in one test. Four small corrections belong in the same round, because they concern the same
hooks and the same page:

- `DEVELOPMENT.md` and the draft commit hooks record: restore the files Ruff changed before `git merge --abort` (WR-10)
- The same two: run `uv sync --locked` after aborting a merge that changed dependencies (WR-11)
- `DEVELOPMENT.md`: add `git am` to the list of commands that run no check (IN-07)
- `test_setup_installs_the_hook_for_every_stage`: also require the `prek install` step (IN-06)

If the project owner would rather leave the test as it is, this entry in the frontmatter closes the gap without code.
Only the owner can decide that:

```yaml
overrides:
  - must_have: "A check of `uv run poe check` that runs on commits but not on merges, or that covers less than its task there, fails a test"
    reason: "{why comparing the command and the stages is enough}"
    accepted_by: "{name}"
    accepted_at: "{ISO timestamp}"
```

---

_Verified: 2026-12-23T04:46:25Z_
_Verifier: Claude (gsd-verifier)_

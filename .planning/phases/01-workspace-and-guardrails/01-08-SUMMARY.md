---
phase: 01-workspace-and-guardrails
plan: 08
subsystem: docs
tags: [readme, okf, decisions, version-targets, uv, prek]

requires:
  - phase: 01-workspace-and-guardrails
    provides: "Plans 01 to 07: seven packages, the check command, the commit hooks, and the setup task"
provides:
  - "README setup part and package list"
  - "DEVELOPMENT.md section \"Working on the code\""
  - "Version targets for poethepoet, setuptools-scm, and deptry"
  - "Records that match the finished code, with the drafts that wait for the owner listed below"
affects: [phase-02, phase-04, phase-verification]

actuals:
  tokens: 7636
  tasks: 2
  commits: 2
plan_head_before: cfca3e0f85d77c75874d24af5c1a51a480bb1f57e772e3f0b35ada63b1686735
plan_head_after: 697ea2ce6cbeb3297b16c86484306b91343b46948a5039a1767a4d580a7bb15e

tech-stack:
  added: []
  patterns:
    - "A new ingest or storage package goes into five root lists and the CLI's forbidden list"

key-files:
  created:
    - knowledge/decisions/2026-12-23-python-testing.md
  modified:
    - README.md
    - DEVELOPMENT.md
    - TODO.md
    - knowledge/standards/version-targets.md
    - knowledge/decisions/2026-12-23-import-contracts.md
    - knowledge/decisions/2026-12-23-package-versions.md
    - knowledge/decisions/2026-12-23-guardrail-self-checks.md
    - knowledge/decisions/index.md
    - knowledge/log.md

key-decisions:
  - "No decision was made for the owner: every record written or rewritten here is a draft"
  - "The network guard's limits are a new draft that builds on the adopted testing record, which was not edited"

requirements-completed: [DOCS-01, DOCS-02, WORK-04]

coverage:
  - id: D1
    description: "The README gets a stranger from a clone to a passing check, shows the image, and says what works today"
    requirement: "DOCS-01"
    verification:
      - kind: manual_procedural
        ref: "clean clone of 697ea2c: uv run poe setup, uv run poe check (58 passed), image in git lfs ls-files, tree clean"
        status: pass
    human_judgment: true
    rationale: "Whether the page is clear to a newcomer is a judgment (Task 1 human check)"
  - id: D2
    description: "DEVELOPMENT.md says how to work on the code, the failing-test commit included"
    requirement: "DOCS-01"
    verification:
      - kind: manual_procedural
        ref: "throwaway clones: each quoted command and the adding-a-package steps run; hook, range, and tag behavior reproduced"
        status: pass
    human_judgment: false
  - id: D3
    description: "TODO.md lists no finished item and keeps commitizen, CI, and the staleness check"
    verification:
      - kind: other
        ref: "third verify command of Task 1"
        status: pass
    human_judgment: false
  - id: D4
    description: "Every choice of Task 2 has a record, and each record matches the finished code"
    requirement: "DOCS-02"
    verification:
      - kind: other
        ref: "validate.py knowledge --strict (0 errors, 0 warnings); check-knowledge-attributes.py; a grep for each choice"
        status: pass
    human_judgment: true
    rationale: "Only the project owner moves a record to another ADR status (Task 2 human check)"
  - id: D5
    description: "Version targets hold rows for poethepoet, setuptools-scm, and deptry"
    requirement: "DOCS-02"
    verification:
      - kind: other
        ref: "grep for the three rows; versions from the PyPI JSON API on 2026-12-23"
        status: pass
    human_judgment: false

duration: 4min
completed: 2026-12-23
status: complete
---

# Phase 1 Plan 08: Documentation and Records Summary

**The README now takes a new developer from clone to passing check, `DEVELOPMENT.md` explains the checks, hooks, and
package rules, and every choice of the phase has a record, with nothing moved out of draft**

## Performance

- **Duration:** about 4 min from the recorded start, after the required reading
- **Started:** 2026-12-23T01:20:54Z
- **Completed:** 2026-12-23T01:25Z
- **Tasks:** 2
- **Files changed:** 10, plus `REQUIREMENTS.md` and this summary

## Accomplishments

- A clean clone of the committed state passes `uv run poe setup` and `uv run poe check`: 58 tests, 5 contracts kept.
- README, `DEVELOPMENT.md`, and `TODO.md` describe what exists after Phase 1.
- Three drafts were rewritten to match the code, and one new draft states what the network guard does not stop.
- The six records settled on 2026-12-22 are still provisional or adopted, and were not changed (D-12).

## Task Commits

1. **Task 1: The README gets a stranger to a working clone** - `2b182d8` (docs)
2. **Task 2: Every decision of the phase has a record that matches what was built** - `697ea2c` (docs)

## Choices and their records

All paths are under `knowledge/decisions/`.

| Choice | Record | ADR status |
|---|---|---|
| deptry once per package, from a test (D-13) | `2026-12-23-undeclared-imports.md` | provisional |
| `kwatz-cli` may depend on `kwatz-core` (D-14) | `2026-12-23-cli-dependencies.md` | provisional |
| `~=` ranges between Kwatz packages, unchecked by uv (D-15) | `2026-12-23-workspace-dependency-ranges.md` | provisional |
| The `httpx` ban, `httpxyz` and dynamic imports included (D-16) | `2026-12-23-httpx-ban-enforcement.md` | draft |
| Failing-test commits with `SKIP=pytest,ty` (D-17) | `2026-12-23-failing-test-commits.md` | provisional |
| Shape of the import-linter contracts | `2026-12-23-import-contracts.md` | draft |
| Versions from each package's own tags | `2026-12-23-package-versions.md` | draft |
| Ruff leaves Markdown alone | `2026-12-23-ruff-markdown.md` | draft |
| Self-checks, and hooks over the whole tree | `2026-12-23-guardrail-self-checks.md` | draft |
| Test paths and the reach of the network guard | `2026-12-23-python-testing.md` | draft |

## Drafts that wait for an ADR status

For each, the owner says draft, provisional, or adopted.

- `2026-12-23-httpx-ban-enforcement.md` (unchanged here)
- `2026-12-23-import-contracts.md` (rewritten)
- `2026-12-23-package-versions.md` (rewritten)
- `2026-12-23-ruff-markdown.md` (unchanged here)
- `2026-12-23-guardrail-self-checks.md` (rewritten, with a new title)
- `2026-12-23-python-testing.md` (new)

Older drafts from 2026-12-22, from project definition, are not part of this phase and were not touched.

## Open for the project owner

None of these has been accepted. Each is stated in a draft above.

1. **Ruff hooks read the whole tree,** so a commit checks, and can rewrite, untracked `.py` files. Reproduced here.
2. **The network guard blocks only `socket.connect`.** The adopted testing record says tests can never reach the
   network. Details are in 01-03-SUMMARY, "Network guard limits".
3. **`importlib.import_module` escapes the package and core contracts too.** D-16 accepted it for the `httpx` ban only.
   Reproduced here for a core module importing an adapter and an outside library.

## Human checks

Both are left for the end of the phase (`human_verify_mode: end-of-phase`).

1. Read the README as a newcomer and follow its setup steps in a new directory.
2. Give each draft above its ADR status.

## Verification

| Check | Result |
|---|---|
| Three verify commands of Task 1 | all exit 0 |
| `validate.py knowledge --strict` and `check-knowledge-attributes.py` | 0 errors, 0 warnings; exit 0 |
| Version target rows | present |
| A record naming each choice | present; run in an equivalent form, see Deviations |
| Six settled records provisional or adopted | 6 of 6 |
| Clean clone: setup, check, LFS image, clean tree | exit 0 |
| Shared `.git/config` and hooks before and after the clone runs | same checksum |

In throwaway clones: `poe setup` turned a pointer file into the image; a new worktree could not commit before
`uv sync`, where `pytest` ran from `PATH`; a failing test was accepted only with the skip, and the next unrelated commit
was refused; a tag showed only after `uv sync --reinstall-package`; a range of `~=5.0` passed `uv sync` and
`uv lock --check` and reached the wheel; an eighth package added by the written steps passed `poe check` with 61 tests.

## Files Created/Modified

- `README.md` - status, prerequisites, setup, check command, worktree note, `packages/` and `tests/`, package list
- `DEVELOPMENT.md` - "Working on the code"
- `TODO.md` - finished items removed, staleness check kept
- `knowledge/standards/version-targets.md` - three rows and who approved them
- `knowledge/decisions/`, `knowledge/log.md` - as listed above

## Decisions Made

None on the owner's behalf. No interface registration is due: nothing is published to an outside subscriber yet.

**WORK-05:** the import ban is done. Its aiohttp half belongs to Phase 4.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] The steps for adding a package name a sixth list**
- **Found during:** Task 1
- **Issue:** The plan says to add a package to five lists in the root file. An ingest or storage package also has to go
  into `forbidden_modules` of `cli-is-a-client`, or `test_workspace.py` fails.
- **Fix:** `DEVELOPMENT.md` names that list, and the README package table, as steps.
- **Verification:** The steps were followed in a throwaway clone and `poe check` passed.
- **Committed in:** `2b182d8`

**2. [Rule 3 - Blocking] One verify command was run in another form**
- **Found during:** Task 2
- **Issue:** A hook ("Secret read guard") refused a Bash call because it piped `grep` output into `xargs`. The call also
  held the Task 2 file edits, so none of it ran.
- **Fix:** The edits were made with the Write and Edit tools. The check was run with the record names on the command
  line, as the hook's message suggests, over the same ten files the plan's `grep -l` selects.
- **Verification:** Every choice was found.

**Additions beyond the plan's page contents:** `DEVELOPMENT.md` also states that hooks can rewrite untracked files, that
the network guard is narrow, and that untagged packages are outside `~=0.1`.

---

**Total deviations:** 2 auto-fixed (1 bug, 1 blocking)
**Impact on plan:** None on scope.

## Issues Encountered

**The README's steps work for a newcomer only after these commits are pushed.** The repository is public and
`git clone https://github.com/whardier/kwatz.git` works, but `origin/main` was still at `aad1b87`, before Phase 1, so a
clone from GitHub has no `poe setup` yet. Setup was verified on a local clone of the committed state.

## Library documentation

Context7 was available. No lookup failed.

| Library | Context7 ID | Looked up |
|---|---|---|
| uv | `/astral-sh/uv` | automatic Python downloads (the README says uv downloads Python 3.14) |

Other statements about prek, Git LFS, poethepoet, and uv were run in throwaway clones or in plans 01 to 07, and not
looked up again. The `pytest-socket` gaps (`connect_ex`, `sendto`, DNS, subprocesses, collection time) come from the
probe and source reading of plan 03 and were not rerun here.

## User Setup Required

None beyond what plan 07 reported: `uv sync --locked` in the main checkout before its next commit.

## Next Phase Readiness

- Phase 2 can start on failing tests; `DEVELOPMENT.md` says how to commit them.
- `REQUIREMENTS.md` now marks DOCS-01, DOCS-02, and WORK-04 complete, as `requirements.ready-ids` reported them ready.
  The two human checks above are still open.
- `STATE.md` and `ROADMAP.md` were not changed.

## Self-Check: PASSED

`README.md`, `DEVELOPMENT.md`, `TODO.md`, `knowledge/standards/version-targets.md`, and
`knowledge/decisions/2026-12-23-python-testing.md` exist, and `2b182d8` and `697ea2c` are ancestors of HEAD.

---
*Phase: 01-workspace-and-guardrails*
*Completed: 2026-12-23*

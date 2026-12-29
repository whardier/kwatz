---
phase: 01
review: 01-REVIEW.md
titles: json
findings:
  - id: WR-17
    severity: warning
    disposition: open
    title: "The knowledge checker refuses a correct index when text follows an entry"
  - id: WR-18
    severity: warning
    disposition: open
    title: "The knowledge hook runs whatever `python3` is on `PATH` (earlier WR-02)"
  - id: WR-19
    severity: warning
    disposition: open
    title: "A decision record with a wrong or missing `type` skips every check (earlier WR-03)"
  - id: WR-20
    severity: warning
    disposition: open
    title: "Frontmatter is cut at the first `---` found anywhere, also inside a value (earlier WR-04)"
  - id: WR-21
    severity: warning
    disposition: open
    title: "`uv run` updates a stale lockfile before anything can refuse it (earlier WR-06)"
  - id: WR-22
    severity: warning
    disposition: open
    title: "The parity test passes when `uv run poe check` repairs files instead of reporting them (earlier WR-15)"
  - id: WR-23
    severity: warning
    disposition: open
    title: "A tool's ignored cache directory under `packages/` makes every commit fail (earlier WR-16)"
  - id: IN-11
    severity: info
    disposition: open
    title: "An index line for a decision that no longer exists is not reported (earlier IN-02)"
  - id: IN-12
    severity: info
    disposition: open
    title: "The guide no longer says that `tests/conftest.py` sees the `KWATZ_` variables"
  - id: IN-13
    severity: info
    disposition: open
    title: "The guide says to list only the first `tests/support/` directory"
  - id: IN-14
    severity: info
    disposition: open
    title: "The guide does not mention the knowledge attributes hook"
  - id: IN-15
    severity: info
    disposition: open
    title: "Two passages describe work as open that is done"
  - id: WR-06
    severity: warning
    disposition: open
    title: "`uv run` updates a stale lockfile before `uv sync --locked` can refuse it"
  - id: WR-15
    severity: warning
    disposition: open
    title: "The parity test passes when `uv run poe check` repairs files instead of reporting them"
  - id: WR-16
    severity: warning
    disposition: open
    title: "A tool's ignored cache directory under `packages/` makes every commit fail"
  - id: IN-01
    severity: info
    disposition: open
    title: "The guide does not say that a Unix socket is refused inside a test"
  - id: IN-03
    severity: info
    disposition: open
    title: "`DEVELOPMENT.md` says `.reference/local/` is empty, and it is not"
  - id: IN-10
    severity: info
    disposition: open
    title: "The draft record leaves out what counts as a package and the rule on dot directories"
  - id: WR-12
    severity: warning
    disposition: open
    title: "The way out of a refused merge leaves Ruff's rewrites of other files behind"
  - id: WR-13
    severity: warning
    disposition: open
    title: "After an aborted merge that adds a package, every commit fails"
  - id: WR-14
    severity: warning
    disposition: open
    title: "A check can be dropped from `uv run poe check` and no test notices"
  - id: IN-08
    severity: info
    disposition: open
    title: "Two conditions of the parity test have no case"
  - id: IN-09
    severity: info
    disposition: open
    title: "The guide does not say which name to restore for a renamed file"
  - id: WR-02
    severity: warning
    disposition: open
    title: "The knowledge hook runs whatever `python3` is on `PATH`"
  - id: WR-03
    severity: warning
    disposition: open
    title: "A decision record with a wrong or missing `type` skips every check"
  - id: WR-04
    severity: warning
    disposition: open
    title: "Frontmatter is cut at the first `---` found anywhere, including inside a value"
  - id: WR-05
    severity: warning
    disposition: open
    title: "The hook parity test passes when a hook is weakened or never runs on a commit"
  - id: WR-08
    severity: warning
    disposition: open
    title: "A leftover package directory makes every commit fail"
  - id: WR-09
    severity: warning
    disposition: open
    title: "`skill-drift.py` passes an active skill that records no source"
  - id: WR-10
    severity: warning
    disposition: open
    title: "`git merge --abort` fails after Ruff rewrites a file in a refused merge"
  - id: WR-11
    severity: warning
    disposition: open
    title: "An aborted merge leaves its dependencies installed, and later checks use them"
  - id: IN-02
    severity: info
    disposition: open
    title: "An index line for a decision that no longer exists is not reported"
  - id: IN-04
    severity: info
    disposition: open
    title: "`skill-drift.py` depends on the current directory and leaves cleanup to the garbage collector"
  - id: IN-05
    severity: info
    disposition: open
    title: "No canary covers the IPv6 half of the network guard"
  - id: IN-06
    severity: info
    disposition: open
    title: "`test_setup_installs_the_hook_for_every_stage` does not look at `setup`"
  - id: IN-07
    severity: info
    disposition: open
    title: "The list of Git commands that run no check leaves out `git am`"
  - id: WR-01
    severity: warning
    disposition: open
    title: "Merge commits reach `main` with no check run"
  - id: WR-07
    severity: warning
    disposition: open
    title: "The settings guard misses lowercase names and wider fixtures"
open: 38
total: 38
recorded: 2026-12-29T22:51:30.975Z
---

# Phase 01: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-17 | warning | open | - |
| WR-18 | warning | open | - |
| WR-19 | warning | open | - |
| WR-20 | warning | open | - |
| WR-21 | warning | open | - |
| WR-22 | warning | open | - |
| WR-23 | warning | open | - |
| IN-11 | info | open | - |
| IN-12 | info | open | - |
| IN-13 | info | open | - |
| IN-14 | info | open | - |
| IN-15 | info | open | - |
| WR-06 | warning | open | - (not in the current review) |
| WR-15 | warning | open | - (not in the current review) |
| WR-16 | warning | open | - (not in the current review) |
| IN-01 | info | open | - (not in the current review) |
| IN-03 | info | open | - (not in the current review) |
| IN-10 | info | open | - (not in the current review) |
| WR-12 | warning | open | - (not in the current review) |
| WR-13 | warning | open | - (not in the current review) |
| WR-14 | warning | open | - (not in the current review) |
| IN-08 | info | open | - (not in the current review) |
| IN-09 | info | open | - (not in the current review) |
| WR-02 | warning | open | - (not in the current review) |
| WR-03 | warning | open | - (not in the current review) |
| WR-04 | warning | open | - (not in the current review) |
| WR-05 | warning | open | - (not in the current review) |
| WR-08 | warning | open | - (not in the current review) |
| WR-09 | warning | open | - (not in the current review) |
| WR-10 | warning | open | - (not in the current review) |
| WR-11 | warning | open | - (not in the current review) |
| IN-02 | info | open | - (not in the current review) |
| IN-04 | info | open | - (not in the current review) |
| IN-05 | info | open | - (not in the current review) |
| IN-06 | info | open | - (not in the current review) |
| IN-07 | info | open | - (not in the current review) |
| WR-01 | warning | open | - (not in the current review) |
| WR-07 | warning | open | - (not in the current review) |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.

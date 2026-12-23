---
phase: 01
review: 01-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: open
    title: "Merge commits reach `main` with no check run"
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
  - id: WR-06
    severity: warning
    disposition: open
    title: "`uv run` updates a stale lockfile before `uv sync --locked` can refuse it"
  - id: WR-07
    severity: warning
    disposition: open
    title: "The settings guard misses lowercase names and wider fixtures"
  - id: WR-08
    severity: warning
    disposition: open
    title: "A leftover package directory makes every commit fail"
  - id: WR-09
    severity: warning
    disposition: open
    title: "`skill-drift.py` passes an active skill that records no source"
  - id: IN-01
    severity: info
    disposition: open
    title: "The network guard also blocks `localhost` by name and Unix sockets"
  - id: IN-02
    severity: info
    disposition: open
    title: "An index line for a decision that no longer exists is not reported"
  - id: IN-03
    severity: info
    disposition: open
    title: "`DEVELOPMENT.md` says `.reference/local/` is empty, and it is not"
  - id: IN-04
    severity: info
    disposition: open
    title: "`skill-drift.py` depends on the current directory and leaves cleanup to the garbage collector"
open: 13
total: 13
recorded: 2026-12-23T01:32:46.111Z
---

# Phase 01: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | open | - |
| WR-02 | warning | open | - |
| WR-03 | warning | open | - |
| WR-04 | warning | open | - |
| WR-05 | warning | open | - |
| WR-06 | warning | open | - |
| WR-07 | warning | open | - |
| WR-08 | warning | open | - |
| WR-09 | warning | open | - |
| IN-01 | info | open | - |
| IN-02 | info | open | - |
| IN-03 | info | open | - |
| IN-04 | info | open | - |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.

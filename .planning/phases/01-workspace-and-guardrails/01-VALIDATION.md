---
phase: "01"
slug: "workspace-and-guardrails"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-12-22"
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution. Seeded from `01-RESEARCH.md`
> § Validation Architecture.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.2.0, with asyncio, typeguard, and cov plugins |
| **Config file** | root `pyproject.toml` `[tool.pytest]` |
| **Quick run command** | `uv run pytest --no-cov -q` |
| **Full suite command** | `uv run poe check` |
| **Estimated runtime** | about 6 s of tests (71) |

---

## Sampling Rate

- **After every task commit:** Run `uv run pytest --no-cov -q`
- **After every plan wave:** Run `uv run poe check`
- **Before `/gsd-verify-work`:** `uv run poe check`, `uv run --no-sync prek run --all-files`, and the clean-clone step
  must be green
- **Max feedback latency:** 60 seconds (target; tests take about 5 s)

---

## Per-Requirement Verification Map

Task IDs are those of the phase's PLAN.md files.

| Requirement | Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|----------|-----------|-------------------|-------------|--------|
| WORK-01 | seven packages build and import | smoke | `uv run pytest packages -q --no-cov` | ✅ | ✅ green |
| WORK-01 | a clean clone syncs | smoke | `git clone . "$d/c" && uv sync --locked --directory "$d/c"` | gate step | ✅ green |
| WORK-02 | violations rejected | functional | `uv run pytest tests/functional/test_contracts.py --no-cov` | ✅ | ✅ green |
| WORK-02 | every package directory is registered; none is hidden from uv | functional | `uv run pytest tests/functional/test_workspace.py tests/functional/test_dependencies.py --no-cov` | ✅ | ✅ green |
| WORK-03 | one command, same checks on commit | smoke | `uv run poe check && uv run --no-sync prek run --all-files` | ✅ | ✅ green |
| WORK-03 | every check runs before a merge commit | functional + smoke | `uv run pytest tests/functional/test_hooks.py --no-cov && git hook run pre-merge-commit` | ✅ | ✅ green |
| WORK-03 | ambient settings are removed | functional | `uv run pytest tests/functional/test_guards.py --no-cov` | ✅ | ✅ green |
| WORK-04 | LFS image and both hook kinds | smoke | `git lfs ls-files \| grep docs/assets/kwatz.jpg && git hook list pre-commit && test -x .git/hooks/pre-push` | ✅ | ✅ green |
| DOCS-01 | README shows image and setup | smoke + review | `grep -n 'docs/assets/kwatz.jpg\|poe setup' README.md` | ✅ | ✅ green |
| DOCS-02 | records valid, statuses as chosen | smoke | `uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict` | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] root `pyproject.toml`, the seven members, `uv.lock`, `.python-version`
- [x] root `conftest.py`
- [x] `packages/*/tests/unit/test_package.py`
- [x] `tests/functional/test_contracts.py` (written before the contracts, for a red start)
- [x] `tests/functional/test_guards.py`, `test_workspace.py`, `test_dependencies.py`

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Packages are legitimate before the first lock | WORK-01 | the legitimacy check returned SUS for every package | a human reviews the package list at the planned checkpoint |
| Outbound HTTP uses aiohttp; `httpx` is weighed before it is taken | WORK-05 | a preference that no tool enforces, by the HTTP client record | review new dependencies and outbound HTTP code |
| README setup text is correct and clear | DOCS-01 | prose quality | read the README and follow it in a fresh clone |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 60s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** pending

## Validation Audit 2026-12-23

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |

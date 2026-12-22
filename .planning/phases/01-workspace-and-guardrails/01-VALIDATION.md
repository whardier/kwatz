---
phase: "01"
slug: "workspace-and-guardrails"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-22"
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution. Seeded from `01-RESEARCH.md`
> § Validation Architecture.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.2.0, with asyncio, socket, typeguard, and cov plugins |
| **Config file** | root `pyproject.toml` `[tool.pytest]` (none yet, Wave 0 creates it) |
| **Quick run command** | `uv run pytest --no-cov -q` |
| **Full suite command** | `uv run poe check` |
| **Estimated runtime** | not yet measured |

---

## Sampling Rate

- **After every task commit:** Run `uv run pytest --no-cov -q`
- **After every plan wave:** Run `uv run poe check`
- **Before `/gsd-verify-work`:** `uv run poe check`, `uv run --no-sync prek run --all-files`, and the clean-clone step
  must be green
- **Max feedback latency:** 60 seconds (target, not yet measured)

---

## Per-Requirement Verification Map

Task IDs are those of the phase's PLAN.md files.

| Requirement | Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|----------|-----------|-------------------|-------------|--------|
| WORK-01 | seven packages build and import | smoke | `uv run pytest packages -q --no-cov` | ❌ W0 | ⬜ pending |
| WORK-01 | a clean clone syncs | smoke | `git clone . "$d/c" && uv sync --locked --directory "$d/c"` | gate step | ⬜ pending |
| WORK-02 | violations rejected | functional | `uv run pytest tests/functional/test_contracts.py --no-cov` | ❌ W0 | ⬜ pending |
| WORK-03 | one command, same checks on commit | smoke | `uv run poe check && uv run --no-sync prek run --all-files` | ❌ W0 | ⬜ pending |
| WORK-04 | LFS image and both hook kinds | smoke | `git lfs ls-files \| grep docs/assets/kwatz.jpg && git hook list pre-commit && test -x .git/hooks/pre-push` | ✅ | ⬜ pending |
| WORK-05 | `httpx` and forks rejected | functional | `uv run pytest tests/functional/test_contracts.py --no-cov` | ❌ W0 | ⬜ pending |
| DOCS-01 | README shows image and setup | smoke + review | `grep -n 'docs/assets/kwatz.jpg\|poe setup' README.md` | ✅ | ⬜ pending |
| DOCS-02 | records valid, statuses as chosen | smoke | `uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] root `pyproject.toml`, the seven members, `uv.lock`, `.python-version`
- [ ] root `conftest.py`
- [ ] `packages/*/tests/unit/test_package.py`
- [ ] `tests/functional/test_contracts.py` (written before the contracts, for a red start)
- [ ] `tests/functional/test_guards.py`, `test_workspace.py`, `test_dependencies.py`

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Packages are legitimate before the first lock | WORK-01 | the legitimacy check returned SUS for every package | a human reviews the package list at the planned checkpoint |
| README setup text is correct and clear | DOCS-01 | prose quality | read the README and follow it in a fresh clone |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending

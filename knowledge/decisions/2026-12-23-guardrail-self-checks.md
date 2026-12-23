---
type: Decision
title: Keeping the checks complete
description: >-
  Tests require every check to have a commit hook and every package to be listed, and the commit hooks check the whole
  tree.
status: draft
x-adr-status: draft
tags: [testing, tooling, hooks]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T07:27:10Z" }
---

# Keeping the checks complete

## Builds on

- [Testing](2026-12-22-python-testing.md) sets the guards.
- [Code style and checks](2026-12-22-python-code-style-and-checks.md) runs the tools as local hooks.
- [Check command](2026-12-22-check-command.md) puts the type check and the tests on every commit.

## Context

**Derivation.** Origin: an agent proposal; the project owner has not been asked. The tests were proposed in the Phase 1
research and extended by the gap-closure plans of that phase. Sources:
`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`; plans 07, 12, and 13 of that phase.

A check can silently stop covering something. The tests were proposed while roadmap Phase 1 was planned
(`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). Hooks over the whole tree come from the plan that added
them (`.planning/phases/01-workspace-and-guardrails/01-07-PLAN.md`). The project owner has not been asked.

## Decision

- The root `conftest.py` removes `KWATZ_` variables, in either case, for the whole run, and again before every test.
- One test compares the checks of `uv run poe check` with the hooks that run a locked tool on commits and on merges.
  The comparison goes both ways, so a check dropped from `uv run poe check` fails the test too. It compares whole
  commands, apart from `--fix` and `--check`. A hook counts only when it holds no setting but those the test lists, has
  `language = "system"` and `always_run = true`, and writes out `pass_filenames = false`. `prek.toml` and `[tool.poe]`
  may hold no other setting than the test lists either, and `uv run poe setup` has to run `prek install`. So `args` or
  `env` on a hook, and `default_env` for every hook, fail the test.
- Another test requires every package in the root settings' lists. Canary tests fail when the variable removal, before
  collection or before each test, the network block, for each socket call and also outside a test, or the runtime type
  checks stop working.
- The Ruff, import contract, type check, and test hooks take no file names and check the whole tree on every commit,
  because a change to `pyproject.toml` alone can break a rule in a file the commit does not touch. `ty check` therefore
  covers the tests too, which is wider than the `src` and `scripts` that the code style record names.

## Alternatives considered

- **Ruff hooks on the changed files only,** as the research first had it. Not taken, for the reason above.
- **Refuse `args` and require `pass_filenames = false`,** the shorter fix that the code review of the phase proposed.
  Not taken, because `env`, `language`, and `default_env` got past it.

## Consequences

- Commits take longer as the tree grows.
- A harmless setting, such as a hook's `description`, fails the test too, until it is added to the test's list.
- The parity test cannot see `SKIP`, `PREK_SKIP`, or `PYTEST_ADDOPTS` set in the shell, a commit with `--no-verify`, a
  clone where the hooks are not installed, or a setting of a tool itself, such as pytest's `testpaths`, which narrows
  the task and the hook alike. Nor can it see a check taken out of both lists, the command and the hooks.
- A hook that runs a locked tool over the whole tree has to be a check of `uv run poe check` as well.
- A commit also checks Python files that Git does not track yet, and Ruff can rewrite such a file or refuse the commit
  over it. The project owner has not accepted this.
- A new clone or worktree needs `uv sync` before its first commit. Without an environment a hook fails, or runs a tool
  of the same name from `PATH`.

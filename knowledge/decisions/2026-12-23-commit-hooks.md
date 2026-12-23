---
type: Decision
title: Commit hooks on merges. Every check runs before a merge commit
description: prek installs a pre-merge-commit hook beside the pre-commit hook, so a merge without conflicts runs every check of `uv run poe check` before the merge commit is made.
status: draft
x-adr-status: draft
tags: [hooks, git, tooling]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T05:55:20Z" }
---

# Commit hooks on merges. Every check runs before a merge commit

## Builds on

- [Commit hooks](2026-12-22-commit-hooks.md) puts `prek.toml` in place and installs the hook once per clone.
- [Check command](2026-12-22-check-command.md) puts the type check and the tests on every commit.

## Context

Merges ran no check. For a merge without conflicts Git runs `pre-merge-commit`, not `pre-commit`, and `prek.toml`
named only the second. Two branches that each passed could merge into a tree that broke an import contract, with
nothing reported. Work reaches `main` through merges in this repository. The phase verification found this
(`.planning/phases/01-workspace-and-guardrails/01-VERIFICATION.md`). The agent proposed the change; the project owner
has not been asked.

## Decision

- `default_install_hook_types` in `prek.toml` is `pre-commit` and `pre-merge-commit`, so `prek install` installs both
  hooks.
- `default_stages` names the same two stages, so every check of `uv run poe check` runs on commits and on merges.
- A merge that changes a `pyproject.toml` or `uv.lock` first runs `uv sync --locked --offline`, in the `uv-sync` hook
  before the checks. The checks use `uv run --no-sync`, so without it a branch that adds a dependency could not be
  merged. `--locked` takes what the merged `uv.lock` names, and `--offline` takes it from uv's cache, so the
  [commit hooks](2026-12-22-commit-hooks.md) rule that nothing is fetched holds.
- A test requires both: each check needs a hook that is eligible at both stages and runs the task's whole command, and
  both hook types have to be installed.

## Alternatives considered

- **Leave merges to the next commit or to CI.** Not proposed: there is no CI yet, and the next commit finds the break
  after it is already on the branch.
- **Update the environment by hand for each merge that changes dependencies.** Not proposed: Git would refuse the merge
  first, the automated merges of agent branches included.
- **A hook that compares the environment with `uv.lock` before the checks,** with `uv sync --locked --offline --check`.
  The code review of the phase suggested it. It has not been tried as a hook, and the phase verification asked for the
  documentation only.

## Consequences

- When a package that the merged lockfile names is not in uv's cache, the merge is refused and stays in progress;
  `uv sync --locked` and then `git commit` finish it.
- A merge takes as long as a commit. A merge that fails a check stays in progress until it is fixed and committed, or
  undone with `git merge --abort`. When Ruff has rewritten a file of the merge, the abort fails until
  `git restore <file>` has been run for each such file, by name.
- Residual risk: an aborted merge leaves the environment as the `uv-sync` hook set it, and later checks can pass because
  of it. `uv sync --locked` corrects it, but no hook or check runs it after an abort. The project owner has
  not accepted this risk.
- The built-in file hooks `check-added-large-files`, `check-shebang-scripts-are-executable`, `end-of-file-fixer`,
  `trailing-whitespace`, and `pretty-format-json` name their own stages, so they still run on ordinary commits only.
- An existing clone needs `uv run poe setup` once more, in its main checkout and not in a linked worktree.
- A merge with conflicts is finished by `git commit`, which does not run `uv-sync`; when it changes dependencies,
  `uv sync --locked` comes first.
- `git cherry-pick`, `git revert`, and `git rebase` still run no check on the commits that they make without stopping,
  and `git rebase --continue` runs none either. `git am`, also with `--continue`, a merge made on GitHub, and anything
  with `--no-verify` run none.
- Merging a branch runs that branch's code, its tests included, before the merge commit exists.

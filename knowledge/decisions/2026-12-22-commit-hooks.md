---
type: Decision
title: Commit hooks. prek built-ins and sorted JSON
description: prek.toml runs prek's built-in file checks on every commit and rewrites project-owned JSON with sorted keys, so a diff shows only what changed.
status: draft
x-adr-status: draft
tags: [hooks, json, formatting]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T18:06:16Z" }
---

# Commit hooks. prek built-ins and sorted JSON

## Builds on

[Code style and checks](2026-12-22-python-code-style-and-checks.md) makes `prek` the hook runner, lists the standard
file checks, and says project tools run as local hooks from the locked environment. This record creates `prek.toml`
before the Python project exists, with the file checks only, and adds one hook that record does not list: a JSON
formatter.

## Context

On 2026-12-22 the project owner asked that JSON files be "diff stable" and sorted, with `jq` "or something else",
and then asked to set up `prek`, pointing at the `prek.toml` files in their other repositories as examples.

Two tracked JSON files belong to the project, `.claude/settings.json` and `.planning/config.json`. Both are written
by tools (Claude Code and GSD) and by hand, and neither was in sorted order.

The hook list, the exclusions, and the choice of formatter below were proposed by the agent. The project owner has
not yet confirmed them, which is why this record is a draft.

## Decision

- `prek.toml` at the repository root uses `repo = "builtin"` hooks and scripts in this repository. Nothing is
  fetched and no hook carries a revision of its own.
- Read-only checks run on every tracked file: `check-added-large-files`, `check-merge-conflict`,
  `detect-private-key`, `check-json`, `check-toml`, `check-yaml`.
- File-modifying hooks: `end-of-file-fixer`, `trailing-whitespace` (keeping Markdown's two-space line break),
  `check-shebang-scripts-are-executable`, and `pretty-format-json --autofix --no-ensure-ascii`.
- Project-owned JSON therefore has sorted object keys at every level, two-space indentation, UTF-8 characters left
  unescaped, and one trailing newline.
- There is no repository-wide `exclude`, because it would also switch off the read-only checks. Each
  file-modifying hook excludes the files this repository does not own: `.reference/`, `.claude/skills/`, and the
  paths GSD installs under `.claude/`. The whitespace hooks also skip `.gitignore`, where a trailing space can be
  significant.
- One local hook, `knowledge-attributes`, runs `scripts/check-knowledge-attributes.py`; see the
  [ADR status](2026-12-22-adr-status.md) record.
- Each clone installs the hook once with `prek install`.

## Alternatives considered

- **A script that runs `jq --sort-keys`.** The project owner's first suggestion. Not chosen: it adds a script to
  maintain and a tool every contributor must install, and the hook runner already ships the same formatting.
  `jq -S --indent 2` and the hook were not compared byte for byte.
- **The published `pre-commit-hooks` repository at a pinned revision,** as the example configurations use. Not
  chosen: prek ships the same hooks built in, and `pretty-format-json` is only available as a built-in.
- **The published uv lock hook.** Not chosen: the code style record already rules it out in favor of a local hook.
- **A commitizen hook for commit messages,** as the example configurations use. Left out, not rejected: it is a
  published hook with its own revision, which the code style record avoids for project tools, and nothing was said
  about it for this repository.

## Consequences

- A commit that includes an unsorted JSON file, a missing final newline, or trailing whitespace stops once while
  the hook rewrites the file; staging the rewrite and committing again succeeds.
- Checked on 2026-12-22 with prek 0.5.3 and 0.6.2: every hook passes on the whole repository; an unsorted JSON
  file is rewritten; a JSON file under `.claude/skills/` is left alone. After sorting, GSD's resolver still read
  `.planning/config.json`, and a GSD `config-set` write left the sorted layout unchanged.
- Whether Claude Code keeps the order when it rewrites `.claude/settings.json` was not checked. If it does not, the
  hook restores it at the next commit.
- The Python hooks from the code style record (`uv-lock`, Ruff, the import contracts, staleness checks) are still
  to be added, as local hooks, when the Python project exists.
- The hook list in the `python-code-style` skill does not include `pretty-format-json` or
  `check-shebang-scripts-are-executable`. It changes at the next skill sync.
- CI does not run the hooks yet, so only clones with the hook installed are protected.

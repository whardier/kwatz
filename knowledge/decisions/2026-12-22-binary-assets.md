---
type: Decision
title: Binary assets. Images are stored through Git LFS
description: >-
  Images in this repository are stored through Git LFS under docs/assets, so Git history holds pointers and not the
  files.
x-adr-status: adopted
tags: [repository, git-lfs]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# Binary assets. Images are stored through Git LFS

## Context

**Derivation.** Origin: the project owner's answer to a question from the agent. Asked on 2026-12-22 (20:37 UTC) where
the project image should go, they gave the answer quoted below. They adopted the record the same day (23:29 UTC) by
choosing the option the agent recommended. Sources: the Claude Code session of 2026-12-22; `.planning/PROJECT.md`, Key
Decisions.

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being
defined on 2026-12-22. Asked where the project image should go, the project owner answered: "docs/assets as is is fine
for now.. include requirements for git-lfs if needed.. I don't like blobs like this in source if it can be avoided. will
need to install git-lfs properly in the repo and then follow up with prek again for hooks it needs to be involved with."

The project owner adopted this record on 2026-12-22.

## Decision

1. Images live in `docs/assets/`.
2. `.gitattributes` sends `docs/assets/*.jpg` and `docs/assets/*.png` through Git LFS.
3. A clone needs Git LFS installed, and `git lfs install` run once.

## Alternatives considered

- **Committing the image directly.** Not chosen; the project owner does not want large binary files in source.

## Consequences

- Git LFS adds its own hooks (`pre-push`, `post-checkout`, `post-commit`, `post-merge`) beside prek's `pre-commit`.
  The research tested that they coexist, and warns that `prek install --force` after adding a `pre-push` hook would
  remove the LFS one.
- Without Git LFS, the README image arrives as a text pointer.

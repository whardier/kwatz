# Reference skill sync log

Durable cross-run log of syncing reference skills (`.reference/*`) into active skills (`.claude/skills`). Read it before
a sync to see prior resolutions; each run adds or refreshes its own dated section and preserves earlier entries.

Newest run first. Each run records the reference roots it read, routing collisions, prescriptive contradictions, and how
each was resolved. On a re-run of the same date, refresh that date's section in place. New resolution rows take the
next free R (routing) or C (contradiction) ID.

## 2026-12-21 (setup, no sync run yet)

The process was carried over from another project on this date. No plan has been written and nothing has been
consolidated.

- **Reference roots:** `.reference/skills.sh/.agents/skills/` (24 skills, pinned in
  `.reference/skills.sh/skills-lock.json`) and `.reference/local/.agents/skills/` (empty).
- **Active skills:** `okf-generate` and `okf-consume`, copied through unchanged on 2026-12-21, plus the three
  `skill-sync-*` skills. The other 22 reference skills are not active until a sync run consolidates them.
- **Standards:** `knowledge/standards/version-targets.md` does not exist. The first run establishes the version targets
  with the user.
- **User decisions:**
  - Use the official Open Knowledge Format skills, not the Inkeep one. See
    `knowledge/decisions/2026-12-21-record-knowledge-in-okf.md`.
  - `conventional-commit` is not vendored; `git-commit` covers Conventional Commits.
  - Docker first, on `linux/amd64` and `linux/arm64`. See
    `knowledge/decisions/2026-12-21-docker-first-on-amd64-and-arm64.md`.
  - Vendor skills as references and consolidate them. See
    `knowledge/decisions/2026-12-21-consolidate-skills-from-references.md`.

### Open items

- Run the first sync: `/skill-sync-plan`.
- Context7 is not configured in this repository. Until it is, verification falls back to canonical docs, package
  registries, and security advisories named by URL.
- `CLAUDE.md` names the `documentation-and-adrs` and `arc42-documentation` skills. Both are reference-only until the
  first sync; plan their routing against each other and against `python-architecture-patterns`.
- The local reference root has a README and no skills yet.

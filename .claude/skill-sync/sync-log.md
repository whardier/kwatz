# Reference skill sync log

Durable cross-run log of syncing reference skills (`.reference/*`) into active skills (`.claude/skills`). Read it before
a sync to see prior resolutions; each run adds or refreshes its own dated section and preserves earlier entries.

Newest run first. Each run records the reference roots it read, routing collisions, prescriptive contradictions, and how
each was resolved. On a re-run of the same date, refresh that date's section in place. New resolution rows take the
next free R (routing) or C (contradiction) ID.

## 2026-12-30 (sixth run: done)

Plan: `tmp/2026-12-30-skill-sync/plan.md`, status DONE (2026-12-30). A re-sync in 2 batches.

### Summary

- **Factored out:** None.
- **Updated:** `python-fastapi`, `python-configuration`, `python-design-patterns`, `python-error-handling` (workspace
  paths), `python-testing` (trimmed under the ceiling), `python-code-style` (the CI gate's commands and the `ty`
  and `pytest` hooks), and the sync rules and skills (no decision records). Found while writing: `scripts/skill-drift.py`
  judges only the last entry per source.
- **Refreshed:** `arc42-documentation`, `python-anti-patterns`, `python-async`, `python-design-patterns`,
  `python-error-handling`, `python-langchain`, `python-project-structure`, `python-resilience`, `python-testing`.
  Provenance only: the upstream changes need no body change.
- **Gaps filled:** None.

Nothing planned was left undone.

### Run record

- **Reference roots:** `.reference/skills.sh` re-vendored, 11 files changed; `.reference/local` unchanged.
- **Standards:** version targets checked 2026-12-30 against the PyPI JSON API and endoflife.date; all current. No
  advisory source was checked.
- **Context7:** available.
- **User decisions:** the plan was approved with both leftovers from the fifth run included; a sync writes no decision
  record.

### Results

- **Targets written:** the 12 skills under "Batches written", the sync rules, and the three `skill-sync-*` skills.
- **Estimated tokens, before -> after:** always-on 2,611 -> 2,611; activation 58,238 -> 58,800; on demand
  38,616 -> 38,616. Activation grew from the added `sources` entries and the `ty` and `pytest` hook example.
- **Corrections:** 6 rows below, none a security fix.
- **Review:** integrity, security and staleness, routing, standards, and drift pass. No file is over the ceiling.

### Contradiction resolutions

| ID  | Conflict | Resolution | Decided by |
| --- | -------- | ---------- | ---------- |
| C47 | Upstream now chains a parse error with `from e`; `python-error-handling` uses `from None` | Keep ours | Reference text ranks last |
| C48 | Upstream retries httpx errors; `python-resilience` retries aiohttp errors | Keep aiohttp | HTTP client record |

### Open items

- The fifth run's other open items stand. Its single-package and `ty check` items are done.
- `python-testing` (11,930), `python-fastapi` (11,919), `documentation-and-adrs` (11,991), and `python-uv` (11,868)
  are just under the 12,000 ceiling. Each new `sources` entry adds about 160 characters, so the next re-sync of any
  of them needs a split or a trim.
- The adopted code style record still says `ty check` runs over `src` and `scripts`, and that where it runs is not
  decided. Neither holds since Phase 1.
- The hook example in `python-code-style` passes staged files to Ruff; the repository's hooks check the whole tree.

### Batches written

| Batch | Targets | Before -> after (characters, `SKILL.md` + references) |
| ----- | ------- | ----------------------------------------------------- |
| 1 | `arc42-documentation`, `python-anti-patterns`, `python-async` | 8,317 -> 8,479; 4,905 -> 5,068; 12,495 -> 12,659 |
| 1 | `python-design-patterns`, `python-error-handling`, `python-langchain` | 6,864 -> 7,114; 10,899 -> 11,216; 16,784 -> 16,949 |
| 1 | `python-project-structure`, `python-resilience`, `python-testing` | 9,704 -> 9,871; 16,225 -> 16,385; 26,671 -> 26,835 |
| 2 | `python-fastapi`, `python-configuration`, `python-code-style` | 27,018 -> 27,240 (about); 8,136 -> 8,329; 10,130 -> 10,673 |

### Corrections

| Skill or file | Change | Source |
| ------------- | ------ | ------ |
| `python-fastapi`, `python-configuration`, `python-design-patterns`, `python-error-handling` | Example paths follow the workspace | Project layout and workspace records |
| `python-error-handling` | The error table example moved from a CLI adapter to `shop-server`; `shop-cli` is a client of the server | Project layout record |
| `python-code-style` | `ty check` and `pytest` hooks added, "where ty runs" no longer open, `ty check src scripts` removed | `01-CONTEXT.md` D-09 and D-17; `prek.toml` |
| `consolidation-rules.md`, the three `skill-sync-*` skills | A sync writes no decision record | The user's request, 2026-12-30 |
| `scripts/skill-drift.py` | Judges the last `sources` entry per source, so kept history no longer reads as drift | Run |

No security fixes. Sources of the nine refreshed skills were compared by upstream diff, not reread in full.

## 2026-12-29 (fifth run: done)

Plan: `tmp/2026-12-29-skill-sync/plan.md`, status DONE (2026-12-29). A re-sync of 11 skills in 5 batches.

### Summary

- **Factored out:**
  - Network guards and pytest-socket, from `python-testing`, `python-anti-patterns`, and `python-fastapi`.
  - httpx as the client for the project's own outbound HTTP, from `python-testing`, `python-resilience`,
    `python-async`, `python-architecture-patterns`, and `python-uv`.
  - The single-package layout, from `python-project-structure`.
- **Updated:**
  - The skills above; `python-timestamps` (UTC); `python-packaging` (a version and tag per package);
    `documentation-and-adrs` (records are for architecture).
- **Refreshed:** None.
- **Gaps filled:** UTC conversion at the edges and query time zones; aiohttp's test server as the HTTP emulator;
  the workspace layout and import contracts across packages; found while writing, TLS failures kept out of retries,
  a same-origin check on paging links, and a path check on identifiers.

Nothing planned was left undone.

### Run record

- **Reference roots:** unchanged; `scripts/skill-drift.py` reports every skill `current`.
- **Standards:** version targets checked 2026-12-29 against the PyPI JSON API, endoflife.date, and
  keepachangelog.com; all current. No advisory source was checked.
- **Context7:** available.
- **User decisions:** tests have no socket guard
  (`knowledge/decisions/2026-12-29-no-socket-guards.md`). The plan was approved as proposed.

### Results

- **Targets written:** the 11 under "Batches written".
- **Estimated tokens, before -> after:** always-on 2,608 -> 2,611; activation 55,908 -> 58,238; on demand
  38,051 -> 38,616.
- **Corrections:** 16 rows below, three of them security fixes.
- **Review:** integrity, security and staleness, routing, standards, and drift pass. No file is over the ceiling.

### Contradiction resolutions

| ID  | Conflict | Resolution | Decided by |
| --- | -------- | ---------- | ---------- |
| C44 | The socket record says "mock"; the testing record says adapters meet an emulator | Both stand: fake the external system; adapters use an emulator | The testing record is the specific rule |
| C45 | aiohttp is preferred; FastAPI's in-process test client is httpx | Keep it in tests | HTTP client record, point 4 |
| C46 | The skill lists many cases for a record; `CLAUDE.md` allows only architecture | Follow `CLAUDE.md` | Project instructions |

### Batches written

| Batch | Targets | Before -> after (characters, `SKILL.md` + references) |
| ----- | ------- | ----------------------------------------------------- |
| 1 | `python-testing`, `python-anti-patterns`, `python-fastapi` | 24,739 -> 26,650 (about); 4,734 -> 4,905; 26,877 -> 27,018 |
| 2 | `python-timestamps` | 5,041 -> 6,620 |
| 3 | `python-resilience`, `python-async` | 14,333 -> 16,225; 11,458 -> 12,495 |
| 4 | `python-project-structure`, `python-architecture-patterns`, `python-uv`, `python-packaging` | 8,260 -> 9,704; 42,155 -> 41,659; 9,632 -> 11,868; 7,888 -> 9,537 |
| 5 | `documentation-and-adrs` | 11,996 -> 11,991 |

### Corrections

| Skill | Change | Source |
| ----- | ------ | ------ |
| `python-testing` | pytest-socket and its settings removed; `guards.md` renamed `configuration.md` | No-socket-guards record |
| `python-testing` | aiohttp `TestServer` emulator replaces `httpx.MockTransport`; aiohttp re-sends an idempotent request once after a disconnect | HTTP client record; run |
| `python-testing` | Workspace `testpaths`, `pythonpath`, `ty` `extra-paths`, `conftest.py` placement; settings variables removed in either case | Run; repository configuration |
| `python-testing` | arm64 is published and not tested; a removed record is no longer cited | No-arm64-testing record |
| `python-anti-patterns`, `python-fastapi` | Network guard wording removed | No-socket-guards record |
| `python-timestamps` | UTC inside; sources converted; a naive value read in a configured zone; query zones | Timestamps record |
| `python-timestamps` | UTC strings sort by time; `Instant.parse_iso` silently drops a disagreeing bracket | Run, Whenever 0.11.1 |
| `python-resilience` | **Security:** the retry predicate excludes TLS and certificate fingerprint failures | Context7 aiohttp; run |
| `python-resilience` | Retry only safe calls; aiohttp's own resend of idempotent methods; `ClientTimeout` replaces the default whole; `trust_env` off by default | Context7; run |
| `python-resilience`, `python-async` | aiohttp client, timeouts, limits, and lifetime replace httpx | HTTP client record |
| `python-async` | **Security:** paging refuses a next link on another origin, so credentials are not sent there | Run |
| `python-architecture-patterns` | **Security:** an identifier value object rejects empty, `.`, and `..`, which climbed out of the API path | Run, aiohttp 3.14 |
| `python-architecture-patterns`, `python-project-structure` | Workspace layout, contracts across packages and what they miss | Layout and workspace records; run |
| `python-uv` | Plain `uv sync` installs every member; `--package` sync removes others; workspace Dockerfile; `ty check` takes no paths | Run, uv 0.14.0 |
| `python-packaging` | A version per package from its own tags; a root-only `LICENSE` is left out of a member's wheel; sibling wheels needed to install | Run |
| `documentation-and-adrs` | A record only for an architectural decision the owner made or confirmed | `CLAUDE.md` |

### Open items

- `python-fastapi` and its references, `python-configuration`, `python-design-patterns`, and
  `python-error-handling` still show single-package paths.
- `python-code-style` still runs `ty check src scripts`; a virtual root has no `src/`.
- No record says how a source time that daylight saving skips or repeats is read. `python-timestamps` uses
  `"compatible"` in its example and marks it open.
- Controllers and the composition root share `kwatz-server`, so no import contract stops a controller from naming a
  capability package, which the hexagonal record allows only to wiring.
- Sharing test helpers through per-package `tests/support/` with unique module names is in two skills and in no record.
- No member sets `dist_name`, so an image build can stamp only one version on every package.
- `python-uv`, `python-fastapi`, and `python-testing` are close to the 12,000 ceiling.
- Not run: `linux/arm64` builds, GitHub workflows, and several unchanged examples. No advisory source was checked.
- `consolidation-rules.md` still sends a settled convention to a decision record, against `CLAUDE.md` (`TODO.md`).

## 2026-12-22 (fourth run: written and reviewed, done 2026-12-22)

Plan: `tmp/2026-12-22c-skill-sync/plan.md`, status DONE (2026-12-22). A re-sync directed by the user in one
instruction, scoped to the same four skills as the third run: it reverses that run's five-valued `status`. No
reference changed upstream. The user's instruction was the approval; no question was open.

### Summary

- **Factored out:**
  - The five decision values as values of OKF's `status`, from `documentation-and-adrs` and `arc42-documentation`.
  - Every local difference in `okf-generate` and `okf-consume`. `.claude/skill-sync/patches/okf-local.patch` is
    removed, and the two skills match their reference apart from the `sources` block.
- **Updated:**
  - `documentation-and-adrs`: a decision states `x-adr-status` with the five values; OKF `status` follows from it;
    other `x-adr-*` keys must be registered.
  - `arc42-documentation`: an inferred decision is `x-adr-status: draft`; the Chapter 9 Status column shows
    `x-adr-status`; project frontmatter is `x-arc42-*` on chapters and `x-adr-*` on decisions, registered only.
  - The rules file: the standards are the decisions whose `x-adr-status` is `provisional`, `adopted`, or
    `divesting`; the patch mechanism for the copied-through skills stays, with no patch on file.
  - `skill-sync-write`: the copy-through step applies the patch "if one is on file".
- **Refreshed:** None.
- **Gaps filled:** the reserved `x-adr-*` and `x-arc42-*` namespaces, which no reference supplies.
- **Planned and not done:** nothing.

### Run record

- **Reference roots:** unchanged since the third run.
- **Standards:** no version target was in scope or rechecked. No advisory source was checked.
- **Context7:** available; not needed, nothing in scope is a library.
- **User decisions:** a decision's five values move from `status` to `x-adr-status`, OKF's `status` is used as OKF
  defines it, and `x-adr-*` and `x-arc42-*` are reserved for further attributes. See
  `knowledge/decisions/2026-12-22-adr-status.md`, which replaces `2026-12-22-decision-status.md`, and
  `knowledge/standards/frontmatter-attributes.md`.

### Contradiction resolutions

| ID  | Conflict | Resolution | Decided by |
| --- | -------- | ---------- | ---------- |
| C43 | C39, C41, and C42 put five values in OKF's `status` and patched the OKF skills to accept them; the user now wants OKF's `status` respected as is | The five values live in `x-adr-status`; C41's patch mechanism stays but the patch is removed; C42 is withdrawn | User decision, 2026-12-22 |

### Batches written

| Batch | Targets | Before -> after (characters) |
| ----- | ------- | ---------------------------- |
| 1 | `okf-generate`, `okf-consume` | back to the reference sizes |
| 2 | `documentation-and-adrs`, `arc42-documentation` | 11,989 -> 11,996; 8,108 -> 8,317 |

### Corrections

None. No security fix.

### Review

- `scripts/skill-drift.py` passes with no patch on file. `.reference/` is unchanged.
- The knowledge validator passes in strict mode with the unmodified OKF validator: 28 files, no errors, warnings,
  or notes.
- `scripts/check-knowledge-attributes.py` passes, and rejected four planted faults on a scratch copy.

### Open items

- `documentation-and-adrs` is still just under the 12,000 ceiling. The next addition needs a `references/` file.
- `scripts/check-knowledge-attributes.py` and `knowledge/standards/frontmatter-attributes.md` hold the same list
  and are kept the same by hand.
- The third run's open items stand, apart from the ones this run reverses.

## 2026-12-22 (third run: written and reviewed, done 2026-12-22)

Plan: `tmp/2026-12-22b-skill-sync/plan.md`, status DONE (2026-12-22). A re-sync scoped by the user to the skills
that document decisions: 4 skills in 2 batches. No reference changed upstream.

### Summary

- **Factored out:**
  - The reference's ADR status values (Proposed, Accepted, Deprecated, Superseded, "Accepted (inferred)") as
    anything an agent writes, from `documentation-and-adrs` and `arc42-documentation`.
  - "Byte-for-byte" as the rule for the copied-through skills. It becomes "the reference plus one recorded patch".
- **Updated:**
  - `documentation-and-adrs`: the five decision statuses, the mapping from the usual ADR words, who moves a status,
    what each status means for someone building on the decision, and Keep a Changelog 2.0.0.
  - `arc42-documentation`: the Chapter 9 Status column carries the five values; a `provisional` or `divesting`
    decision that carries a risk is named in Chapter 11.
  - `okf-generate`: the validator accepts `provisional`, `adopted`, and `divesting`.
  - `okf-consume`: the scan script and the status rules treat those three as current.
  - The rules file and `scripts/skill-drift.py`: a copied-through skill is its reference plus the patch in
    `.claude/skill-sync/patches/okf-local.patch`.
- **Refreshed:** None.
- **Gaps filled:** the five-status rule, which no reference supplies.
- **Planned and not done:** nothing.

### Run record

- **Reference roots:** `.reference/skills.sh/.agents/skills/` (24 skills, unchanged) and
  `.reference/local/.agents/skills/` (1 skill, unchanged).
- **Standards:** the only version in scope, Keep a Changelog, was verified 2026-12-22 against keepachangelog.com:
  the skill named 1.1.0 and 2.0.0 is published (`behind`). No other target was rechecked. No advisory source was
  checked.
- **Context7:** available as a plugin in the user's session; not needed, nothing in scope is a library.
- **User decisions:**
  - A decision's `status` takes five values, in one attribute, and the validator is adjusted through this run. See
    `knowledge/decisions/2026-12-22-decision-status.md`.
  - `provisional`, `adopted`, and `divesting` decisions drive skills. Same record.
  - Keep a Changelog moves to 2.0.0. See `knowledge/standards/version-targets.md`.

### Contradiction resolutions

| ID  | Conflict | Resolution | Decided by |
| --- | -------- | ---------- | ---------- |
| C39 | The decision-writing skills know three statuses and the reference's ADR words; the decision status record sets five | The skills use the five and give the mapping from the ADR words | Project decision over reference |
| C40 | `documentation-and-adrs` says an adopted record is not edited; `CLAUDE.md` says a record is not edited once it leaves `draft`, apart from its status | Follow `CLAUDE.md` | Project decision |
| C41 | The rules say the OKF skills are copied through without a byte of difference; the user directed that the validator accept the five values | The rules allow one recorded patch, checked by `scripts/skill-drift.py` | User decision, 2026-12-22 |
| C42 | `okf-consume` treats any status but `stable` and `draft` as not current; three of the project's values are in force | The patch makes them current | User decision, 2026-12-22 |

### Batches written

| Batch | Targets | Before -> after (characters) |
| ----- | ------- | ---------------------------- |
| 1 | `okf-generate`, `okf-consume`, `.claude/skill-sync/patches/okf-local.patch` (10 hunks in 5 files), the rules file, `scripts/skill-drift.py` | exempt from budgets |
| 2 | `documentation-and-adrs`, `arc42-documentation` | 10,542 -> 11,989; 7,855 -> 8,108 |


Checks after writing: `scripts/skill-drift.py` exits 0 and reports `EDITED` when a line is added to `validate.py`
outside the patch; the validator on `knowledge/` reports 0 warnings under `--strict`, still warns W105 on an unknown
status and W123 on `superseded_by` beside `status: adopted`; `scan.py` lists all 19 decisions as current.

### Corrections

| Skill | Change | Reason | Source |
| ----- | ------ | ------ | ------ |
| `okf-generate` | `validate.py` accepts `provisional`, `adopted`, `divesting`; status text names them | Decision status record | User decision 2026-12-22 |
| `okf-consume` | `scan.py` and the status rules treat the three as current | Decision status record | User decision 2026-12-22 |
| `documentation-and-adrs` | Five statuses, ADR word mapping, who moves a status; a record is not edited once it leaves `draft` | Decision status record, `CLAUDE.md` | C39, C40 |
| `documentation-and-adrs` | Keep a Changelog 1.1.0 -> 2.0.0: preamble, `**Breaking:**` marker, comparison links, Fixed or Changed, CVE first, deprecate before removing | Target moved by the user | keepachangelog.com/en/2.0.0/, read 2026-12-22 |
| `arc42-documentation` | Chapter 9 Status shows the five values; `provisional` and `divesting` risks go to Chapter 11 | Decision status record | C39 |

No security fix. 5 corrections.

### Review (2026-12-22)

- **Integrity:** no name mismatch, dangling link, orphan reference, or unknown skill name. `scripts/skill-drift.py`
  exits 0.
- **Budgets:** nothing over the 12,000 ceiling. `documentation-and-adrs` is at 11,989, the largest `SKILL.md` under
  a budget. 32 files are over the 6,000 target by the screen command, which counts bytes.
- **Security and staleness:** no hit in the two rewritten skills. The Open Knowledge Format skills are exempt.
- **Routing:** no description changed, so no new collision. Four targets were planned and four were written;
  `skill-sync-write` gained one clause about the patch, as the rules change requires.
- **Standards:** Keep a Changelog is 2.0.0 in the skill and in `knowledge/standards/version-targets.md`. The
  skill's example preamble links Semantic Versioning 2.0.0, which is part of the format's own preamble and has no
  row in the targets.
- **Measure (characters):** descriptions 10,432 -> 10,432; `SKILL.md` 221,714 -> 223,960; references
  152,204 -> 152,380. Estimated tokens: always-on 2,608 -> 2,608, activation 55,429 -> 55,990, on demand
  38,051 -> 38,095. Activation grew because `documentation-and-adrs` gained the status rules and the 2.0.0 changelog
  guidance (10,542 -> 11,989), `arc42-documentation` gained three lines, and the two Open Knowledge Format skills
  gained the status text.
- **Knowledge:** the validator reports 0 errors and 0 warnings under `--strict`.

### Open items

- `documentation-and-adrs` is at 11,989 characters, just under the 12,000 ceiling. The next addition needs a
  `references/` file or a cut.
- The user asked on 2026-12-22 that the OKF skills "adapt to our local requirements" and not be kept byte for byte.
  `knowledge/decisions/2026-12-21-record-knowledge-in-okf.md` and
  `knowledge/decisions/2026-12-21-consolidate-skills-from-references.md` were reworked to say so.
- `python-code-style` owns the hook list and does not name the `decision-status` hook or `pretty-format-json`. It
  waits for the commit hooks record to leave `draft`.
- Three draft records are pending and change no skill: commit hooks, one uv workspace, project layout.
- The open items of the second run, below, still stand.

## 2026-12-22 (second run: written and reviewed, done 2026-12-22)

Plan: `tmp/2026-12-22-skill-sync/plan.md`, status DONE (2026-12-22). A re-sync: 16 existing skills changed and 1
was added, in 4 batches. No reference changed upstream; every change comes from a decision adopted on 2026-12-22
after the first run's skills were written.

### Summary

- **Factored out:**
  - Standard-library `datetime` for timestamps, from `python-architecture-patterns`, `python-background-jobs`,
    `python-fastapi`, and `python-testing`.
  - The sub-domain grouping scheme and the `api/`, `services/`, `repositories/` scheme in `python-project-structure`,
    and the "start from three layers" advice in `python-architecture-patterns` and `python-design-patterns`. The
    project has one layout now.
  - `AsyncMock` for the project's own collaborators, the `slow` marker, and the `fail_under = 80` placeholder
    (`python-testing`).
  - CI steps that call Ruff, ty, and pytest one by one, and the published `uv-pre-commit` hook (`python-uv`,
    `python-code-style`, `python-testing`).
  - The generic SQLAlchemy repository called from handlers, untyped `app.state`, and `Depends(scope="lifespan")` as
    an alternative (`python-fastapi`).
  - Hooks and the CI gate move to one owner, `python-code-style`. Connector factories and the import contracts move
    to one owner, `python-architecture-patterns`.
- **Updated:**
  - `python-code-style`: `ASYNC`, prek hooks, the CI gate, comment rules.
  - `python-uv`, `python-type-safety`, `python-packaging`: `~=` ranges. `python-uv` also gains the three-day cooldown
    and the GitHub container registry.
  - `python-project-structure`: the four-layer tree and the five test directories.
  - `python-architecture-patterns`: import-linter contracts, connector factories, frozen slotted models with
    `from_raw`, `PurePosixPath` keys.
  - `python-error-handling`: one base class, the ordered error-to-response table, logging and no-echo rules.
  - `python-fastapi`: typed state, the lifespan on an exit stack, providers, use cases built per request.
  - `python-testing`: the layout, fakes, guards (pytest-socket, typeguard, env isolation), doctests, Hypothesis
    profiles, the three markers.
  - `python-configuration`, `python-resilience`, `python-design-patterns`, `python-background-jobs`,
    `python-anti-patterns`, `arc42-documentation`, `documentation-and-adrs`: a few lines each.
- **Refreshed:** None. No reference changed, and `scripts/skill-drift.py` reports every skill `current`.
- **Gaps filled:**
  - Timestamp guidance, which no reference covers: a new `python-timestamps` skill from a local reference.
  - Persistence, which no skill teaches as the project does it: three models, mapper functions, a repository per
    aggregate, the unit of work as the transaction boundary, and staged writes for stores without transactions
    (`python-architecture-patterns`, with the SQLAlchemy side in `python-fastapi`).
  - Integration control registrations, which no skill mentions.
  - Found while writing, not planned: `python-fastapi` moves password hashing behind a port and stops startup on a
    short JWT secret; `python-testing` forbids a package import in any `conftest.py` and names the hole in the socket
    guard; `python-anti-patterns` gains lines on moving tags and unranged dependencies.
- **Planned and not done:** Nothing in the plan was left unwritten. No advisory source was checked, in this run or
  the first.

### Run record

- **Reference roots:** `.reference/skills.sh/.agents/skills/` (24 skills, unchanged) and
  `.reference/local/.agents/skills/` (empty; `python-timestamps` is added in batch 1).
- **Standards:** targets verified 2026-12-22 against the PyPI JSON API and endoflife.date. Every existing target is
  `current`. No advisory source was checked.
- **Context7:** unavailable when the plan was approved, available later the same day as a Claude Code plugin in the
  user's session (not in `.mcp.json`). The plan was rechecked with it. Nothing in the targets, batches, or
  resolutions changed; four details were added for the write phase: import-linter's `exclude_type_checking_imports`
  stays unset, uv exempts a package from the cooldown with `exclude-newer-package = { name = false }`, pytest-socket
  may need `--allow-unix-socket` for asyncio tests, and typeguard's `InstrumentationWarning` catches a package
  imported too early. The plan lists the library IDs.
- **User decisions:**
  - A new `python-timestamps` skill owns timestamp guidance.
  - pytest-asyncio 1 in strict mode: "we will be testing more than just fastapi async." See
    `knowledge/decisions/2026-12-22-python-async-testing.md`.
  - The persistence record is adopted as written. See
    `knowledge/decisions/2026-12-22-persistence-and-unit-of-work.md`.

### Target map

| Batch | Skills |
| ----- | ------ |
| 1 | `python-timestamps` (new), `python-code-style`, `python-uv`, `python-type-safety`, `python-packaging` |
| 2 | `python-project-structure`, `python-architecture-patterns`, `python-error-handling`, `python-configuration`, `python-design-patterns` |
| 3 | `python-fastapi`, `python-testing`, `python-resilience`, `python-background-jobs` |
| 4 | `python-anti-patterns`, `arc42-documentation`, `documentation-and-adrs` |

Unchanged: `git-commit`, `agentic-eval`, `python-async`, `python-langchain`, `python-performance`,
`python-opentelemetry`, `opentelemetry-collector`, `okf-generate`, `okf-consume`.

### Routing resolutions

| ID | Collision | Resolution |
| --- | --- | --- |
| R13 | Timestamps have no owner; five skills show `datetime` in passing | `python-timestamps` owns it; the others use its forms and point to it |
| R14 | Hooks and CI in four skills | `python-code-style` owns hooks and the CI gate; `python-uv` keeps install and cache |
| R15 | Test layout in three skills | The tree stays with `python-project-structure`; `python-testing` owns what each directory may fake |
| R16 | Domain models and errors span two skills | Models and value types to `python-architecture-patterns`; the hierarchy and response table to `python-error-handling` |
| R17 | Lifecycle spans three skills | Connector factories and the composition root to `python-architecture-patterns`; the HTTP lifespan, state, and providers to `python-fastapi` |
| R18 | Registering an interface | `documentation-and-adrs` says when; `arc42-documentation` lists them in Chapter 3; `CLAUDE.md` holds the format |

### Contradiction resolutions

| ID | Contradiction | Resolution | Decided by |
| --- | --- | --- | --- |
| C26 | Sub-domain or handler-service-repository layouts, or four layers | Four layers | Hexagonal architecture record |
| C27 | `datetime.now(UTC)` (C12) or Whenever | Whenever; C12 is superseded for timestamps | Timestamp record |
| C28 | `>=0.17,<0.18` or `~=` | `~=` | Dependencies record |
| C29 | CI calls each tool, or `prek run --all-files` then the tests | The second | Code style record |
| C30 | Published `uv-pre-commit` hook or local hooks through `uv run --no-sync` | Local hooks | Code style record |
| C31 | `AsyncMock` for a collaborator or hand-written fakes | Fakes | Testing record |
| C32 | `slow` marker and a `fail_under` placeholder, or three markers and no threshold | The record's | Testing record |
| C33 | Validate in `__post_init__` or a `from_raw` constructor | `from_raw` for outside data | Domain models record |
| C34 | Untyped `app.state` or `Depends(scope="lifespan")`, or typed state | Typed state | Lifecycle record |
| C35 | Handlers call a service or repository, or one use case | One use case | Hexagonal architecture record |
| C36 | The session dependency commits, or the use case commits through a unit of work | The use case commits | User; persistence record |
| C37 | pytest-asyncio strict mode taught while undecided | pytest-asyncio 1, strict | User; async testing record |
| C38 | `strict = true` and `filterwarnings = ["error"]` go beyond the testing record | Kept; neither contradicts it | Prior resolution |

### Batches written

| Batch | Skill | `SKILL.md` characters, before -> after | Date |
| ----- | ----- | -------------------------------------- | ---- |
| 1 | `python-timestamps` | new -> 5,041 | 2026-12-22 |
| 1 | `python-code-style` | 6,299 -> 10,106 | 2026-12-22 |
| 1 | `python-uv` | 8,379 -> 9,608 | 2026-12-22 |
| 1 | `python-type-safety` | 7,494 -> 7,493 | 2026-12-22 |
| 1 | `python-packaging` | 7,924 -> 7,888 | 2026-12-22 |
| 2 | `python-project-structure` | 5,481 -> 8,260 | 2026-12-22 |
| 2 | `python-architecture-patterns` | `SKILL.md` 7,145 + references 13,363 -> 11,684 + 30,471 in 4 files | 2026-12-22 |
| 2 | `python-error-handling` | 8,287 -> 10,899 | 2026-12-22 |
| 2 | `python-configuration` | 7,495 -> 8,136 | 2026-12-22 |
| 2 | `python-design-patterns` | 6,217 -> 6,864 | 2026-12-22 |
| 3 | `python-fastapi` | `SKILL.md` 9,549 + references 5,231 -> 11,853 + 15,024 in 2 files | 2026-12-22 |
| 3 | `python-testing` | 8,346 + 3,907 -> 11,510 + 13,229 in 2 files | 2026-12-22 |
| 3 | `python-resilience` | 7,588 + 4,788 -> 9,545 + 4,788 | 2026-12-22 |
| 3 | `python-background-jobs` | 4,757 -> 5,317 | 2026-12-22 |
| 4 | `python-anti-patterns` | 3,389 -> 4,734 | 2026-12-22 |
| 4 | `arc42-documentation` | 7,532 -> 7,855 | 2026-12-22 |
| 4 | `documentation-and-adrs` | 9,882 -> 10,542 | 2026-12-22 |

### Corrections

| Skill | Change | Reason | Source |
| ----- | ------ | ------ | ------ |
| `python-timestamps` | New skill: `ZonedDateTime` as the type, `format_iso()` and `parse_iso()` as the text form, an injected clock, and what the strict parser rejects | No skill covered timestamps; the timestamp record requires it | Context7 `/ariebovenberg/whenever`; every call executed on Whenever 0.11.1, Python 3.14, with warnings as errors |
| `python-timestamps` | Names the current calls against the stale ones: `tz_id` not `.tz`, `to_stdlib()` not `py_datetime()`, `Instant.from_timestamp(...).to_tz(...)` not `ZonedDateTime.from_timestamp(...)` | The stale forms warn as deprecated or no longer exist | Executed: `WheneverDeprecationWarning` on two, `AttributeError` on the third |
| `python-timestamps` | A wall-clock time in a daylight-saving gap needs an explicit `disambiguation` | It emits `ImplicitDisambiguationWarning`, an error under the test configuration | Executed |
| `python-timestamps` | In a Pydantic union, `ZonedDateTime` goes before `Instant` | The other order discards the zone name | Context7; executed on Pydantic 2 |
| `python-code-style` | `ASYNC` added to `select` and the selector table, with `ASYNC109` called out | Code style record | Context7 `/websites/astral_sh_ruff`; `ASYNC251`, `ASYNC230`, and `ASYNC109` fired on a bad file (Ruff 0.17.8) |
| `python-code-style` | New "Hooks" section: `prek.toml` with built-in file checks and local hooks through `uv run --no-sync` for `uv lock --check`, Ruff, and the import contracts | Code style record; a published hook pins a second version | Context7 `/j178/prek`; the file run with `prek run --all-files` on prek 0.6.2 |
| `python-code-style` | New "CI gate" section replaces the "CI form" command: `prek run --all-files`, then `ty check src scripts`, then pytest | Code style record | Context7 `/j178/prek` (`docs/ci.md`); executed |
| `python-code-style` | How a rule changes, what needs a decision record, the comment rules, and `ruff~=0.17.0` | Code style and dependencies records | `uv add` executed on uv 0.14.0 |
| `python-uv` | Every range is a compatible-release specifier; `uv add` needs it passed explicitly | Dependencies record; `--bounds` offers `lower`, `major`, `minor`, `exact` and writes `>=,<` | `uv add --help`; executed |
| `python-uv` | `exclude-newer = "3 days"` and `exclude-newer-package = { <package> = false }` | Dependencies record; the skill did not teach the cooldown | Context7 `/websites/astral_sh_uv`; locked on uv 0.14.0 (`exclude-newer-span = "P3D"`) |
| `python-uv` | `required-version = "~=0.14.0"` | Same range form everywhere | Executed |
| `python-uv` | CI steps run the hooks, not each tool; the published `uv-pre-commit` hook is named as not to be added | Code style record | Executed |
| `python-uv` | Images are published to `ghcr.io`; name, visibility, tags, and base image stated as undecided | Container platforms record | `knowledge/decisions/2026-12-21-container-platforms.md` |
| `python-type-safety` | `ty>=1,<2` -> `ty~=1.0` | Dependencies record | Executed |
| `python-packaging` | `requires = ["hatchling~=1.0", "hatch-vcs~=0.5.0"]`; the "loosest range" advice for libraries replaced by the compatible-release rule | Dependencies record | `uv build` executed with a Git tag |
| `python-project-structure` | The tree is one package with `domain/`, `use_cases/`, `adapters/`, `infrastructure/`, and five test directories with no `__init__.py`; sub-domain grouping and the `api/`, `services/`, `repositories/` scheme are gone | Architecture and testing records | Executed: same-named test files collect only under `--import-mode=importlib` |
| `python-project-structure` | "Where things go" names the home of ports, errors, use cases, settings, connector factories, the composition root, storage models, in-memory implementations, test data, and registrations | Records; `CLAUDE.md` | Records |
| `python-architecture-patterns` | New `references/import-contracts.md`: `layers` with `containers`, `forbidden`, `independence`, `include_external_packages = true` | Architecture record | Context7 `/import-linter/import-linter`; executed on import-linter 2.18: three kept on clean code, each broken by one planted violation |
| `python-architecture-patterns` | `exclude_type_checking_imports` stays unset | Imports under `TYPE_CHECKING` count; setting it turned a planted violation into a pass | Context7; executed |
| `python-architecture-patterns` | Contract gotchas: `forbidden` without `include_external_packages` is a configuration error, a dotted external name is rejected, `independence` errors on a module that does not exist, `--contract` matches `id` not `name`, a module directly under the package is outside `layers` | Each is easy to get wrong | Executed |
| `python-architecture-patterns` | New `references/persistence.md`: three models, mapper functions, one repository port per aggregate, a `UnitOfWork` Protocol that the use case commits, driver errors translated at add, flush, and commit, an in-memory unit of work, staged writes | Persistence record | Executed against a stand-in driver and an in-memory store |
| `python-architecture-patterns` | Connector factories as `@asynccontextmanager` functions in `infrastructure/connectors.py`, entered on one `AsyncExitStack` | Lifecycle record | Executed |
| `python-architecture-patterns` | Factories are annotated `AsyncGenerator[T]`, not `AsyncIterator[T]` | ty reports the latter under these decorators as deprecated | Executed on ty 1.5.0 |
| `python-architecture-patterns` | Values, events, and requests are `@dataclass(frozen=True, slots=True)`; outside data enters through `from_raw`; `PurePosixPath` keys are rejected when they do not survive the round trip | Domain models record | Executed: `a//b` becomes `a/b` and is rejected |
| `python-architecture-patterns` | `datetime.now(UTC)` removed; timestamps are `ZonedDateTime` values passed in through a clock; identifiers are `uuid.uuid7()` | Timestamp, persistence, and lifecycle records | Context7 `/ariebovenberg/whenever`; executed on Python 3.14 |
| `python-architecture-patterns` | "Start from the three layers", the Clean and Onion vocabulary paragraph, and the raw-SQL adapter example dropped | Architecture record | Record |
| `python-error-handling` | One base class in `domain/errors.py`; an error keeps its values and builds its own message; a programming error is a `RuntimeError` subclass outside the hierarchy | Domain models record | Executed |
| `python-error-handling` | One ordered error table per driving adapter; a row logs one warning line, anything else logs the traceback and returns a generic message | Domain models record | Executed with `caplog`; the rejected input is absent from the logs |
| `python-error-handling` | A validation message says where and why and no longer includes the value | Domain models record | Executed |
| `python-error-handling` | The `ApiError` hierarchy and the httpx upload example removed | Room for the above | Plan |
| `python-configuration` | The settings class lives in `infrastructure/settings.py`; only `infrastructure/` imports it | Lifecycle record | Executed: a settings import in the core breaks the `forbidden` contract |
| `python-design-patterns` | "Layers" names the four layers and points to `python-architecture-patterns` | Architecture record | Record |
| `python-fastapi` | Untyped `app.state` replaced by an `ApiState(State)` subclass with declared fields and a keyword-only constructor, assigned once in the lifespan | Lifecycle record; Starlette's `State` stores attributes in a dictionary, so only the constructor makes a missing field an error | Context7 `/kludex/starlette`; executed |
| `python-fastapi` | The lifespan enters connector factories on one `AsyncExitStack`; a background task is cancelled and awaited; a `ready` flag backs a readiness route | Lifecycle record | Executed: teardown ran in reverse, and a startup that failed part-way closed what had opened |
| `python-fastapi` | The session dependency that committed is gone; a `yield` provider enters the unit of work and the use case commits | Persistence record | Context7 `/websites/fastapi_tiangolo`; executed |
| `python-fastapi` | A handler calls one use case built per request; the generic repository is dropped; `Depends(scope="lifespan")` is a "do not use" line | Architecture and lifecycle records | Executed |
| `python-fastapi` | One exception handler driven by the ordered error table replaces `HTTPException` in handlers | Domain models record | Executed: no input echoed; an unmapped error returns a generic 500 and logs the traceback |
| `python-fastapi` | `create_app()` and the lifespan live in `infrastructure/`; the state, providers, routers, and error handler live in the HTTP adapter | Only wiring names concrete adapters and reads settings | Executed layout |
| `python-fastapi` | Tests enter the lifespan with `app.router.lifespan_context(app)`; `asgi-lifespan` is named as the documented alternative and a new dependency | `ASGITransport` runs no lifespan | Both executed; the first is not in FastAPI's or Starlette's documentation |
| `python-fastapi` | Do not import Starlette's `TestClient` | Importing it raises a deprecation warning that fails collection under `filterwarnings = ["error"]` | Executed |
| `python-fastapi` | New `references/sqlalchemy.md`: the SQLAlchemy unit of work, repository, and translation of an integrity error at flush and commit | Persistence record | Context7 `/websites/sqlalchemy_en`; executed on a scratch driver |
| `python-fastapi` | **SECURITY** `jwt_secret` is `SecretStr` with `Field(min_length=32)`, so a short secret stops startup | PyJWT only warns on a short key | Executed |
| `python-fastapi` | **SECURITY** Dummy-hash verification kept and moved behind a `PasswordHasher` port, run through `asyncio.to_thread` | pwdlib is a blocking outside library; unknown user and wrong password still return the same response | Executed |
| `python-fastapi` | Kept and re-executed: explicit CORS methods and headers, `jwt.decode` with a fixed `algorithms` list and required `exp` and `sub`, rejection of a token for a deleted or inactive user | Earlier security fixes | Executed: expired, no `exp`, `alg=none`, wrong key, and malformed tokens all return 401 |
| `python-fastapi` | `datetime.now(UTC)` in `auth.md` replaced by an injected clock | Timestamp record | Context7 `/ariebovenberg/whenever`; executed |
| `python-testing` | States pytest-asyncio 1, pytest-socket 0.8, and typeguard 4 | Version targets | `knowledge/standards/version-targets.md` |
| `python-testing` | The five directories and what each may fake; hand-written fakes, builder fixtures, emulators, failure injection through the project's own wrapper; `AsyncMock` and `patch(autospec=True)` advice dropped | Testing record | Context7 `/websites/pytest_en_stable`; executed |
| `python-testing` | Markers `unit`, `integration`, `functional`; `slow` and `fail_under` dropped; the CI workflow replaced by a pointer | Testing and code style records | Executed under `strict = true` |
| `python-testing` | New `references/guards.md`: the full `[tool.pytest]` table, socket guard, environment fixture, typeguard, doctests, coverage | Testing record | All plugins executed together, 30 tests |
| `python-testing` | `typeguard-packages = ["shop"]`, hyphenated key with a list value | Its documentation shows only the older table; a string value and an underscored key are both rejected | Context7 `/agronholm/typeguard`; executed on typeguard 4.7.0 |
| `python-testing` | No `conftest.py` at any level imports the package at module level | It aborts the run with `InstrumentationWarning` under `filterwarnings = ["error"]`; a nested conftest fails only when its directory is run alone | Executed |
| `python-testing` | `--disable-socket --allow-hosts=127.0.0.1,::1` without `--allow-unix-socket` | asyncio tests pass in that form; only `connect()` is checked | Executed on pytest-socket 0.8.1 |
| `python-testing` | A blocked call swallowed by `except Exception` lets the test pass | A hole in the guard that the skill now names | Executed |
| `python-testing` | Hypothesis `dev` and `ci` profiles; a staleness test for a generated file; a session fixture that fails once on broken test data; a clock that returns `ZonedDateTime` | Testing and timestamp records | Context7 `/websites/hypothesis_readthedocs_io_en`; executed |
| `python-resilience` | A connector's timeouts and retries are named constants in its factory; a tenacity policy's numbers sit beside the factory and are passed into the adapter | Lifecycle record; an adapter cannot import `infrastructure/` | Executed |
| `python-background-jobs` | `datetime.now(UTC)` replaced by an injected clock; the dead letter carries `failed_at` as `format_iso()` text | Timestamp record | Executed against fakes |
| `python-code-style`, `python-uv` | The CI test command passes `--hypothesis-profile=ci` | `python-testing` loads the `dev` profile by default | Executed in batch 3 |
| `python-opentelemetry` | The lifespan in `references/sdk-setup.md` is annotated `AsyncGenerator[None]` (found in review) | ty reports `AsyncIterator` under `@asynccontextmanager` as deprecated | Executed on ty 1.5.0 |
| `python-anti-patterns` | Eleven checklist lines replace or join the old ones: connectors opened at import, moving tags and unranged dependencies, inner layers importing outward, storage types as domain objects, fat controllers, standard-library timestamps, input echoed in errors, errors outside the base class, mocks of project classes, and tests that can reach the network | The adopted records; each line names the owning skill | `knowledge/decisions/` |
| `python-anti-patterns` | "Mock only external services" removed | The testing record: adapters run against an emulator, not a mock of the client library | `knowledge/decisions/2026-12-22-python-testing.md` |
| `arc42-documentation` | Chapter 3 lists the registrations in `knowledge/integrations/`; Chapter 5 shows the four layers | Integration and architecture records; `CLAUDE.md` | `CLAUDE.md` |
| `documentation-and-adrs` | An adopted record is not edited and is extended by a "Builds on" record; files are named for the area of work; when an interface needs a registration | `CLAUDE.md` rules added on 2026-12-22; integration record | `CLAUDE.md` |

### Review (2026-12-22)

- **Standards:** targets verified 2026-12-22 against the PyPI JSON API and endoflife.date. The user set one target
  during the run, pytest-asyncio 1. Every skill states a version the standards name, or says its library has no
  target. No advisory source was checked.
- **Checks:** no dangling links, orphans, or unknown names; `scripts/skill-drift.py` exits 0 (`python-timestamps`
  prints `untracked` because a local source has no hash); nothing over a ceiling; no description over 350 characters;
  no routing collision. Every staleness hit is a named correction ("not the stale ...").
- **Results:** 17 skills written, 1 of them new. 29 active skills.

  | Loading level | Before | After | Estimated tokens |
  | --- | --- | --- | --- |
  | Always-on (descriptions) | 10,033 | 10,432 | 2,508 -> 2,608 |
  | On activation (`SKILL.md`) | 190,095 | 221,714 | 47,524 -> 55,429 |
  | On demand (`references/`) | 115,979 | 152,204 | 28,995 -> 38,051 |

  Every level grew. This run condensed no reference; it added what the decisions adopted on 2026-12-22 require, and
  one new skill.
- **Over the 6,000 target:** 30 files, none over the 12,000 ceiling. Largest first:
  `python-fastapi/SKILL.md` (11,853), `python-architecture-patterns/SKILL.md` (11,684), `python-testing/SKILL.md`
  (11,510), `python-error-handling/SKILL.md` (10,899), `python-opentelemetry/references/sdk-setup.md` (10,788),
  `documentation-and-adrs/SKILL.md` (10,542), `python-code-style/SKILL.md` (10,130), `python-langchain/SKILL.md`
  (9,972), `python-architecture-patterns/references/persistence.md` (9,942), `python-uv/SKILL.md` (9,632),
  `python-resilience/SKILL.md` (9,545), `python-opentelemetry/references/genai.md` (9,300),
  `python-opentelemetry/SKILL.md` (9,124), `python-architecture-patterns/references/domain-driven-design.md`
  (8,804), `opentelemetry-collector/SKILL.md` (8,579), `python-performance/SKILL.md` (8,576),
  `python-project-structure/SKILL.md` (8,260), `python-configuration/SKILL.md` (8,136),
  `python-fastapi/references/auth.md` (8,114), `python-architecture-patterns/references/clean-architecture.md`
  (7,963), `python-packaging/SKILL.md` (7,888), `arc42-documentation/SKILL.md` (7,855),
  `python-type-safety/SKILL.md` (7,493), `python-async/SKILL.md` (7,484), `python-fastapi/references/sqlalchemy.md`
  (6,910), `python-testing/references/guards.md` (6,875), `python-design-patterns/SKILL.md` (6,864),
  `python-langchain/references/graphs.md` (6,812), `python-testing/references/advanced.md` (6,354),
  `git-commit/SKILL.md` (6,207).
- **Corrections:** 62. Security fixes:
  - `python-fastapi`: the JWT secret must be at least 32 characters, so a short one stops startup.
  - `python-fastapi`: dummy-hash verification for an unknown user moved behind a password hasher port and off the
    event loop.
  - Kept and executed again: explicit CORS methods and headers, `jwt.decode` with a fixed `algorithms` list and
    required `exp` and `sub`, and rejection of a token for a deleted or inactive user.
- **A skill and a record disagree:** `python-fastapi` loads settings in `create_app()`, because CORS middleware
  needs them before the lifespan runs. The lifecycle record says the lifespan builds the settings. Not resolved;
  it needs the user's answer and, if the skill is right, a record that builds on the lifecycle one.
  The user asked on 2026-12-22 that this be resolved soon.

### Open items

- **Resolve soon, at the user's request (2026-12-22):** where settings load, `create_app()` or the lifespan. See
  "A skill and a record disagree" in the review above.
- The plan's Context7 recheck said pytest-socket emits a `SocketBlockedWarning`. That describes a release newer
  than the 0.8 target: 0.8.1 has no such class and warns with a plain `UserWarning`. Context7 serves the newest
  documentation, so a claim from it still has to be run on the targeted version.
- `filterwarnings = ["error"]` is confirmed by no record, and two guards now depend on it: the typeguard conftest
  trap aborting the run, and how a blocked socket is reported.
- `app.router.lifespan_context(app)` is how tests enter the lifespan. It works on the installed versions and is in
  neither FastAPI's nor Starlette's documentation.
- Recognizing an integrity error is driver-specific. `python-fastapi` shows the shape and tells the reader to prove
  it against the chosen driver.
- Choices batch 3 made that are really the project's, none recorded as a decision: `create_app()` and the lifespan
  in `infrastructure/api.py` with the rest of the HTTP code in the adapter; the typed state holds ports, port
  factories, and plain values, never a session; settings load in `create_app()` because middleware needs them
  before the lifespan, where the lifecycle record says the lifespan builds them; a request before startup fails
  with a 500; `@pytest.mark.enable_socket` and the `socket_enabled` fixture are forbidden; markers are applied per
  module with `pytestmark`; token handling is HTTP adapter code while password hashing is a port.
- Placeholders batch 3 picked: `/livez` and `/readyz`, `docs/openapi.json`, the `SHOP_` and `AWS_` prefixes in the
  environment fixture, and 200 and 50 Hypothesis examples.
- `python-fastapi` is 11,853 characters and `python-testing` 11,510, against the 12,000 ceiling.
- `auth.md` adds a `find_credentials` method to the `UserRepository` port that `python-architecture-patterns` does
  not show.
- tenacity, PyJWT, and pwdlib were not checked against Context7 in this run; their claims were re-executed.
- Batch 2 showed a shape for each point a record leaves open and marked it open in the skill: `adapters/`
  subpackages named `persistence/`, `cli/`, `http/`, `mcp/`; the unit of work as a Protocol; in-memory
  implementations in `tests/support/in_memory.py`; a conformance line under `TYPE_CHECKING`.
- Choices batch 2 made that are really the project's, none of them recorded as a decision: the entry-point function
  sits in `infrastructure/`; an invariant failure in `__post_init__` raises a domain error, not a programming error;
  entities stay mutable dataclasses while values, events, and requests are frozen; an error table row is
  `(error class, status, public message or None)`; an error message may carry an email address into a log line;
  the container has one request-scope provider per use case; an `ignore_imports` entry needs a decision record;
  `.import_linter_cache/` is gitignored; a second bounded context needs a decision first.
- Not executed in batch 2: the outbox fragment in `domain-driven-design.md`, and the persistence adapter against a
  real store (it ran against a stand-in driver).
- `python-architecture-patterns` is 11,684 characters against the 12,000 ceiling, and its references total 30,471
  against 32,000. Any addition needs a matching cut.
- `sources` blocks were not given a second entry: every changed skill was already built from the same reference at
  the same hash on 2026-12-22, so a new entry would repeat the old one. Only `python-timestamps` has a new source.
- `scripts/skill-drift.py` prints a local source as `untracked` and does not fail on it. A local reference that
  changes is found with `git log -- .reference/local/`.
- `python-code-style` puts prek in the `dev` dependency group and runs it as `uv run --no-sync prek`, so its version
  comes from `uv.lock` like the other tools. The code style record does not say how prek is installed. Unconfirmed.
- The `uv-lock` hook is written as a local hook running `uv lock --check`, which fails when the lockfile is stale and
  does not rewrite it. The record says the hook "keeps it current". Unconfirmed which is wanted.
- `python-packaging` no longer gives the looser range advice for a published library. The project is an application
  and the dependencies record covers every dependency.
- No advisory source was checked.
- Whenever, pydantic-settings, and FastAPI have no version target; the library rule covers them.
- Open in the records, so the skills show the shape and say the point is open: how `adapters/` divides between driven
  and driving adapters; the base image, image name, and tags; which emulators the integration tests use; whether
  adapters declare port conformance under `TYPE_CHECKING`; Protocol or abstract base class for the unit of work;
  where in-memory implementations live.
- `python-testing` keeps `filterwarnings = ["error"]`, which no record confirms.
- The first run's "Standards delta for the next run" is this run's input. Its open items that this run does not
  touch still stand.

## 2026-12-21 (first run: written and reviewed, done 2026-12-22)

Plan: `tmp/2026-12-21-skill-sync/plan.md`, status DONE (2026-12-22). 25 targets in 8 batches: 23 written skills and
the 2 Open Knowledge Format skills copied through.

### Summary

- **Factored out:**
  - Kubernetes, ECS, VM, serverless, and JavaScript material from the OpenTelemetry reference (user decision), and
    its 109 eval, test, and CI files.
  - Tools the standards rule out: pip and `requirements.txt`, setuptools and twine, mypy and pyright, Black, isort,
    and flake8. Also dropped as unmaintained, stale, or outnumbered: memory-profiler, python-jose, passlib,
    freezegun, aiohttp, and `requests`.
  - Choices nobody has made: Celery and Redis (`python-background-jobs`), database drivers, Stripe, Pinecone, and a
    Redis cache (`python-fastapi`, `python-architecture-patterns`, `python-langchain`).
  - Migration and version content: Collector upgrade notes, porting guides, and every library version string.
  - Slices moved to one owner: README and changelog to `documentation-and-adrs`, type checker settings to
    `python-type-safety`, async tests to `python-testing`, the directory tree to `python-project-structure`, and the
    ADR template to `knowledge/decisions/` through `CLAUDE.md`.
  - The BAD and GOOD code pairs in `python-anti-patterns`, now a checklist that names the owning skill.
- **Updated:**
  - Every Python skill retargeted to Python 3.14, uv 0.14, Ruff 0.17, ty 1, Hatchling 1 with hatch-vcs 0.5, and
    pytest 9, with current typing syntax, structured concurrency, and Pydantic 2 and SQLAlchemy 2 forms.
  - Images pinned by digest and actions by commit SHA, with both platforms, wherever a skill shows them
    (`python-uv`, `python-testing`, `python-packaging`, `opentelemetry-collector`).
  - ADRs and arc42 chapters written to `knowledge/` (`documentation-and-adrs`, `arc42-documentation`).
  - In review: `python-testing` states pytest-cov 7 and Hypothesis 6.
- **Refreshed:** None. This was the first run, so no reference had changed under an existing skill.
- **Gaps filled:**
  - 23 written skills where there were none, and the 2 Open Knowledge Format skills given a `sources` block.
  - `opentelemetry-skill` split into `opentelemetry-collector` and `python-opentelemetry`.
  - 18 security fixes, listed under "Corrections".
  - Material the references named and did not supply: a circuit breaker and a `Retry-After` wait
    (`python-resilience`), the claim and stuck-job sweep (`python-background-jobs`), private index configuration
    (`python-uv`), and the `ASGITransport` and sub-application lifespan notes (`python-fastapi`).
  - Source examples that did not run were fixed and executed; "Corrections" names each one.
- **Planned and not done:** nothing from the plan. Decisions adopted after the write phase left eight rows for the
  next run, under "Standards delta for the next run".

### Run record

- **Reference roots:** `.reference/skills.sh/.agents/skills/` (24 skills) and `.reference/local/.agents/skills/` (empty).
- **Standards:** targets verified 2026-12-21 against endoflife.date and the PyPI JSON API. Context7 was unavailable, and
  no advisory source was checked.
- **User decisions:**
  - Python 3.14; uv 0.14, Ruff 0.17, ty 1, Hatchling 1 with hatch-vcs 0.5, pytest 9. No library has a target. See
    `knowledge/decisions/2026-12-21-python-toolchain-targets.md` and `knowledge/standards/version-targets.md`.
  - Write all 23 targets, including the five framework skills.
  - 2026-12-22: every reference skill becomes active in one write run; merge only what is redundant or directly
    contradictory.
  - 2026-12-22: drop the Kubernetes, ECS, VM, serverless, and JavaScript material from the OpenTelemetry skills "until
    we have a spec or steering supporting those." When one arrives, that material is back in scope for a sync.
- **Library rule for this run:** a skill may teach a library that has no target, but states no version for it, checks
  its examples against current documentation, and points at the documentation for the installed version. This is the
  assistant's reading of the two answers above, not yet confirmed by the user.

### Target map

| Target | Sources | Batch |
| ------ | ------- | ----- |
| `git-commit` | `git-commit` | 1 |
| `agentic-eval` | `agentic-eval` | 1 |
| `documentation-and-adrs` | `documentation-and-adrs`; README and changelog slices of `python-code-style` and `python-packaging` | 2 |
| `arc42-documentation` | `arc42-documentation` | 2 |
| `python-uv` | `uv-package-manager` | 3 |
| `python-packaging` | `python-packaging` | 3 |
| `python-project-structure` | `python-project-structure` | 3 |
| `python-code-style` | `python-code-style` | 3 |
| `python-type-safety` | `python-type-safety`; checker configuration from `python-code-style` | 3 |
| `python-testing` | `python-testing-patterns`; testing section of `async-python-patterns` | 4 |
| `python-async` | `async-python-patterns` | 4 |
| `python-error-handling` | `python-error-handling` | 4 |
| `python-resilience` | `python-resilience` | 4 |
| `python-configuration` | `python-configuration` | 4 |
| `python-design-patterns` | `python-design-patterns` | 5 |
| `python-anti-patterns` | `python-anti-patterns` | 5 |
| `python-architecture-patterns` | `architecture-patterns` | 5 |
| `python-performance` | `python-performance-optimization` | 5 |
| `python-fastapi` | `fastapi-templates` | 6 |
| `python-langchain` | `langchain-architecture` | 6 |
| `python-background-jobs` | `python-background-jobs` | 6 |
| `opentelemetry-collector` | `opentelemetry-skill` (Collector references, Docker Compose only) | 7 |
| `python-opentelemetry` | `opentelemetry-skill` (Python and GenAI references) | 7 |
| `okf-generate`, `okf-consume` | copied through unchanged | 8 |

### Routing resolutions

| ID | Collision | Resolution |
| --- | --- | --- |
| R1 | New Python project loads five skills | One owner each: `python-uv` environment and dependencies, `python-packaging` build and publish, `python-project-structure` layout, `python-code-style` lint, `python-fastapi` API wiring |
| R2 | Type checker configuration in two skills | `python-type-safety` owns it |
| R3 | "Design a new service" loads four skills | `python-architecture-patterns` named architectures, `python-design-patterns` abstraction judgment, `python-project-structure` layout, `python-fastapi` API wiring |
| R4 | Code review loads two skills | `python-anti-patterns` is the checklist and points elsewhere for fixes |
| R5 | Retries and timeouts in five skills | `python-resilience` retries, `python-async` `asyncio.timeout`, `python-testing` tests of both |
| R6 | "Async" loads four skills | `python-background-jobs` describes deferred work, not asyncio; async tests go to `python-testing` |
| R7 | Input validation in three skills | `python-error-handling` owns it |
| R8 | README and changelog in three skills | `documentation-and-adrs` owns both; docstrings stay in `python-code-style` |
| R9 | Recording a decision loads three skills | `documentation-and-adrs` whether and what, `okf-generate` file format, `arc42-documentation` chapters |
| R10 | Agents: evaluation versus construction | `agentic-eval` and `python-langchain`, with "Not for" clauses |
| R11 | Observability in three skills | Only the two OpenTelemetry skills route on it |
| R12 | One OpenTelemetry skill for Collector YAML and Python code | Split in two |

### Contradiction resolutions

| ID | Contradiction | Resolution | Decided by |
| --- | --- | --- | --- |
| C1 | ADR location and numbering | `knowledge/decisions/YYYY-MM-DD-slug.md` | `CLAUDE.md` |
| C2 | arc42 output location | `knowledge/architecture/` | `CLAUDE.md` |
| C3 | Python floor, 3.7 to 3.12 | 3.14 | User |
| C4 | `typing.List`, `Optional`, `Generic[T]` | Built-in generics, `X \| None`, PEP 695 | Official docs, given the target |
| C5 | mypy or pyright | ty | User |
| C6 | pip and `requirements.txt` or uv | uv project commands | User |
| C7 | Black or Ruff | Ruff | User |
| C8 | setuptools and a hard-coded version, or Hatchling | Hatchling with hatch-vcs | User |
| C9 | Relative or absolute imports | Absolute | The source's own rule |
| C10 | Colocated tests or `tests/` | `tests/` beside `src/` | Majority of sources |
| C11 | `gather` and `wait_for`, or `TaskGroup` and `asyncio.timeout` | Structured concurrency first | Official docs |
| C12 | `datetime.utcnow()` | `datetime.now(UTC)` | Official docs |
| C13 | Pydantic 1 forms beside Pydantic 2 | Current forms only | Official docs |
| C14 | SQLAlchemy legacy `Query` API | `select()` and `async_sessionmaker` | Official docs |
| C15 | structlog-style keyword arguments on stdlib loggers | Standard-library logging | Official docs; no logging decision |
| C16 | `create_react_agent` and legacy memory classes | `create_agent` and checkpointers, to verify | Official docs |
| C17 | LangSmith called the observability standard | Neither it nor OpenTelemetry is stated as the standard | No decision |
| C18 | `requests` or httpx | httpx | Majority of sources |
| C19 | Retries at two layers | One layer | The source's own rule |
| C20 | Unpinned images and actions | Digest and SHA pins, both platforms | Docker-first decision; rules |
| C21 | Celery and Redis as the default queue | Broker-agnostic patterns | No decision; user (scope) |
| C22 | Three directory trees for one application | `python-project-structure` owns the tree | Grouping |
| C23 | Collector statements pinned to 0.160, upgrade evals | Current behavior, no version stated | Rules; user |
| C24 | Kubernetes, ECS, VM, and serverless guides; the JavaScript reference | Dropped until a spec or steering supports them; Docker Compose only | User, 2026-12-22 |
| C25 | `allowed-tools: shell(git:*)` | Claude Code's form, to verify | Official docs |

### Batches written

| Batch | Skill | `SKILL.md` characters, source -> written | Date |
| ----- | ----- | ---------------------------------------- | ---- |
| 1 | `git-commit` | 8,575 -> 6,207 | 2026-12-21 |
| 1 | `agentic-eval` | 5,864 -> 3,919 | 2026-12-21 |
| 2 | `documentation-and-adrs` | 13,639 -> 9,882 | 2026-12-22 |
| 2 | `arc42-documentation` | 5,652 (+2,279 references) -> 7,532 (no references) | 2026-12-22 |
| 6 | `python-fastapi` | `SKILL.md` 4,281 + references 13,031 -> 9,519 + 5,231 | 2026-12-22 |
| 6 | `python-langchain` | 8,022 + 11,102 -> 9,972 + 6,812 | 2026-12-22 |
| 6 | `python-background-jobs` | 7,308 + 3,423 -> 4,757 + 0 | 2026-12-22 |
| 5 | `python-design-patterns` | `SKILL.md` 4,721 + references 10,278 -> 6,217 + 0 | 2026-12-22 |
| 5 | `python-anti-patterns` | 8,161 + 0 -> 3,389 + 0 | 2026-12-22 |
| 5 | `python-architecture-patterns` | 7,926 + 24,865 -> 7,145 + 13,363 | 2026-12-22 |
| 5 | `python-performance` | 3,253 + 17,871 -> 8,576 + 0 | 2026-12-22 |
| 4 | `python-testing` | `SKILL.md` 7,282 + references 18,779 -> 8,350 + 3,907 | 2026-12-22 |
| 4 | `python-async` | 7,535 + 12,400 -> 7,484 + 3,974 | 2026-12-22 |
| 4 | `python-error-handling` | 6,164 + 4,789 -> 8,287 + 0 | 2026-12-22 |
| 4 | `python-resilience` | 6,031 + 5,374 -> 7,588 + 4,788 | 2026-12-22 |
| 4 | `python-configuration` | 6,387 + 4,009 -> 7,495 + 0 | 2026-12-22 |
| 3 | `python-uv` | `SKILL.md` 7,108 + references 8,632 -> 8,379 + 0 | 2026-12-22 |
| 3 | `python-packaging` | 3,642 + 14,539 -> 7,924 + 0 | 2026-12-22 |
| 3 | `python-project-structure` | 6,371 + 0 -> 5,481 + 0 | 2026-12-22 |
| 3 | `python-code-style` | 7,970 + 0 -> 6,299 + 0 | 2026-12-22 |
| 3 | `python-type-safety` | 5,763 + 5,860 -> 7,494 + 0 | 2026-12-22 |
| 7 | `opentelemetry-collector` | `SKILL.md` 12,166 (shared) + assigned references 188,286 -> 8,579 + 31,982 in 7 files | 2026-12-22 |
| 7 | `python-opentelemetry` | 12,166 (shared) + 128,861 -> 9,124 + 25,262 in 3 files | 2026-12-22 |

### Corrections

| Skill | Change | Reason | Source |
| ----- | ------ | ------ | ------ |
| `git-commit` | Dropped `allowed-tools: shell(git:*)`, `license`, and `compatibility` frontmatter | The rules drop those keys; the Git 2.56 note moved into the step that needs it | Rules, "Provenance" |
| `git-commit` | Kept `git add --resolved` (Git 2.56 or later) and the `git history` ban | Both confirmed present | Git 2.56.1, run locally |
| `git-commit` | Added the project's agent instructions to the rules to read, and that a decision record is committed with its change | Project rule | `CLAUDE.md` |
| `agentic-eval` | One example replaces three loops; it handles an unparseable evaluation and stops when the score stops improving | The source's checklist asks for both and none of its code does either | Example executed |
| `agentic-eval` | Rubric scoring no longer raises on a missing dimension | `KeyError` in the source | Executed |
| `documentation-and-adrs` | ADR template, `ADR-001` numbering, and `docs/decisions/` replaced by a pointer to `knowledge/decisions/`, `CLAUDE.md`, and `okf-generate` | Project rule overrides the source | `CLAUDE.md` |
| `documentation-and-adrs` | README template merged from three sources; `pip` and `npm` commands replaced with uv commands | uv project commands only | uv 0.14.0 help, run locally |
| `documentation-and-adrs` | Changelog section names completed and tied to Keep a Changelog 1.1.0 | Source showed three of six | https://keepachangelog.com/en/1.1.0/ |
| `documentation-and-adrs` | Drift script takes path variables; TypeScript examples, rationalizations table, and badge URLs dropped | Plan; reusable as written | Script executed on full, `--depth 1`, and `--depth 3` clones |
| `arc42-documentation` | Scaffold downloads the Markdown "with help" template from the latest release, checks its SHA-256, and writes chapters to `knowledge/architecture/`; docToolchain and AsciiDoc removed | Project rule | https://github.com/arc42/arc42-template (release 2026.11.28), executed |
| `arc42-documentation` | "Quality tree" replaced by the template's current Chapter 10 sections | The current template has no Quality Tree | Downloaded template |
| `arc42-documentation` | Chapter 9 indexes the decision files; "Accepted (inferred)" maps to `status: draft` | Project rule | `CLAUDE.md` |
| `arc42-documentation` | Dropped three references to contracts and skills that are not vendored | Dangling | Plan |
| `python-fastapi` | `sessionmaker(class_=AsyncSession)` -> `async_sessionmaker`; engine built in lifespan inside an app factory | Current async API; no import-time settings read | https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html, executed |
| `python-fastapi` | Session dependency uses `Depends(get_session, scope="function")` | With the default scope the commit runs after the response, so a failed commit still returned success | https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/, both scopes executed |
| `python-fastapi` | `Annotated` dependencies, return annotations, PEP 695 generics | Current docs; code conventions | Executed on Python 3.14 |
| `python-fastapi` | **SECURITY** CORS lists explicit methods and headers beside `allow_credentials=True` | Wildcards are not allowed with credentials; the source kept them | https://fastapi.tiangolo.com/tutorial/cors/, preflight test executed |
| `python-fastapi` | **SECURITY** `jwt.decode` requires `exp` and `sub` and takes a fixed `algorithms` list | PyJWT checks a claim only when present, so a token with no expiry was accepted | https://pyjwt.readthedocs.io/en/stable/api.html, executed |
| `python-fastapi` | **SECURITY** Login verifies against a dummy hash for unknown users | Response timing revealed which accounts exist | https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/, executed |
| `python-fastapi` | **SECURITY** JWT secret is a `SecretStr` from settings, at least 32 bytes for HS256 | PyJWT warns on short keys | https://pyjwt.readthedocs.io/en/stable/usage.html |
| `python-fastapi` | `pip install`, `requirements.txt`, asyncpg, aiosqlite, and the layered tree removed | Plan; no database decided | Plan |
| `python-fastapi` | Added that `ASGITransport` does not run lifespan | Tests silently skip startup | https://fastapi.tiangolo.com/advanced/async-tests/, executed |
| `python-langchain` | `create_react_agent` -> `langchain.agents.create_agent` | Deprecated in LangGraph 1 | https://docs.langchain.com/oss/python/releases/langchain-v1, executed |
| `python-langchain` | Legacy `Conversation*Memory` classes named once as stale; memory is a checkpointer, summarization middleware, or a store | `langchain.memory` no longer exists | https://docs.langchain.com/oss/python/langchain/short-term-memory |
| `python-langchain` | `MemorySaver` -> `InMemorySaver`; `PostgresSaver` used as a context manager with `setup()` | The source form was wrong and had credentials in the URI | Same page |
| `python-langchain` | State uses real reducers instead of string annotations | A string annotation is not a reducer; the key is overwritten | https://docs.langchain.com/oss/python/langgraph/graph-api, executed |
| `python-langchain` | Streaming, tools, and tests moved to the current documented APIs | `astream_events`, `StructuredTool.from_function`, and patching `ainvoke` are not in the current docs | https://docs.langchain.com/oss/python/langchain/streaming, executed |
| `python-langchain` | Hard-coded model ID removed; the model comes from configuration | `claude-sonnet-5` is not the current model | https://platform.claude.com/docs/en/about-claude/models/overview |
| `python-langchain` | **SECURITY** API key assigned in code removed; LangSmith variable names corrected; "the standard" claim dropped | Key in source; stale names; no observability decision | https://docs.langchain.com/oss/python/langchain/observability |
| `python-langchain` | Redis cache, Pinecone, and version strings removed; supervisor routes through subagents as tools | Plan; current multi-agent docs | https://docs.langchain.com/oss/python/langchain/multi-agent, executed |
| `python-background-jobs` | Celery and Redis content removed; patterns stated without a broker; one retry layer | Plan; code conventions | Plan |
| `python-background-jobs` | `datetime.now(UTC)`; standard logging calls; claim as one conditional update; sweep for stuck jobs | Conventions; the source left the already-processing branch empty | Handler executed against fakes |
| `python-design-patterns` | Injected logger with keyword arguments replaced by module-level standard logging | Standard-library logging takes no keyword arguments | Code conventions decision |
| `python-design-patterns` | `get_user` raises instead of returning `None` from a function typed `-> User` | Bug in the source example | Executed on Python 3.14; ty clean |
| `python-anti-patterns` | All BAD and GOOD pairs removed; each item names the owning skill | Plan; removes `requests`, `from_orm`, and the legacy `Query` API | Plan |
| `python-architecture-patterns` | Current typing syntax, `datetime.now(UTC)`, and absolute package imports throughout | Code conventions | Executed on Python 3.14 |
| `python-architecture-patterns` | `Money` defines `__add__` and `__mul__`; totals no longer hard-code a currency | The source's `sum()` raised `TypeError` | Executed |
| `python-architecture-patterns` | Events are frozen keyword-only dataclasses serialized with `dataclasses.asdict` | The source needed dummy defaults and stringified nested value objects | Executed |
| `python-architecture-patterns` | Composition root built once at startup; asyncpg and Stripe adapters replaced by a driver-neutral adapter | The source created a pool per call, called a blocking client in `async def`, and set a global API key; no database is decided | Source reading; plan |
| `python-architecture-patterns` | `pip install pydeps` check replaced with an `rg` import check; four non-vendored Related entries dropped | `pip install` is ruled out; dangling names | Command tested against a fixture |
| `python-performance` | memory-profiler removed in favor of memray; `pip install` lines replaced with `uv run --with` | Unmaintained; uv only | https://bloomberg.github.io/memray/, executed on uv 0.14.0 |
| `python-performance` | line_profiler, memray leak mode, and py-spy container requirements written to current documented behavior | Source forms were dated | https://github.com/pyutils/line_profiler, https://github.com/benfred/py-spy, executed |
| `python-performance` | Added that the default multiprocessing start method on Linux is `forkserver`; timing uses `timeit` and `perf_counter` | The source assumed fork and used `time.time()` | https://docs.python.org/3.14/library/multiprocessing.html, executed |
| `python-performance` | Bounded cache instead of `lru_cache(maxsize=None)`, with a warning against caching methods | Unbounded growth; a cached method keeps instances alive | Executed with a weakref check |
| `python-configuration` | **SECURITY** Startup failure prints field and message from `errors(include_input=False)`, not the exception | `str(ValidationError)` includes the rejected input, so a malformed credential was printed | Executed on pydantic 2.14.4 |
| `python-configuration` | **SECURITY** Secrets are typed `SecretStr` | Masked in `repr` and `model_dump()` | https://docs.pydantic.dev/latest/, executed |
| `python-error-handling` | **SECURITY** `errors(include_input=False, include_url=False)` before errors reach logs or responses | Same input leak | https://docs.pydantic.dev/latest/, executed |
| `python-configuration` | `env_prefix` replaces a `Field(alias=...)` on every field; `SettingsConfigDict`; `NoDecode` for comma-separated lists | An alias bypasses the prefix; the source's list validator never ran | https://docs.pydantic.dev/latest/concepts/pydantic_settings/, executed |
| `python-configuration` | Secret file names include the prefix; unknown `.env` keys are errors; a missing `secrets_dir` warns | Source claims were wrong or missing | Executed on pydantic-settings 2.16.4 |
| `python-testing` | `[tool.pytest]` with `strict = true` replaces `pytest.ini` and `[tool.pytest.ini_options]` | pytest 9 native table | https://docs.pytest.org/en/stable/, executed on pytest 9.2.0 |
| `python-testing` | Async fixtures use `@pytest_asyncio.fixture`; `loop_scope` replaces the removed `event_loop` fixture | Strict mode is the default | https://pytest-asyncio.readthedocs.io/en/stable/, executed |
| `python-testing` | `pytest.raises(TimeoutError)` and `pytest.RaisesGroup`; `httpx.MockTransport` replaces patching `requests`; an injected clock replaces freezegun | Deprecated alias; task groups raise groups; httpx; no time-mocking library chosen | Executed |
| `python-testing` | CI uses SHA placeholders and `uv sync --locked`; the Python matrix and Codecov step are removed | Pin decision; one Python target; no coverage service chosen | https://docs.astral.sh/uv/guides/integration/github/ |
| `python-testing` | Database example uses `sqlite3` instead of legacy SQLAlchemy; coverage uses current keys | No database decided | Executed on coverage 7.18.0 |
| `python-async` | `TaskGroup`, `asyncio.timeout()`, and `Queue.shutdown()` replace `gather`, `wait_for`, and cancelling consumers; aiohttp replaced by httpx | Code conventions; current API | https://docs.python.org/3.14/library/asyncio.html, executed on 3.14.4 |
| `python-resilience` | Retry condition uses `httpx.TransportError` and status codes | httpx exceptions do not derive from the built-in errors the source listed, so its retries never fired on an httpx call | https://www.python-httpx.org/exceptions/, executed on httpx 0.29.0 |
| `python-resilience` | `reraise=True`; four retry examples reduced to one; 500 removed from the retry set; standard logging | Plan; the source's examples disagreed | https://tenacity.readthedocs.io/, executed on tenacity 9.2.1 |
| `python-resilience` | Added a circuit breaker and a `Retry-After` wait | The plan assigns circuit breakers here and the source only named them | Executed with an injected clock |
| `python-error-handling` | Added the missing `ValidationError` import and `from None` on the enum re-raise | The source example raised `NameError` | Executed |
| `python-uv` | `[tool.uv] dev-dependencies` -> `[dependency-groups]` | No longer recommended | https://docs.astral.sh/uv/reference/settings/, executed on uv 0.14.0 |
| `python-uv` | Removed `uv lock --no-install`, `uv pip freeze --require-hashes`, `uv add --path`, and `uv export --hash` | Not in the CLI | `uv lock --help`, `uv add --help`, `uv export --help` |
| `python-uv` | Dockerfile uses digest-pinned bases, `--locked`, a non-root user, and both platforms; version passed with `SETUPTOOLS_SCM_PRETEND_VERSION` | Pin and Docker-first decisions; a build without `.git` fails otherwise | https://docs.astral.sh/uv/guides/integration/docker/, built for amd64 and arm64 |
| `python-uv` | CI uses SHA placeholders, `uv sync --locked`, and full fetch depth; Black step removed | Pin decision; toolchain | https://docs.astral.sh/uv/guides/integration/github/ |
| `python-uv` | **SECURITY** Private index is `explicit = true` and pinned through `[tool.uv.sources]`; never `unsafe-best-match`; credentials from `UV_INDEX_<NAME>_*` | The source's dependency-confusion note was specific to pip | https://docs.astral.sh/uv/concepts/indexes/ |
| `python-packaging` | setuptools and a hard-coded version -> Hatchling 1 with hatch-vcs 0.5 | Toolchain decision | https://github.com/ofek/hatch-vcs, built |
| `python-packaging` | `license = {text = ...}` -> SPDX string with `license-files` | Table form deprecated | https://packaging.python.org/en/latest/guides/writing-pyproject-toml/, wheel metadata inspected |
| `python-packaging` | **SECURITY** Stored PyPI token and `.pypirc` password -> trusted publishing; five unpinned `uses:` -> SHA placeholders | No long-lived secret; pin decision | https://docs.astral.sh/uv/guides/integration/github/ |
| `python-packaging` | twine, `MANIFEST.in`, and `pip install -e .` replaced by `uv build --no-sources`, `uv publish`, and `uv run`; added that `uv version --bump` fails on a dynamic version | Tools ruled out | https://docs.astral.sh/uv/guides/package/, executed |
| `python-project-structure` | Absolute imports in `__init__.py` examples; `__version__` and colocated tests removed | Code conventions; plan | Ruff `TID252` and `F401` on test cases |
| `python-code-style` | `target-version = "py314"`; rule families added to enforce the conventions; mypy, pyright, and `pip install` removed | Toolchain decision; conventions were prose only | `ruff rule <code>`, each fired on a bad file (Ruff 0.17.8) |
| `python-type-safety` | mypy strict block -> ty configuration with opt-in rules; `# ty: ignore[rule]`; ty reads `requires-python` | ty has no `strict` setting | https://docs.astral.sh/ty/reference/configuration/, executed on ty 1.5.0 |
| `python-type-safety` | PEP 695 syntax; `Result` class with two ignores -> `Ok \| Err` union with `match`; ABC repository -> `Protocol` | Code conventions; the original needed suppressions | `ty check` passes; executed |
| `opentelemetry-collector` | **SECURITY** Literal tokens and passwords replaced by `${env:NAME}` | Secrets in configuration; the bare `${VAR}` form is not the documented syntax | https://opentelemetry.io/docs/collector/configuration/ |
| `opentelemetry-collector` | **SECURITY** `0.0.0.0` receivers and published diagnostic ports replaced by service-name binds and host-loopback publishing | Upstream endpoint-binding guidance | https://opentelemetry.io/docs/security/config-best-practices/ |
| `opentelemetry-collector` | **SECURITY** `:latest` images pinned by digest; `--privileged` host metrics replaced by a read-only mount | Pin decision; least privilege | `knowledge/decisions/`, `validate` |
| `opentelemetry-collector` | **SECURITY** Server mutual TLS uses `client_ca_file` | `ca_file` on a server is rejected | `validate` on Collector contrib 0.167.0 |
| `opentelemetry-collector` | **SECURITY** "API key auth via the filter processor" removed and named as not authentication | A filter is not an authenticator | Auth extension documentation |
| `opentelemetry-collector` | **SECURITY** Hashing an attribute is flagged as guessable for low-entropy values; keyed `hmac-sha256` shown | `sha256` is not a valid `hash_function` | Redaction processor README, `validate` |
| `opentelemetry-collector` | `batch` processor replaced by exporter-side batching; component IDs updated to current names | `batch` and the old aliases are deprecated; `logging` is rejected | https://opentelemetry.io/blog/2026/collector-batching-migration, startup log |
| `opentelemetry-collector` | Internal telemetry uses `readers`; internal metric names corrected and four invented names removed | Key rejected; names checked on the metrics endpoint | `validate`, internal telemetry documentation |
| `opentelemetry-collector` | OTTL examples rewritten: no `env()`, `Truncate()`, or `if()`; `$$1` capture syntax | Source examples fail to parse | `validate`, ottlfuncs README |
| `opentelemetry-collector` | Compose health check and volume ownership corrected | The image has no shell or curl; the Collector crash-looped on an unowned volume | Compose stack run end to end |
| `python-opentelemetry` | `LoggingHandler` import path, public log SDK paths, and stable semantic-convention imports | SDK handler removed; private paths stale | Import probe on Python 3.14 |
| `python-opentelemetry` | `gen_ai.provider.name` and current GenAI metric names; stale names called out once | Renamed upstream; status is Development | https://opentelemetry.io/docs/specs/semconv/gen-ai/ |
| `python-opentelemetry` | **SECURITY** GenAI content capture stated as off by default and a user decision | Prompts and tool data are sensitive | Same |
| `python-opentelemetry` | **SECURITY** Claude Code traces need the enhanced-telemetry beta flag; the content variables are listed as off | The source omitted the flag | https://code.claude.com/docs/en/monitoring-usage |
| `python-opentelemetry` | uv commands for bootstrap; all version and migration sections dropped | Toolchain decision; no library target | Executed under uv |

Security fixes:

- `python-fastapi`: CORS lists explicit methods and headers beside `allow_credentials=True`
- `python-fastapi`: `jwt.decode` requires `exp` and `sub` and takes a fixed `algorithms` list
- `python-fastapi`: Login verifies against a dummy hash for unknown users
- `python-fastapi`: JWT secret is a `SecretStr` from settings, at least 32 bytes for HS256
- `python-langchain`: API key assigned in code removed; LangSmith variable names corrected; "the standard" claim dropped
- `python-configuration`: Startup failure prints field and message from `errors(include_input=False)`, not the exception
- `python-configuration`: Secrets are typed `SecretStr`
- `python-error-handling`: `errors(include_input=False, include_url=False)` before errors reach logs or responses
- `python-uv`: Private index is `explicit = true` and pinned through `[tool.uv.sources]`; never `unsafe-best-match`; credentials from `UV_INDEX_<NAME>_*`
- `python-packaging`: Stored PyPI token and `.pypirc` password -> trusted publishing; five unpinned `uses:` -> SHA placeholders
- `opentelemetry-collector`: Literal tokens and passwords replaced by `${env:NAME}`
- `opentelemetry-collector`: `0.0.0.0` receivers and published diagnostic ports replaced by service-name binds and host-loopback publishing
- `opentelemetry-collector`: `:latest` images pinned by digest; `--privileged` host metrics replaced by a read-only mount
- `opentelemetry-collector`: Server mutual TLS uses `client_ca_file`
- `opentelemetry-collector`: "API key auth via the filter processor" removed and named as not authentication
- `opentelemetry-collector`: Hashing an attribute is flagged as guessable for low-entropy values; keyed `hmac-sha256` shown
- `python-opentelemetry`: GenAI content capture stated as off by default and a user decision
- `python-opentelemetry`: Claude Code traces need the enhanced-telemetry beta flag; the content variables are listed as off

### Process changes made during this run

- Each `sources` entry now records the reference's lock-file `hash`. `scripts/skill-drift.py` compares it with
  `.reference/skills.sh/skills-lock.json`, and `scripts/sync-reference-skills.sh` runs it after vendoring and prints
  which references changed.
- A contradiction that turns out to be a project decision is recorded as one, named for its subject, in
  `knowledge/decisions/`. This run raised two, both drafts: `2026-12-21-python-code-conventions.md`, later folded into `2026-12-22-python-code-style-and-checks.md`, (C4, C9 to C12,
  C15, C19) and `2026-12-21-pin-images-and-actions.md`, later folded into `2026-12-22-dependencies-and-pinning.md`, (C20). C18, C21, and C24 are choices about what a skill
  covers, not project decisions, and stay here.
- The write phase copies corrections and sizes here after each batch.
- 2026-12-22: the Open Knowledge Format skills now carry the same `sources` block as every other active skill. They
  are otherwise verbatim, and `scripts/skill-drift.py` checks that.

### Review (2026-12-22)

- **Standards:** targets verified 2026-12-21 (the six rows added on 2026-12-22 that day) against endoflife.date and
  the PyPI JSON API. Context7 was unavailable throughout, and no advisory source was checked. The user moved no
  target during the run; prek, import-linter, pytest-socket, typeguard, Hypothesis, and pytest-cov gained targets
  after the write phase.
- **Results:** 25 targets, 23 written and 2 copied through. Every check in the rules passes: integrity, budgets
  (nothing over a ceiling; no description over 350 characters), security and staleness (every hit is a named stale
  tool or a "don't" line), and `scripts/skill-drift.py`. No routing collision remains.
- **Sizes**, reference root to `.claude/skills`, in characters with the rules' "Measure" commands, and estimated
  tokens at characters / 4:

  | Level | Reference root | Active skills | Tokens before -> after |
  | ----- | -------------- | ------------- | ---------------------- |
  | Always-on (descriptions) | 10,682 | 10,033 | 2,670 -> 2,508 |
  | Activation (`SKILL.md`) | 174,109 | 190,095 | 43,530 -> 47,524 |
  | On demand (`references/`) | 633,631 | 115,979 | 158,410 -> 28,995 |

  Activation grew because many skills folded their reference files into the body. 19 of 23 written skills are over
  the 6,000 target, as are four reference files; the largest are `python-langchain` (9,972), `documentation-and-adrs`
  (9,882), `python-fastapi` (9,549), and `python-opentelemetry` (9,124, with `sdk-setup.md` at 10,786).
- **Corrections:** 89, of which 18 are the security fixes listed above. Review added two:

  | Skill | Change | Reason | Source |
  | ----- | ------ | ------ | ------ |
  | `python-fastapi` | A mounted sub-application's lifespan does not run unless the parent's lifespan enters it | The skill said it "runs its own lifespan" | Executed on FastAPI 0.168.4 |
  | `python-testing` | States pytest-cov 7 and Hypothesis 6 as targets | Both gained a target on 2026-12-22 | `knowledge/standards/version-targets.md` |

- **Settled by decisions adopted after the write phase:** the Ruff rule families and line length 120 in
  `python-code-style`, the `KWATZ_` settings prefix, `typing.Protocol` ports with role names, and the four layers
  under `src/<package>/`. See the 2026-12-22 records in `knowledge/decisions/`.
- **Markdown rule:** Python inside code fences keeps PEP 8's two blank lines between definitions. No file has
  consecutive blank lines outside a fence.

### Standards delta for the next run

Decisions adopted on 2026-12-22, after every skill was written. Each row is a skill that now disagrees with an
adopted record or lacks what it requires. A re-sync starts here: `/skill-sync-plan`.

| Decision | Skills | What is stale or missing |
| -------- | ------ | ------------------------ |
| `2026-12-22-timestamps.md` | `python-architecture-patterns`, `python-background-jobs`, `python-fastapi`, `python-testing` | Examples use `datetime.now(UTC)`; the record makes Whenever `ZonedDateTime` and RFC 9557 strings the standard. Whenever has no version target |
| `2026-12-22-python-code-style-and-checks.md` | `python-code-style` | `ASYNC` is not selected; prek is not mentioned; the `DTZ` row needs the timestamp record's framing |
| `2026-12-22-dependencies-and-pinning.md` | `python-uv`, `python-code-style`, `python-type-safety`, `python-packaging` | Ranges are written `>=0.17,<0.18` where the record says `~=`; `python-uv` lacks `exclude-newer = "3 days"` and names the pre-commit `uv-lock` hook where prek is the standard |
| `2026-12-22-python-testing.md` | `python-testing`, `python-architecture-patterns` | No `tests/functional/`, `tests/data/`, or `tests/support/`; no pytest-socket, typeguard, env isolation, doctests, or Hypothesis profiles; `AsyncMock` is offered for collaborators where the record requires hand-written fakes; `filterwarnings` and the `fail_under = 80` placeholder against "no threshold"; pytest-asyncio strict mode is taught while the async plugin is undecided |
| `2026-12-22-hexagonal-architecture.md` | `python-architecture-patterns` | import-linter contracts are not shown; the skill checks imports with `rg` |
| `2026-12-22-application-lifecycle-and-dependency-injection.md` | `python-fastapi` | No typed state, connector factories on an exit stack, or use cases built per request |
| `2026-12-22-domain-models-and-errors.md` | `python-error-handling`, `python-architecture-patterns` | Frozen slotted dataclasses, `from_raw`, and the ordered error-to-response table are not taught |
| `2026-12-21-container-platforms.md` | `python-uv` | Nothing on publishing the image to the GitHub container registry |

Still a draft, so it changes no skill: `2026-12-22-persistence-and-unit-of-work.md`. `python-fastapi` commits in the
session dependency, and the draft has the use case commit through a unit of work.

### Open items

- `opentelemetry-collector` uses the contrib image in examples (core or a custom build are the alternatives) and adds a one-shot init container to own the queue volume. Unconfirmed.
- `python-opentelemetry` bridges standard-library logging with `opentelemetry-instrumentation-logging`, defaults to OTLP gRPC through a Collector, and keeps GenAI and Claude Code content capture off. Unconfirmed.
- Left out of batch 7 as unconfirmed: the source's rationale for pprof and zpages risks, and its `file_storage` claims about network filesystems and a bbolt CVE.
- The Collector reference files total 31,982 characters against a 32,000 ceiling, so any addition needs a matching cut.
- The Kubernetes, ECS, VM, serverless, and JavaScript material is dropped until a spec or steering supports it (user, 2026-12-22).
- `python-type-safety` sets five default-off ty rules to `error`. Unconfirmed.
- `python-uv` uses `python:3.14-slim`, a system user `app`, and a `VERSION` build argument for the runtime image. The Docker-first decision leaves the base image open.
- `python-packaging` describes a release flow: a `vX.Y.Z` tag triggers trusted publishing to PyPI. Unconfirmed, and docs-confirmed only (not executed).
- Left out of batch 3 as unverified: the license-classifier deprecation, editor settings, and pre-commit hook revisions.
- `python-resilience` hand-rolls a circuit breaker because no library is chosen, retries 429, 502, 503, and 504, and adds that a non-idempotent `POST` needs an idempotency key or no retry.
- The CI example in `python-testing` has no Docker job for the two platforms; the skill says that job is not defined yet.
- Confirmed by execution only in batch 4, not by documentation: Hypothesis APIs, coverage.py keys, and three tenacity attributes.
- `python-performance` keeps a short, driver-neutral database section although the plan listed that topic under Drops; kept so no topic area is dropped.
- Not executed in batch 5 (documentation only): `py-spy top` and `dump`, `memray attach` and `--live`.
- Starlette's sync `TestClient` now warns that httpx is deprecated there in favor of httpx2. `python-fastapi` uses `httpx.AsyncClient` with `ASGITransport`, which does not warn. The httpx choice may need revisiting.
- `python-langchain` says not to enable LangSmith without a decision, because it sends prompts and outputs to an external service.
- Not verified in batch 6: the `uvicorn[standard]` extra, `Depends(scope="lifespan")` (docs only), and database-backed checkpointers (could not import here).
- arc42 has no row in the version targets; the skill names no version and uses the latest release.
- `arc42-documentation` derives eleven chapter file names from the template titles; `CLAUDE.md` gives only one.
- Confirm the library rule with the user.
- Context7 is not configured. Verification uses canonical docs by URL.
- Undecided, so no skill states one: a database and driver, a logging library, a vector store, an LLM provider, a
  task queue.
- No reference skill covers the MCP Python SDK.
- The local reference root is still empty.
- No advisory source (https://osv.dev) was checked in any phase of this run.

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
    `knowledge/decisions/2026-12-21-container-platforms.md`.
  - Vendor skills as references and consolidate them. See
    `knowledge/decisions/2026-12-21-consolidate-skills-from-references.md`.

### Open items

- Run the first sync: `/skill-sync-plan`.
- Context7 is not configured in this repository. Until it is, verification falls back to canonical docs, package
  registries, and security advisories named by URL.
- `CLAUDE.md` names the `documentation-and-adrs` and `arc42-documentation` skills. Both are reference-only until the
  first sync; plan their routing against each other and against `python-architecture-patterns`.
- The local reference root has a README and no skills yet.

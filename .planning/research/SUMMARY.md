# Project Research Summary

**Project:** Kwatz
**Domain:** Local, time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub (Python 3.14, async, flat-file journal, always-on FastAPI server in Docker)
**Researched:** 2026-12-22
**Confidence:** MEDIUM overall. HIGH for the stack and the storage mechanics (several measured locally). MEDIUM for upstream behavior, which was read from vendor specs and documentation, not exercised against a real tenant. Several Atlassian behaviors rest on community reports and must be spiked before the phases that depend on them.

## Executive Summary

Kwatz is an append-only mirror of three upstreams, built so that a query's completeness can be shown rather than trusted. Every record carries two times, when the change happened at the source and when Kwatz observed it. The journal is ordered by observation, so a long-running consumer can ask for everything learned since its last visit, and source-time order is an index built on top. Experts building this shape (change-data-capture mirrors, connector platforms, event stores) use checkpoint-driven connectors, an immutable log as the source of truth, and projections that read the log by cursor. The research supports the same shape at Kwatz's size: immutable JSON Lines segments, each published by a commit file that also holds the ingest checkpoint; one always-on server as the single writer; thin hand-written aiohttp clients instead of upstream SDKs; msgspec for JSON, Whenever for time, tenacity for retries, click for the CLI, and the git CLI for repositories.

The recommended approach is to build the write side (milestone 1, "Mirror") in ten phases. The journal, identity rules, and port contracts come first, because a multi-day organization backfill cannot be redone cheaply once the format is wrong. Raw payloads are stored as the bytes received, not re-serialized. GitHub's repository activity endpoint is captured from the first ingest, since it is the only source of ref-movement times. Jira comes before Git and GitHub's REST API, because field-level history exercises the time rules hardest. Redaction lands before any organization-scale backfill runs against a real site.

The key risks are upstream behaviors that look like success. An expired Jira token can return `200` with an empty result, which reads as "nothing changed" and can record every issue as deleted. Paging over a moving result set skips items. Jira and Confluence date filters are read in the account's time zone, to the minute. Search results truncate history. Deletions are invisible to any "updated since" query. On the Git side, a `--mirror` clone prunes refs Kwatz creates, and `git gc` deletes history after a force push. Each has a prevention strategy that belongs in the journal and port contracts (phases 2 and 3) and in the run-control phase (5), not in the per-source phases.

## Key Findings

### Recommended Stack

Specifiers follow the dependency records as compatible releases; `uv.lock` holds exact versions. The three-day release cooldown puts `fastapi` at 0.168.3. Versions were taken from the PyPI JSON API on 2026-12-22. Full detail is in `STACK.md`.

**Core technologies:**
- **aiohttp ~=3.14**: all upstream HTTP and the CLI's calls to the server. Owner's direction. Proxies are supported through `proxy=` and `trust_env=True`. HTTPS proxy URLs and SOCKS are not supported, so that need is a spike.
- **msgspec ~=0.23.0**: JSON only. `msgspec.Raw` keeps each item's bytes exactly. Do not add `orjson`, which turned a 30-digit integer into a float in a local test.
- **Whenever ~=0.11.1**: time, recorded. Parses `Z`, `+0000`, `-0800`, and `-08:00`, which covers Jira's colon-less offset.
- **FastAPI ~=0.168.3, Uvicorn ~=0.58.0 with one worker, uvloop, httptools**: the always-on server. One worker is a correctness rule, not a tuning knob.
- **Pydantic ~=2.14 and pydantic-settings ~=2.16**: API schemas and configuration. Scopes go in a TOML file read through `tomllib`; secrets stay in environment variables.
- **tenacity ~=9.2**: the only retry layer, built in the connector factory with a `Retry-After`-aware wait.
- **click ~=8.5**: the CLI. It is already installed through Uvicorn. Each command runs through `asyncio.run`.
- **Standard library**: `compression.zstd` (Python 3.14), `uuid.uuid7`, `asyncio` for scheduling and tasks, `fcntl.flock` for the single-writer lock, `tomllib`, `sqlite3` if the derived index is adopted (see open questions).
- **git CLI** through `asyncio.create_subprocess_exec`. Not pygit2, dulwich, or GitPython (GitPython's own README says it leaks resources in daemons).
- **Milestone 2 only: the official `mcp` SDK** with hand-written tools. Nothing in milestone 1 depends on it. See the httpx conflict below.
- **Testing**: an `aiohttp.web` fake server for each upstream, and Uvicorn on an ephemeral port for functional tests. No `vcrpy` recordings of real upstreams.
- **Git LFS 3.x** for `docs/assets/`, tested alongside prek 0.5.3.

**Stack rejections (do not add):** httpx, httpx2, respx, githubkit, fastapi-mcp, requests-based SDKs (`jira`, `atlassian-python-api`, PyGithub), aiofiles, aiofile, aiohttp-retry, backoff, zstandard, backports.zstd, uuid6, uuid-utils, Celery or any broker, APScheduler (until cron expressions are needed), Typer, several Uvicorn workers.

### Expected Features

Full inventory, including the per-entity history table and source IDs, is in `FEATURES.md`. Its API facts were read from Atlassian's OpenAPI specs and GitHub's schema and documentation (HIGH). Its category and scope calls are judgments (MEDIUM).

**Headline findings:**
1. Completeness is only provable relative to the credential's visibility and the sweep time. A completeness claim has to name the identity, the scope, and when Kwatz looked.
2. GitHub does record ref movements. The repository activity endpoint returns push, force-push, branch creation and deletion, and merges, with `before`, `after`, `ref`, actor, and a timestamp. Observed history reaches back to 2023-03-07 on old public repositories. Retention is not documented (MEDIUM). `PROJECT.md` says Git does not record this, which is true of Git but not of GitHub (see conflicts).
3. A Confluence version number is not stable. Deleting a version renumbers the later ones.
4. Jira comment bodies have no history. Only the current text can be fetched. Deleted comments disappear.
5. No source offers a complete deletion feed. Deletions are found by reconciling inventories.
6. Webhooks need a reachable URL and still need polling. Polling is the design for a local service.

**Must have (table stakes, milestone 1):**
- Scope configuration with include and exclude; a credential preflight that reports identity, visible projects, spaces, and repositories, and token expiry
- Append-only journal with observed and source time, raw and normalized forms, crash-safe writes, and format version from day one
- Resumable backfill with checkpoints per scope and stream; incremental sync with an overlap window and de-duplication
- Stable record identity (never Jira keys, names, or Confluence version numbers)
- Deletion detection by reconciliation sweep, recorded as "no longer visible" unless proven
- Rate-limit handling per upstream, honoring headers; scheduler in the single-writer server; failure isolation with a recorded gap ledger
- Status through the CLI (checkpoint, last success, lag, errors, remaining budget)
- Journal verify and rebuild-normalized-from-raw
- Plain-text layout usable with ripgrep
- Docker image with the CLI through Docker; secrets kept out of the journal and logs
- Redaction that survives re-ingest

**Should have (differentiators, milestone 1):**
- Coverage manifest: what was enumerated, when, by which identity, and what is missing (the Core Value)
- Provenance on every change: recorded upstream, observed by Kwatz, or derived. Also marks "history begins at first observation"
- Full upstream history backfill (Jira changelog, Confluence versions, GitHub timeline), not only current state
- GitHub ref journal: activity endpoint backfill plus a ref snapshot each sync
- Edit history capture: GitHub `userContentEdits`, Confluence comment versions
- Explicit separation of "deleted by upstream" (content kept) and "redacted" (content removed)
- Cost estimate and dry run before backfill

**Milestone 2 (read side):** time-sliced and item queries, cursor-based replay, a completeness statement with results, rewrite detection and de-duplication of common content, HTTP, MCP, and CLI read commands with bounded, paged results, and read-one-item-with-history.

**Defer or refuse (anti-features, from PROJECT.md and the research):**
- Out of scope per PROJECT.md: summarization, trajectory analysis, synthesis agents, indexing beyond the source-time index, auth, Data Center testing, arm64 testing, pull requests and CI for this repository
- Recommended against by the research: webhook receiver as the sync method; the GitHub Events API as history (30 days, 300 events); snapshot-and-overwrite sync; write-back to upstream; a generic connector plugin framework; Airbyte, Fivetran, or Singer as the ingest engine; rendered HTML as the stored form
- Defer, record as a known gap: LFS content, images uploaded into bodies, as-of reconstruction (D10), webhooks as hints

### Architecture Approach

Full design is in `ARCHITECTURE.md`. Hexagonal layout, four layers, import contracts enforced by import-linter at the workspace root.

**Major components:**
1. **`kwatz-core` (domain and use cases)**: Observation, ChangeRecord, Checkpoint, Coverage, Suppression, pure sync planning, and ports. Use cases: RunSync, Reconcile, Redact, Rebuild, ReadJournal, Verify. Does no I/O.
2. **Source packages** (`kwatz-ingest-jira-cloud`, `kwatz-ingest-confluence-cloud`, `kwatz-ingest-github`, shared `kwatz-atlassian`): paging, auth, rate headers, upstream checkpoint format, raw-to-change mapping, git mirroring. They do not write the journal and do not import each other.
3. **`kwatz-storage-filesystem`**: segment and commit format, atomic publication, recovery, sequence assignment, the redaction rewrite. It knows no upstream.
4. **`kwatz-server`**: composition root, settings, scheduler loop, HTTP controllers, and the store lock. The only writer.
5. **`kwatz-cli`**: an HTTP client of the server. It never opens the store for writing.
6. **`kwatz-mcp` (milestone 2)**: its own tools, descriptions, limits, and result shaping over the same use cases. Not generated from HTTP routes.

**Key patterns:**
- **Journal of observations, not normalized records.** Raw observations are immutable and carry the sequence number. Change records are a rebuildable projection. Rebuilding never renumbers history, so cursors survive.
- **Immutable segments plus a commit file.** Nothing is appended to a published file. Each batch writes new segments, then one commit file names them. The commit file is the commit point, and it carries the checkpoint, so data and cursor move together.
- **Publication with `os.link`, not `os.rename`.** `os.rename` silently replaces an existing file. `os.link` fails if the target exists, which is the no-overwrite default. `fsync` the parent directory after linking.
- **Two times and wind-back by correcting record.** Content takes the latest observation. Time takes the earliest `source_at` ever reported for a `change_key`. A later earlier time is a new record with `supersedes` set, never an in-place edit.
- **Pure planning in the core, timers in the server.** The core decides what is due and how the rate budget is shared (incremental before backfill). The server holds the loop and task group.
- **Census for completeness.** Updated-since queries cannot see deletions or skipped items. A scheduled census lists every id per scope, compares it with what is held, and records a `census` commit with counts.
- **Projections with cursors.** Dedup state, the source-time index, and future indexers each consume commits after a cursor and record where they got to. "Trigger indexing" is a notification after commit.

**Repository layout (draft, to revise before adopting):** `packages/kwatz-*`, with `docs/assets/` for the LFS image. Packages named `-cloud` from the start so Data Center does not force a rename. The journal layout is `commits/`, `raw/`, `changes/v<N>/`, `git/`, `.staging/` (hidden, swept at startup), `snapshots/`, `derived/` (disposable), plus `FORMAT` and `LOCK`.

### Critical Pitfalls

Full list (26 items with phase mapping and a "looks done but isn't" checklist) is in `PITFALLS.md`.

1. **A dead credential reads as "nothing there."** Jira `search/jql` can answer `200` with an empty list when the token is missing or invalid; the signal is the `X-Seraph-LoginReason` header. GitHub returns `404` for resources the token cannot see. **Prevent:** identity check before every run and mid-run; treat a non-OK login reason as a hard failure; never advance a watermark from an empty run without a passing identity check after it; record identity and visible scope per run, and alert on shrinkage.
2. **Paging over a moving result set skips items.** An item updated mid-run jumps to the end and the next page's first item is lost. **Prevent:** backfill in an immutable order (by id or creation); incremental uses keyset or repeats the window; the next watermark is the source's run-start time minus an overlap, never the local clock and never `max(updated)`.
3. **JQL and CQL dates are read in the account's time zone, to the minute.** A west-of-UTC account starts its window hours late. **Prevent:** read the profile zone from identity each run, or use relative bounds or epoch milliseconds; truncate bounds to the minute with `>=`; test with a fake that interprets bounds far from UTC. The owner's Kwatz zone is not the Atlassian profile zone and must not be substituted for it.
4. **Search results are treated as complete history.** `expand=changelog` is cut (40 entries in one open ticket, 100 in older material). Search is eventually consistent. **Prevent:** enumerate ids with search, fetch history with `changelog/bulkfetch` and page to the end, fetch comments from the comment endpoint, and never persist `nextPageToken` as the only resume point.
5. **Deletions, moves, and permission loss are invisible to `updated`.** A transferred GitHub issue answers `301`, a deleted one `410`, an inaccessible one `404`. **Prevent:** identity is the immutable id; reconciliation sweep diffs inventories; record `no_longer_visible` with the response code, and say `deleted` only on positive evidence; a circuit breaker stops writes if a large share of a scope disappears at once.
6. **Git updates destroy the history the mirror exists to keep.** `git clone --mirror` has refspec `+refs/*:refs/*`, and `fetch --prune` deleted a locally created `refs/kwatz/*` ref in a test. `gc` prunes unreachable objects after two weeks by default. **Prevent:** a bare repository with explicit refspecs for `refs/heads/*`, `refs/tags/*`, and pull request heads; `gc.pruneExpire=never`; derive ref movements by diffing state, not fetch output; pin old tips before the ref changes.
7. **A raw payload is not what was received.** `orjson` turned a 30-digit integer into a float and dropped duplicate keys. A decode-and-re-encode loses information the parser decided. **Prevent:** store response bytes as received; slice items with `msgspec.Raw`; never re-serialize on the raw path.
8. **Redaction removes one copy and ingest restores it.** A pasted secret recurs in snapshots, changelog old and new values, plain-text projections, quoting comments, and Git objects. **Prevent:** a durable suppression list consulted before every ingest write, keyed by a keyed hash (not a plain hash of a short secret); a redaction commit that replaces files and journals a `redacted` record; find copies by content search, not only by id; test by planting a marker and searching every byte after redact and re-ingest.
9. **Tokens leak into logs, the journal, or Git config.** `repr()` of an aiohttp `ClientResponseError` includes the `Authorization` header; a token in a clone URL is saved in `.git/config`. **Prevent:** one HTTP wrapper that converts library exceptions to domain errors with method, path, and status only; a secret type that does not print; `GIT_ASKPASS` or a credential helper with `GIT_TERMINAL_PROMPT=0`; read-only scoped tokens.
10. **The server is reachable by others.** `-p 8000:8000` publishes on every interface, and a web page can reach a loopback service through DNS rebinding. **Prevent:** Compose publishes `127.0.0.1:8000:8000`; a `Host` and `Origin` allow list on every route; no permissive CORS. State the accepted risk: anyone with the machine or Docker socket reads everything.

Also important: a second writer appears when Uvicorn runs more than one worker or a second container mounts the same volume (`flock` plus one worker plus refusing to start without the lock). Git LFS must be installed before the image is added (`git lfs install --local`, commit `.gitattributes`, then add the image). Blocking file I/O and unbounded work on the event loop need one writer thread per batch, bounded queues, streamed bodies, and explicit `sock_connect` and `sock_read` timeouts.

## Implications for Roadmap

Milestone 1 is the write side, Mirror, in ten phases. The count sits at the top of the 6-10 range set by the owner, because each phase carries a format, correctness, or upstream risk that is easier to close on its own. Milestone 2 (Access) is sketched after the phases and is not broken down.

### Phase 1: Workspace, guardrails, and README

**Rationale:** Everything else needs a working workspace, hooks, and a Docker skeleton. The README and LFS setup come first because the owner asked for the README to be maintained at every step and the image must enter the repository correctly.
**Delivers:** uv workspace with `kwatz-core` and the server and CLI skeletons; import-linter contracts at the root; Ruff, ty, and pytest; prek hooks (`pre-commit` only, with LFS hooks reconciled); Git LFS with `.gitattributes` committed before the image; the project image in `docs/assets/`; a README with the image at the top; a Docker image that builds; version-target rows for each library; arm64 explicitly not tested.
**Addresses:** Workspace requirement; README requirement; LFS requirement.
**Avoids:** Pitfall 26 (LFS and hooks), Pitfall 9 (secrets never in configuration committed to Git), Pitfall 23 (client defaults set here: connector limits, timeouts).
**Research flag:** Standard patterns. Skip research-phase. The LFS sequence is tested.

### Phase 2: Domain model, ports, and identity and time rules

**Rationale:** Port contracts decide where cursors, deletion, coverage, and redaction live. The research is explicit that these cannot be left to the per-source phases, or three ingesters get rewritten.
**Delivers:** Observation and ChangeRecord v1 schemas (provenance, two times, `schema` version, `change_key`); run outcome type that separates "empty" from "could not see" and distinguishes complete, partial, and failed; visibility states (`observed`, `no_longer_visible`, `disappeared`, `redacted`); timestamp rules (UTC normalization, configured zone for offset-less values marked inferred, plausibility flags); identity rules per source; ports and in-memory fakes with a shared contract test suite that every journal and source must pass; plain-text projection shape.
**Uses:** Whenever, Pydantic (not in domain), frozen dataclasses.
**Addresses:** Stable identity (T6); provenance (D2); coverage inputs (T11); two times.
**Avoids:** Pitfalls 1 (run outcome), 5 (visibility states), 17 (sequence rather than clock), 18 (time origin and inference), 24 (version field on every record from the first write).
**Research flag:** Low. Domain design with a decision-record dependency. Runs the non-code spikes that need owner credentials as they become available; the spikes gate phases 7 to 10, not this one.

### Phase 3: Filesystem journal

**Rationale:** The owner wants the journal solved early so ripgrep can scan it. A format change after a multi-day backfill means redoing the backfill. Redaction hooks, the checkpoint-in-commit rule, and the plain-text projection all belong in the format.
**Delivers:** Layout (`commits/`, `raw/`, `changes/v1/`, `.staging/`, `FORMAT`); commit protocol (stage, fsync, `os.link` into place, fsync directory, commit file as commit point); checkpoint and window inside the commit file; sequence assignment under an `asyncio.Lock` with the observed clock clamped; startup recovery (empty `.staging/`, quarantine unnamed data, ignore an unterminated last line); `replaces` and suppression hooks; `codec` field in the manifest (plain JSONL now); raw stored as bytes received; `verify`; the crash-injection test suite that kills the writer between every step.
**Uses:** msgspec (`Raw`, `encode_lines`, `decode_lines`, `format` with `indent=-1`), `asyncio.to_thread` once per batch, `os.link`, `os.fsync`.
**Addresses:** Append-only journal (T3); raw and normalized forms; verify (T13); plain-text layout (T15); redaction format (T9, D6).
**Avoids:** Pitfalls 8 (checkpoint and data together), 12 (torn writes), 13 (file count: about 1,000 observations or 16 MiB per segment, starting guesses), 16 (plain-text projection), 17 (sequence), 19 (raw bytes).
**Research flag:** Medium. fsync cost on the target volumes, hard links on Docker named volumes and bind mounts, and the crash-injection harness. Plan a research pass before this phase.

### Phase 4: Server, single writer, CLI, and Docker walking skeleton

**Rationale:** The server must be the only writer from the first ingest, so the CLI, locking, and exposure rules have to exist before any upstream does. A fake source proves the whole path end to end in Docker.
**Delivers:** Settings (`pydantic-settings` for environment, TOML for scopes, `SecretStr` for tokens); `flock` on `LOCK` held for the server's life, refusing to start without it; one Uvicorn worker, enforced; Compose with `127.0.0.1` publishing; `Host` and `Origin` allow list; named volume for the store with `rg` in the image; `RunSync` with a unit-of-work factory; a fake source; HTTP control routes; CLI commands that call HTTP only; status output.
**Uses:** FastAPI, Uvicorn, uvloop, httptools, click, aiohttp (CLI client).
**Addresses:** Server always running (T10 partly); CLI and status (T12); Docker (T16).
**Avoids:** Pitfalls 14 (second writer), 15 (volume choice), 22 (exposure), 23 (loop blocking), 21 (secrets in settings).
**Research flag:** Low. FastAPI and Uvicorn skeleton, a flock. The volume and lock behavior across Docker Desktop is a spike, not a planning blocker.

### Phase 5: Run control

**Rationale:** Rate limits, scheduling, gap recording, and reconciliation are shared by every source. Building them once here keeps the three ingesters from each rewriting them.
**Delivers:** Planner (incremental before backfill; one budget per credential); rate gate per upstream with a "not before" time, fed by header signals, with fakes for each signal shape (GitHub 403 vs 429, GraphQL 200-with-errors, Atlassian `Retry-After` and `RateLimit-Reason`); tenacity at the connector factory only; scheduler loop from durable last-complete per scope (asyncio task group, one loop per source, catch and record failures inside each loop); gap ledger and run manifests; suppression check before staging; `Reconcile` use case (census, `disappeared` records, mass-disappearance circuit breaker); overlap window setting.
**Uses:** asyncio, tenacity, the checkpoint in the commit as schedule state.
**Addresses:** Rate-limit handling (T8); scheduler (T10); gap ledger (T11); reconciliation mechanism (T7, the source-specific sweeps come later).
**Avoids:** Pitfalls 7 (per-upstream limiter), 9 (backfill failure classes), 25 (overlap, starvation, sleep), 6 (completeness recorded), 2 (watermark moves only after complete).
**Research flag:** Low to medium. Standard patterns; the header semantics are documented HIGH for each upstream.

### Phase 6: Git mirroring

**Rationale:** Git is the most irreversible source: a force push can delete history permanently. Its mechanics, including the pin and prune rules, must be right before any GitHub API work refers to commits.
**Delivers:** Bare repositories with explicit refspecs (`refs/heads/*`, `refs/tags/*`, pull request heads); `gc.pruneExpire=never`; automatic maintenance off, run from the writer only; ref movements derived from state diffs; keep refs (`refs/kwatz/keep/<old id>`) created before the movement is committed; activity endpoint captured on first ingest; commit records with tree id and `git patch-id --stable`; wikis as `<repo>.wiki.git` with states absent, empty, mirrored, and denied; LFS as an off-by-default per-repository setting with skips recorded as gaps; `GIT_NO_LAZY_FETCH=1` on every git subprocess; `GIT_ASKPASS` and `GIT_TERMINAL_PROMPT=0`; streamed output and killed children on cancellation.
**Uses:** git CLI through `asyncio.create_subprocess_exec`.
**Addresses:** Commits on branches (FULL); ref movement (D4); wiki (T-level); commit records.
**Avoids:** Pitfalls 10 (history loss), 11 (incomplete clone), 21 (token in config), 23 (git piping deadlock).
**Research flag:** Medium. Large repositories (one public example had 54 branches and 11,858 pull refs), the wiki token type, and whether merge refs are included (see open questions).

### Phase 7: GitHub REST ingest

**Rationale:** Pull requests and issues refer to commits, so they follow Phase 6. The activity endpoint's retention is unknown, so its depth must be captured on the first run.
**Delivers:** Issues (`state=all`, branch on `pull_request`), pull requests (sort by updated and walk to the overlap, since there is no `since`), reviews, review comments and issue comments with `since`, timelines, the activity endpoint (push, force push, branch create and delete, merges), serial requests per token, `X-GitHub-Api-Version` set explicitly, `Link`-header checkpoints, GraphQL only where REST cannot answer, edit history via `userContentEdits` once the diff spike is done, GraphQL errors treated as partial.
**Uses:** aiohttp (thin client; gidgethub considered and not needed), tenacity, the Phase 5 rate gate.
**Addresses:** Pull requests and issues (T5 for GitHub); edit history (D5); activity-based ref times (D4).
**Avoids:** Pitfalls 2 (paging), 4 (GraphQL partial data), 7 (403 vs permission), 24 (API version and deprecation).
**Research flag:** High. Activity retention, `userContentEdits.diff` content, which token type reads activity, wiki, and LFS together (PAT vs GitHub App), and the 250-commit cap on PR commit lists.

### Phase 8: Jira Cloud ingest

**Rationale:** Jira field history exercises the change model and the time rules hardest, so it is the first real source. It proves rebuild-equals-ingest before the other sources depend on it.
**Delivers:** Preflight (identity, profile time zone, visible projects, token expiry); `search/jql` with bounded JQL and token paging, IDs first, then `issue/bulkfetch`; `changelog/bulkfetch` oldest first, paged to the end; comments as observed-only history with provenance; links; worklogs via `worklog/updated` and `deleted`; attachment metadata; archived project handling; JQL bounds in profile zone or epoch milliseconds; the Jira census for deletions; a rebuild-equals-ingest proof.
**Uses:** aiohttp, msgspec, the shared Phase 5 run control. Scoped tokens use `api.atlassian.com/ex/jira/{cloudId}`, configured.
**Addresses:** Issues with history, comments, and links (PROJECT.md); D3 for Jira; T5 and T7 for Jira.
**Avoids:** Pitfalls 1 (dead credential), 2 (paging), 3 (time zone), 4 (search truncation), 5 (moves, archive, deletions), 24 (bulkfetch shape).
**Research flag:** High. Whether `search/jql` returns `200` empty for a bad token; whether comment edits or deletes move `updated`; bulkfetch timestamp format; changelog long-text fidelity; expanded changelog caps; embedded comment completeness. Run the spike before planning this phase.

### Phase 9: Redaction and rebuild

**Rationale:** The owner wants redaction built in and not an afterthought. An organization's history will contain secrets, so redaction must exist before any organization-scale backfill runs against a real site. This is the gate for Phase 10's soak.
**Delivers:** Select (by identity, or by literal or keyed-pattern across all content); dry run listing every hit across raw, changes, derived state, and Git; rewrite of affected segments to new names; a `redaction` commit with `replaces` and suppression entries; a `redacted` record with a new `seq`; keyed suppression fingerprints; Git handling (drop the mirror and exclude the ref where a commit or tree was removed, since that was not tested); `rebuild` command that regenerates `changes/v<N>/` from raw; statement in the README of what redaction cannot reach (backups, snapshots, consumer copies).
**Addresses:** Redaction (T9, D6); rebuild (T14).
**Avoids:** Pitfalls 20 (redaction and re-ingest), 8 (suppression).
**Research flag:** High. Removing a commit or tree object from a bare repository was not tested, and it probably breaks history walks. Marker tests across the full store are required.

### Phase 10: Confluence ingest, coverage, and scale soak

**Rationale:** Confluence has the riskiest unverified claim (old version bodies). Putting it last lets the shared Atlassian package be extracted from Jira and lets the coverage report and scale measurement cover all three sources.
**Delivers:** `kwatz-atlassian` shared package (auth, paging, `X-Seraph-LoginReason` handling, ADF to plain text, rate headers); pages with versions (`/pages/{id}/versions?body-format`), blog posts, footer and inline comments on their own cursor, attachment metadata, trashed and deleted states, labels and spaces as observed-only metadata; CQL only through v1 where needed; coverage manifest (D1) from census and window records; full-backfill soak; file-count and ripgrep timing measurements to settle segment thresholds and compaction.
**Addresses:** Confluence pages with versions (PROJECT.md); D1 coverage; D8 dry run.
**Avoids:** Pitfalls 1, 2, 5 (page moves and trash), 16 (XHTML entities in search), 24 (v1 retirement).
**Research flag:** High. Old version bodies may be missing from v2 (a community report, LOW; the spec says `body-format` is accepted, HIGH); version paging past 50; whether a move or restriction change moves version or `lastmodified`; which v1 endpoints still answer; CQL time zone.

### Milestone 2: Access (read side), sketch only

Not broken down. Dependency order from the research: source-time index projection with its own persisted cursor; time-sliced and item queries (counts and byte sizes without content); replay cursors over observation order; HTTP read routes; MCP tools with their own limits and descriptions, mounted in the server with the lifespan entered explicitly; completeness statement in query results; rewrite detection and de-duplication (same tree, same patch-id, combined-range patch-id for squash; the data is kept in milestone 1); Data Center adapters present and marked untested. The retrieval SQLite package is a candidate projection.

### Phase Ordering Rationale

- **Format before sources.** Phases 2 to 3 fix the journal and the port contracts, because a format change after a backfill means redoing it.
- **Server before any upstream.** Phase 4 makes the single writer and the CLI path real first, so no second write path grows.
- **Run control once, before the sources.** Phase 5 keeps rate limits, scheduling, and gap recording out of the three ingesters.
- **Git before GitHub REST.** Pull requests refer to commits. Order between Jira and Git was resolved toward Jira first (see conflicts).
- **Redaction before any organization-scale backfill.** Phase 9 is the gate. Phases 6 to 8 run only against bounded test scopes until it is done.
- **Confluence last among sources.** It has the most unverified upstream behavior and the largest number of entity types.

### Research Flags

Phases likely needing deeper research during planning (`/gsd-plan-phase --research-phase <N>`):
- **Phase 3 (journal):** fsync and hard-link behavior on Docker named volumes and bind mounts; crash-injection harness design.
- **Phase 6 (Git):** large repositories; wiki token behavior; merge refs; `git` commit and tree removal.
- **Phase 7 (GitHub):** activity retention; `userContentEdits.diff` content; token type; PR commit caps.
- **Phase 8 (Jira):** the Jira spikes listed below, all of which gate this phase.
- **Phase 9 (redaction):** Git object removal and pack handling.
- **Phase 10 (Confluence):** old version bodies; version paging; move and restriction behavior; v1 endpoint survival.

Phases with standard patterns (skip research-phase):
- **Phase 1:** uv workspace, Docker build, LFS sequence (tested by STACK).
- **Phase 2:** domain and port design, given the decisions listed below.
- **Phase 4:** FastAPI and Uvicorn skeleton; `flock`.
- **Phase 5:** asyncio task groups, tenacity, and documented rate-limit headers.

## Conflicts Between Researchers

> **Superseded after research, 2026-12-22.** The project owner decided the MCP door is a thin internal implementation,
> with no FastAPI-MCP and no official MCP SDK (`knowledge/decisions/2026-12-22-mcp-server.md`). Where this summary or
> `STACK.md` recommends the official `mcp` SDK, or leaves `httpx2` open (conflict 15, open question 15), that decision
> applies instead.

Each resolution below states the side taken and the reason. Items 1 to 4 are the conflicts flagged in the research brief; items 5 to 15 were found on reading the four reports together.

| # | Topic | Sides | Resolution and reason |
|---|-------|-------|-----------------------|
| 1 | Raw payload form | ARCHITECTURE: each item re-serialized as one line of JSON. STACK and PITFALLS: keep bytes as received (`msgspec.Raw`). | **Took STACK and PITFALLS.** Re-serialization was tested to lose integer precision and duplicate keys. PROJECT.md asks for the raw payload "as received". ARCHITECTURE itself lists this as an open question for the owner. Owner confirmation needed. |
| 2 | Compression and segment shape | ARCHITECTURE: uncompressed segments in milestone 1, a `codec` field for later, no active segment. STACK: plain `.jsonl` active segment, `.jsonl.zst` sealed segments. | **Took ARCHITECTURE for milestone 1, with STACK's `codec` field.** Immutable batch segments have no active segment, so STACK's split does not arise. Plain JSONL keeps ripgrep working without the `zstd` binary (`rg -z` needs it and says nothing when it is missing). Compression of sealed raw segments is deferred to Phase 10's measurements. |
| 3 | When a commit reached a branch | PROJECT.md: Git does not record it. FEATURES, STACK, PITFALLS: GitHub's activity endpoint does, depth undocumented. | **Took the three reports.** The statement is true of Git and not of GitHub. Capture the activity endpoint from first ingest. PROJECT.md wording needs amending. |
| 4 | Time zone handling | PROJECT.md leans toward dropping the named-zone requirement. ARCHITECTURE: `ZonedDateTime` in UTC already meets the recorded decision. | **Took ARCHITECTURE for the type, PROJECT.md for the direction.** Normalize stored values to UTC and keep `ZonedDateTime` with RFC 9557. The source's zone stays in the raw bytes. A configured zone is used only for values with no offset, marked inferred. Dropping the named-zone type goes further than needed. Owner decision. |
| 5 | Git fetch mechanics | STACK: `git clone --mirror` with a negative refspec `^refs/kwatz/*`. ARCHITECTURE and PITFALLS: a bare repository with explicit refspecs, no `--mirror`. | **Took ARCHITECTURE and PITFALLS.** Explicit refspecs keep Kwatz's namespace out of the fetch entirely. The negative refspec works in STACK's test, but it leaves the default refspec in place. |
| 6 | Atomic publication primitive | STACK: `os.replace` for atomic publication. ARCHITECTURE: `os.link`, because `os.rename` replaces silently. | **Took ARCHITECTURE.** Overwrite-by-default is exactly what the no-overwrite decision forbids. `os.replace` is not used in the journal. |
| 7 | Source order | PITFALLS mapping has GitHub ingest first (P4). ARCHITECTURE has Jira first, Git, then GitHub REST. | **Took ARCHITECTURE.** Jira's field history stresses the time rules and the change model hardest. Git is required before GitHub REST because pull requests refer to commits. The GitHub-first assumption in PITFALLS is noted, not adopted. |
| 8 | Confluence version identity | FEATURES: version numbers are not stable (deleting a version renumbers later ones). ARCHITECTURE: identity is page id plus version number. | **Took FEATURES.** Identity is page id plus content hash, with the version number kept as an attribute. |
| 9 | Suppression fingerprint | ARCHITECTURE: plain content hash of the redacted observation. PITFALLS: keyed hash, since a plain hash of a short secret can be guessed. | **Took PITFALLS.** A keyed hash, with the key held in the store's secret configuration. Owner must accept key handling. |
| 10 | Confluence old version bodies | FEATURES: `body-format` is accepted on the versions endpoint (HIGH, from the spec). ARCHITECTURE: a community report says v2 does not return old bodies (LOW). | **Took the spec as the baseline and kept the report as a spike.** It could block Phase 10's scope; see the spikes. |
| 11 | Jira comment history | FEATURES: comment bodies are current-state only (HIGH). PITFALLS: comment history is absent from the changelog (LOW, recall). PROJECT.md asks for comments. | **Comments are observed-only history**, marked with provenance (D2). Not a conflict once provenance exists. |
| 12 | Pull request refs in the Git mirror | ARCHITECTURE: `refs/pull/*:refs/pull/*`. PITFALLS: pull request heads only, excluding `refs/pull/*/merge` (LOW, recall). | **Took PITFALLS for now, pending a spike.** Merge refs regenerate and would grow without bound if pinned. |
| 13 | Rewritten default branch | Owner raised separate logs keyed by base commit as an option. ARCHITECTURE: one journal, a `ref_moved` record with `forced`, `merge_base`, and an `epoch` counter. | **Took ARCHITECTURE, pending owner decision.** A squash or rebase usually keeps the root commit, so a base-commit key would not separate the histories. Nothing is discarded, so equivalence can be computed in milestone 2. |
| 14 | Dedup state store | STACK: flat files; SQLite as a later backend, first used by milestone 2. ARCHITECTURE: SQLite under `derived/` in milestone 1, rebuildable. | **Open.** ARCHITECTURE's use is disposable and uses the standard library's `sqlite3`, so it adds no package. STACK's position is about the store of truth, which is not affected. Owner decision. |
| 15 | HTTP client and the MCP SDK | PROJECT.md: httpx out of consideration. STACK: `mcp` 2.4 depends on `httpx2`, and Starlette's `TestClient` asks for it. | **Open for milestone 2.** Recommended reading: no project code imports `httpx` or `httpx2`, and the transitive dependency is accepted. Owner must confirm, or the MCP surface must be hand-rolled. |

**Conflicts with recorded decisions** (each needs a new record or an amendment, not a silent workaround):
- **Persistence (adopted), run-identifier rule:** "a run never overwrites an earlier one" conflicts with redaction deleting earlier files. The redaction record should state that deliberate redaction is the one removal, and that nothing is changed in place.
- **Persistence (adopted), one repository port per aggregate and mapper per aggregate:** the journal is not a set of mutable rows. Recommended reading: the aggregate is the batch, the journal port has `stage` and no `save`, and reads go through a separate streaming `JournalReader`. That departs from "use cases reach persistence only through a unit of work" and needs saying.
- **Persistence (adopted), identifiers:** UUIDv7 for observations and runs stays. Change records use a natural `change_key`, because a rebuild must reproduce identity.
- **Lifecycle (adopted), unit-of-work scope and configuration:** `RunSync` takes a unit-of-work factory, since one run makes many commits. Lists of sources and scopes do not fit environment variables well, so a TOML file for structure with environment variables for secrets needs a record.
- **Container platforms (adopted):** "tests run on both architectures" conflicts with PROJECT.md's accepted arm64 gap. Record the temporary gap as accepted.
- **Project layout (draft):** the three areas (`kwatz-ingest-*`, `kwatz-retrieval-*`, `kwatz-synthesis-*`) omit storage, server, the shared Atlassian code, and the driving adapters. Revise before adopting.
- **Timestamps (adopted):** normalizing to UTC does not require dropping the recorded type (see conflict 4).

## Decisions to Record

Deduplicated across the four reports. For the orchestrator to record under `knowledge/decisions/` (not written here: `knowledge/` is out of scope for this agent). Status is `draft` until the owner agrees. Items marked **owner** need confirmation before the record is accepted.

**Time and data**
1. Timestamps: normalize to UTC; keep `ZonedDateTime` and RFC 9557; configured zone only for offset-less values, marked inferred; order on instants, never strings. Builds on the adopted timestamps record. **owner** (named-zone wording).
2. Raw payloads stored as bytes received; items split with `msgspec.Raw`; no re-serialization on the raw path. **owner** (conflict 1).
3. Two times per record: `source_at` (with `source_at_basis`) and `observed_at`; `observed_at` clamped to never decrease.
4. Earliest-`source_at` rule for wind-back, applied by correcting records, never by overwrite.
5. Journal holds observations; change records are a rebuildable projection with a `schema` version; `seq` is the cursor and is never a timestamp.
6. Identity: UUIDv7 for observations and runs; natural `change_key` for change records; Confluence version identity by page id and content hash, version number as attribute. Amends the persistence identifier rule.
7. JSON is `msgspec` only; no `orjson`, `ujson`, or `pysimdjson`.
8. Provenance (D2) is a field of every record from the first write.
9. Comments are observed-only history (Jira and Confluence) and say so in provenance.

**Journal and storage**
10. Journal layout and commit protocol: immutable segments; commit file is the commit point; checkpoint and window inside the commit; publication by `os.link`; no file is truncated or repaired; readers use only files a commit names.
11. Milestone 1 segments are plain JSONL with a `codec` field in the manifest; sealed-raw compression deferred. **owner** (conflict 2).
12. Segment thresholds are starting guesses (about 1,000 observations or 16 MiB); measured in Phase 10.
13. Dedup state, if adopted, is a disposable SQLite file under `derived/`, rebuilt from the journal. **owner** (conflict 14).
14. Plain-text projection per item version for ripgrep; the store lives outside any Git checkout; document `rg --no-ignore` and `--max-columns`.
15. Named volume is the default store location; a bind mount is an option on Linux hosts; `rg` ships in the image.

**Redaction and deletion**
16. Default is no overwrite; deliberate redaction is the one removal: segment rewrite, `redaction` commit with `replaces`, `redacted` record, keyed suppression fingerprints. Not tombstone-only, not crypto-shredding. **owner** (keyed-fingerprint handling).
17. Deletion semantics: "no longer visible" with cause; "deleted" only on positive evidence; circuit breaker on mass disappearance.
18. Reconciliation (census) is a required mechanism for every source; updated-since queries are never treated as complete.

**Server, configuration, and security**
19. Single writer: server holds `flock` on `LOCK` for its life; one Uvicorn worker; refuses to start without the lock; the CLI is an HTTP client only.
20. Configuration: `pydantic-settings` for environment and secrets; TOML for scopes and sources. Amends the lifecycle record's environment-only rule.
21. Compose publishes `127.0.0.1` only; `Host` and `Origin` allow list on every route; no permissive CORS. Accepted risk: no authentication, local use only.
22. Tokens: secret type that does not print; library exceptions converted at the HTTP wrapper; read-only scoped tokens; `GIT_ASKPASS` and `GIT_TERMINAL_PROMPT=0`; never a token in a remote URL.
23. Ingest coordination: `RunSync` takes a unit-of-work factory; readers yield pages with opaque checkpoints; retries only in the connector factory. Amends the lifecycle record.
24. Logging: stdlib `logging` (recorded holding position).

**HTTP and upstream clients**
25. HTTP client is aiohttp with `trust_env=True` where proxies are needed; no project code imports `httpx` or `httpx2`. **owner** (conflict 15, for milestone 2).
26. Thin hand-written upstream clients; no upstream SDK.
27. Retry through tenacity in one layer only.
28. Upstream APIs pinned by path and version: Jira REST v3 with `search/jql` and changelog `bulkfetch`; Confluence REST v2 with v1 for CQL and audit only; GitHub REST with explicit `X-GitHub-Api-Version`.

**Git**
29. Git is driven through the git CLI; no GitPython, pygit2, or dulwich.
30. Bare repositories with explicit refspecs; no `git clone --mirror`; `gc.pruneExpire=never`; automatic maintenance off. Conflict 5.
31. Ref movements derived from state, not fetch output; keep refs created before a movement is committed.
32. GitHub's activity endpoint is evidence of ref movement and its times; amends the statement in PROJECT.md. **owner** (conflict 3).
33. Rewritten default branch: one journal, `ref_moved` with `forced`, `merge_base`, and `epoch`. **owner** (conflict 13).
34. Equivalence detection (same tree, same patch-id, combined-range patch-id) is milestone 2; the data is kept from milestone 1.
35. Wikis as `<repo>.wiki.git` with four states (absent, empty, mirrored, denied).

**Layout, process, and integration**
36. Workspace layout: `-cloud` source package names; `kwatz-atlassian` shared; storage and server packages join the layout. Revise the draft first.
37. Import contracts enforced by import-linter at the root.
38. Integration control registrations for the journal format, HTTP routes, CLI output, MCP tools (milestone 2), and consumed upstream APIs (CLAUDE.md requires them).
39. arm64 untested in milestone 1 as an accepted gap, recorded. Git LFS needs each clone to install `git-lfs`.
40. Git LFS for `docs/assets/`, with `.gitattributes` committed before the image.

## Open Questions for the Project Owner

Ordered by how soon the answer blocks a phase.

1. **Raw form (Phase 3):** Is per-page bytes-as-received acceptable as "the raw payload as received"? ARCHITECTURE proposed per-item re-serialization, which was tested to lose precision. (conflict 1)
2. **Compression (Phase 3):** Is uncompressed JSONL acceptable for milestone 1 raw segments, with compression deferred? (conflict 2)
3. **Time zone (Phase 2):** Keep `ZonedDateTime` normalized to UTC, or drop the type too? The research recommends keeping it. (conflict 4)
4. **Dedup store (Phase 3):** SQLite under `derived/` in milestone 1, or in-memory from the journal? (conflict 14)
5. **Rewritten branches (Phase 6):** One journal with epochs, or separate logs by base commit? (conflict 13)
6. **Suppression keys (Phase 9):** Is a store-held secret key acceptable for keyed fingerprints? Where does it live?
7. **Pull request merge refs (Phase 6):** Mirror `refs/pull/*/merge` or not? (conflict 12)
8. **GitHub token type (Phase 7):** Personal access token or GitHub App? A GitHub App adds JWT signing, and installation tokens last an hour, which needs a credential callable.
9. **Checkout for ripgrep (Phase 6):** Should ripgrep reach file contents (a checkout of each default branch), or only commit metadata? The current design only exposes commit messages and paths; `git grep` covers content.
10. **Attachments (Phases 8 and 10):** Metadata only, or bytes? Bytes are a large storage and budget cost, and upstream deletion loses them. Where do they go if bytes are wanted?
11. **GitHub discussions (Phase 7):** In or out of milestone 1?
12. **Git LFS content (Phase 6):** Off by default and recorded as a gap, as the research suggests? Confirm.
13. **Confluence blog posts (Phase 10):** In milestone 1, since they use the same endpoints as pages?
14. **Proxies (Phase 1):** Does the environment need an `https://` proxy or SOCKS? aiohttp supports plain HTTP proxies and CONNECT tunnels only. If SOCKS is needed, that is a spike.
15. **HTTP client and MCP (milestone 2):** Accept `httpx2` as a transitive dependency of `mcp` 2.x, or hand-roll the MCP surface? (conflict 15)
16. **Scoped Atlassian tokens:** Does the organization use them? They change the base URL to `api.atlassian.com/ex/...` and need a configured cloud ID.
17. **Ingest identity:** Which account reads each site? Its permissions decide what is visible, and the answer must be recorded per run.
18. **Image extension:** The LFS image is a JPEG named `.png`. Rename it when it moves to `docs/assets/`? The owner's answer was that `docs/assets` as-is is fine for now; the extension is still open.
19. **Store location:** Which host OSes run the server? Docker Desktop on macOS behaves differently for bind mounts, locks, and fsync (not tested).
20. **Rewrite equivalence (milestone 2):** Confirm that patch-id detection of squashes must use the combined range, as the test showed individual patch-ids did not match.

## Spikes to Run Against Real Sites

Run before the phase that depends on each. Use read-only credentials. Record the results as decisions or as known gaps.

**Before Phase 6 (Git and GitHub):**
- Which token type clones the code and wiki, fetches LFS, and reads the activity endpoint?
- How far back does the activity endpoint reach on the organization's repositories? (Observed floor on old public repositories: 2023-03-07; retention undocumented.)
- After a force push, do the replaced commits remain fetchable by id? Does `git gc` keep them under the pin?
- Do pull request merge refs regenerate on each fetch, and how large do they grow?
- How big is the initial mirror of a large repository (pull refs included)?

**Before Phase 7 (GitHub REST):**
- What does `userContentEdits.diff` contain: the full prior text or a summary? (LOW, per FEATURES.)
- Do the REST `since` listings miss deleted comments and cross-references? Do cross-references move `updated_at`? (MEDIUM.)
- Rate-limit behavior under serial requests with conditional `If-None-Match` requests.

**Before Phase 8 (Jira):**
- Does `search/jql` answer `200` with an empty list for a missing or expired token? Check the `X-Seraph-LoginReason` header.
- Do comment edits, comment deletes, links, and worklog changes move `updated`? This decides whether comment edits are visible at all.
- What timestamp format does `changelog/bulkfetch` return: ISO text or epoch milliseconds?
- Does `changelog/bulkfetch` return long-text description diffs completely, and in what markup?
- Does `expand=changelog` on search cap at 40 or 100 entries on this site?
- Are embedded comments complete on the issue, or must the comment endpoint be paged?
- Do JQL date bounds use the profile zone on this site? Test with an account far from UTC.
- Are archived projects excluded from the account's search?

**Before Phase 10 (Confluence):**
- Does `/pages/{id}/versions?body-format=...` return bodies for old versions on this site?
- Does paging past 50 versions break, as one report says?
- Does a page move, a comment, or a restriction change move the version number or `lastmodified`?
- Which v1 endpoints still answer, and does CQL use the profile zone?
- How do live docs, whiteboards, and databases behave in version listings? (LOW, not checked.)
- Does an attachment's old version download, after the attachment is replaced?

**Before Phase 4 (Docker volume) and Phase 3 (journal):**
- Does `flock` hold across the named volume and the bind mount on each target host? Does `os.link` behave on each?
- What is fsync cost per batch on the target volume? (Measured locally on tmpfs only.)
- Does `rg` inside the container find the store through the named volume?

**Before Phase 1 (proxy):**
- Is an HTTPS proxy in the environment? Does `trust_env=True` read it correctly for each upstream?

## Gaps to Address

- **No real-site testing yet.** All Atlassian behaviors come from specs, documentation, and community reports. The spikes above gate the phases that depend on them.
- **Confluence old version bodies** (Phase 10) may block "pages with their versions". Treated as the highest upstream risk.
- **Retention of GitHub's activity endpoint** is undocumented. Its depth decides how much of past ref history is recoverable. Capture from first ingest; record the observed floor.
- **Long-text fidelity in Jira changelog and the GitHub edit diff** decide how good edit history is. Both are LOW confidence.
- **Log library, secret key handling, and suppression keys** are decisions, not research gaps. They need owner answers before Phase 9.
- **Skills teach httpx.** `python-resilience` teaches an httpx retry predicate, which is wrong for aiohttp. This is already in `TODO.md`. Do not copy it into the code. Skill refinement is a separate sync run; this agent did not change skills.
- **Version targets** have no rows in `knowledge/standards/version-targets.md`. Skills may not pin these libraries until rows exist. The installed prek is 0.5.3, and the target is 0.6.
- **Milestone 2 has no phases.** It needs its own research pass after milestone 1's journal exists, since the source-time index and replay depend on real data.
- **Redaction outside Kwatz's reach** (backups, filesystem snapshots, object-store version history, consumers' copies) must be stated in the README. It cannot be engineered away.
- **Object storage later** keeps segments immutable and every key a `PurePosixPath`; the lock and the SQLite state need other answers, and bare repositories do not map. Not evaluated in depth.

## Sources

Research files (this directory):
- `STACK.md`: library versions from PyPI on 2026-12-22; Context7 for aiohttp, msgspec, orjson, aiofiles, anyio, mcp, APScheduler, git, githubkit, gidgethub, atlassian-python-api, FastAPI, pydantic-settings, prek, tenacity, cyclopts, typer, click, pallets; local tests on Python 3.14.4 and git 2.56.1.
- `FEATURES.md`: Atlassian Jira Platform v3 and Software REST specs; Confluence v2 and v1 specs; GitHub GraphQL public schema and REST documentation; comparable tools (Airbyte, Fivetran, DevLake, Meltano, python-github-backup, ghorg, Software Heritage, XTDB).
- `ARCHITECTURE.md`: Delta and Iceberg protocol documents, Kafka log implementation, Airbyte protocol, Maildir, S3 conditional writes, fsync(2), flock(2), bitemporal modeling, crypto-shredding, ripgrep guide, Git documentation, MCP Python SDK ASGI docs, uv workspaces, import-linter, Whenever; local tests on git 2.56.1.
- `PITFALLS.md`: Atlassian rate-limiting, search-and-reconcile, CQL, and changelog documentation; GitHub rate-limit, GraphQL, activity, and wiki documentation; Git clone, fetch, and gc documentation; Docker port publishing; MCP streamable HTTP transport; Python asyncio docs; local reproductions (mirror prune, orjson numbers, Whenever offsets, aiohttp exception repr, msgspec raw slicing, git-lfs hooks).

Primary URLs for the key facts:
- https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json and https://developer.atlassian.com/cloud/jira/platform/rate-limiting/
- https://dac-static.atlassian.com/cloud/confluence/openapi-v2.v3.json and https://developer.atlassian.com/cloud/confluence/rate-limiting/
- https://developer.atlassian.com/cloud/jira/platform/search-and-reconcile/
- https://docs.github.com/en/rest/repos/repos#list-repository-activities and https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- https://docs.python.org/3.14/library/compression.zstd.html
- https://git-scm.com/docs/git-fetch and https://git-scm.com/docs/git-gc
- https://docs.docker.com/engine/network/port-publishing/

Confidence of these sources: vendor specs and documentation HIGH; community reports and third-party tools LOW to MEDIUM (see each research file's tags).

---
*Research completed: 2026-12-22*
*Ready for roadmap: yes, with owner answers to open questions 1 to 6 needed before Phases 2, 3, 6, and 9 are planned*

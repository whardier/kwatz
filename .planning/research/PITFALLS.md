# Pitfalls Research

**Domain:** Local, time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub (Python, async, flat-file journal,
always-on server in Docker, organization scale)
**Researched:** 2026-12-22
**Confidence:** MEDIUM overall. Upstream limits and API shapes are solid; several Jira and Confluence behaviors rest on
community reports and need a spike against a real site.

## How to read this

Phases, in the milestone 1 order this file assumes:

| ID | Phase |
|----|-------|
| P1 | Workspace and core |
| P2 | Journal and change model |
| P3 | Server and single writer |
| P4 | GitHub ingest |
| P5 | Jira ingest |
| P6 | Confluence ingest |
| P7 | Scheduling and keep-current |
| P8 | CLI and docs |

Confidence per pitfall:

- **HIGH:** vendor documentation or published API spec, or reproduced locally during this research.
- **MEDIUM:** documentation plus my own inference, or several independent community reports.
- **LOW:** one community report, or my inference or recall only. Verify before building on it.

**Three things that change the roadmap, not just the code:**

1. Cursor, deletion, and coverage handling belong in P2's port contracts and in each ingest phase. P7 only schedules
   them. Leaving "keep current" correctness to P7 means three ingesters get rewritten.
2. Redaction, the searchable text form, and the no-token-in-payload rules are journal format decisions (P2). They
   cannot be added after a backfill that takes days.
3. The single-writer rule forces the CLI through the server from P3 on. A CLI left until P8 will grow a second write
   path in the meantime.

---

## Critical Pitfalls

### Pitfall 1: A dead or under-privileged credential reads as "there is nothing there"

**What goes wrong:**
Jira Cloud search can be called anonymously. With a missing, expired, or invalid token it can answer `200 OK` with an
empty issue list instead of `401`. Projects report the only signal is the `X-Seraph-LoginReason:
AUTHENTICATED_FAILED` header. An incremental run records "no changes" and advances its watermark; a reconciliation
sweep records that every issue was deleted. GitHub has the sibling problem: a resource the token cannot see returns
`404`, the same as one that does not exist.

**Why it happens:**
Developers treat HTTP status as the authentication result. API tokens now expire (Atlassian caps them at about a
year), so this will happen to every long-running install.

**How to avoid:**
- Before every run, call an identity endpoint (`GET /rest/api/3/myself` for Jira, the equivalent for Confluence and
  GitHub) and abort the run if it fails. Repeat it mid-run on a timer and before any run that may record removals.
- Treat `X-Seraph-LoginReason` other than OK as a hard failure in the shared Atlassian client.
- Never advance a watermark from a run that returned zero items without a passing identity check after it.
- Record the identity and its visible projects, spaces, and repositories per run. A shrink is an alert.

**Warning signs:** A run that is suddenly fast and empty. Item counts per project drop to zero. All sources of one
Atlassian site go quiet on the same day.

**Phase to address:** P2 (run outcome type that separates "empty" from "could not see"), P5, P6.

**Confidence:** HIGH for anonymous `200` (Atlassian support article, written about the older `/search`); MEDIUM that
`/search/jql` behaves the same (community reports).

---

### Pitfall 2: The watermark skips items because the result set moves while it is paged

**What goes wrong:**
Paging by page number over `sort=updated` ascending, an item updated mid-run jumps to the end, everything behind it
shifts up one, and the first item of the next page is never returned. If the next watermark is the largest `updated`
seen, that item is below it forever. Equal timestamps at a page boundary (bulk edits) and `>` instead of `>=` lose
items the same way.

**Why it happens:**
The connector treats a live query as a stable list. Small test projects never have concurrent edits.

**How to avoid:**
- Backfill in an order that cannot change: by immutable id or creation time, not by `updated`.
- Incremental: page by keyset where the API allows it (restart from the last seen `updated`, `>=`, and de-duplicate),
  or repeat the window until a pass returns nothing new.
- Handle more items sharing one timestamp than fit in a page: within that instant, page by id.
- Next watermark = run start time as the source reports it (response `Date` header), minus an overlap. Never the
  local clock, never `max(updated)`. Make the overlap a setting; Airbyte's Jira connector exposes a lookback window
  for this.
- Make de-duplication (Pitfall 8) work first, so a generous overlap is free.

**Warning signs:** A full re-enumeration finds items the journal lacks. Failures cluster around bulk edits.

**Phase to address:** P2 (cursor contract), P4, P5, P6.

**Confidence:** MEDIUM (standard offset-pagination behavior, inference; overlap practice seen across connectors).

---

### Pitfall 3: JQL and CQL dates are read in the account's time zone, to the minute

**What goes wrong:**
The cursor is kept in UTC and written into the query as `updated >= "2026-12-22 18:00"`. JQL and CQL dates carry no
zone and are interpreted in the time zone of the querying account's profile (Confluence documents "your configured
time zone"). For an account west of UTC the window starts hours late and those changes are never fetched. Airbyte's
Jira source had this bug.

**Why it happens:**
API responses carry offsets, so the query language is assumed to as well. It does not. The owner's configured
Kwatz time zone is a different thing from the Atlassian profile time zone and must not be substituted for it.

**How to avoid:**
- Read the profile time zone from the identity endpoint each run and format query bounds in it, or use relative
  bounds (`updated >= "-90m"`), which are measured from the server's now.
- Truncate lower bounds down to the minute and use `>=`.
- Overlap by at least the DST step (one hour) if converting to local wall time.
- Test with a fake that interprets bounds in a zone far from UTC in both directions.

**Warning signs:** Changes appear only on the following day's run, or never, and only from some accounts' machines.

**Phase to address:** P5, P6 (P1 for the zone-handling type).

**Confidence:** HIGH.

---

### Pitfall 4: Search results are treated as current and complete records

**What goes wrong:**
- Jira's search index is eventually consistent; changes can take minutes to appear after bulk operations.
- `expand=changelog` on search returns at most 40 entries per issue (JRACLOUD-96459, open). Older Atlassian material
  says 100. Either way the history is silently cut.
- Comments are paged separately, and comment edits and deletions are not field history. A comment list embedded in an
  issue is a partial page.
- `/search/jql` returns only `id` unless `fields` is given, has no `total` or `startAt`, omits `nextPageToken` on the
  last page, and tokens expire after 7 days.

**Why it happens:**
One call that returns issues with "expand everything" looks like it did the job.

**How to avoid:**
- Two stages: enumerate ids and `updated` with search (cheap, up to 5000 per page for ids only), then fetch details
  by id.
- History from `POST /rest/api/3/changelog/bulkfetch` (up to 1000 issues, paged, oldest first) or
  `GET /issue/{id}/changelog`. Never from search expansion. Page to the end.
- Fetch comments from the comment endpoint and compare ids and `updated` against what the journal holds.
- Use `reconcileIssues` (50 ids at most) only for known recent ids; it does not make the whole result consistent.
- Do not persist a `nextPageToken` as the only resume point.
- Parse history timestamps as either ISO text or epoch milliseconds; one project reports bulkfetch returns the latter.

**Warning signs:** Issues with exactly 40 or 100 history entries. Status history that does not start at creation.
A "synced" flag on issues with zero history rows.

**Phase to address:** P5.

**Confidence:** HIGH (spec and Atlassian ticket) except: comment history absent from the changelog is LOW (my recall,
not checked); epoch milliseconds is LOW.

---

### Pitfall 5: Deletions, moves, archiving, and permission loss are invisible to an `updated` cursor

**What goes wrong:**
Nothing that vanished ever matches `updated >= x`. The mirror keeps it as live forever (reported against Apache
DevLake for deleted Jira issues). The opposite mistake is as bad: recording "deleted" when the account merely lost
permission.

- Jira: a moved issue gets a new key; fetching the old key returns the issue under the new key with no redirect.
  Archived projects are excluded from search unless `includeArchivedProjects=true`. There is a deleted-ids endpoint
  for worklogs, not for issues.
- Confluence: page listing defaults to `current` and `archived`; `trashed` and `deleted` must be asked for; purged
  pages simply disappear. A page move may not change anything a date query sees (not established).
- GitHub: a transferred issue answers `301`, a deleted one `410`, an inaccessible one `404`. Deleted comments are
  absent from `since` listings. Repositories get renamed and transferred.

**How to avoid:**
- Identity is the source's immutable numeric or node id. Keys, titles, paths, and `owner/name` are attributes with a
  history. Never use them as file or directory names.
- Schedule a reconciliation sweep that enumerates all ids in scope and diffs against the journal. Without webhooks
  (no inbound access) this is the only detector.
- Record what was observed: `no_longer_visible` with the response code, not `deleted`. Upgrade to deleted only on
  positive evidence such as `410`.
- Circuit breaker: if more than a small share of a scope disappears at once, write nothing, alert, and require
  confirmation.
- Make "reappeared" a normal transition.

**Warning signs:** Journal count of live items exceeds the source's approximate count and only grows. Two records for
one issue under different keys.

**Phase to address:** P2 (visibility states and identity), P5, P6, P4; P7 schedules the sweep.

**Confidence:** HIGH for the API facts; MEDIUM for the prevention design.

---

### Pitfall 6: Completeness is claimed but never defined or recorded

**What goes wrong:**
The core value is provable completeness, but the store only holds what arrived. There is no record of which windows
were queried, what was skipped, or what was never in scope. Silent truncation and skipping are common:

- GitHub returns at most 250 commits per pull request and 3000 files; GraphQL returns partial data with an error.
- Connectors that log and skip `400`, `403`, or `404` report success.
- The stated requirements do not name Confluence comments, blog posts (a separate endpoint), or attachments, Jira
  attachments or worklogs, or GitHub releases, discussions, or PR review threads. Each is a question to answer, not
  an omission to discover later.

**How to avoid:**
- Write an inventory per source: every entity type, marked mirrored, excluded (with reason), or not yet.
- Journal a run manifest: scope, query bounds, page count, item count, skips with reasons, caps hit, outcome.
  Outcome is complete, partial, or failed. Only complete advances a watermark.
- Any hard cap reached becomes a recorded gap or a fallback path (list commits from Git for large PRs).
- Add a `verify` operation that compares ids and counts against the source.

**Warning signs:** No way to answer "was project X complete as of last Tuesday?" A PR with exactly 250 commits.

**Phase to address:** P2 (manifest in the journal format), every ingest phase, P8 (`verify` command).

**Confidence:** HIGH for caps; MEDIUM for the rest.

---

### Pitfall 7: One generic retry loop for three different rate limit systems

**What goes wrong:**
Backoff keyed on `429` alone misses GitHub's `403`, and GraphQL's `200` with an error body. Retrying through a limit
extends it; GitHub warns of banning the integration.

| Upstream | How it is signaled and shaped |
|----------|-------------------------------|
| GitHub REST | `403` or `429`. Primary: `x-ratelimit-remaining: 0`, wait for `x-ratelimit-reset` (5,000/hour for a user token, shared with that user's other tools). Secondary: `retry-after` if present, else at least 60 s then exponential; 100 concurrent; 900 points/minute; CPU time limits |
| GitHub GraphQL | Primary limit: HTTP `200` with error. Secondary: `200` or `403`. 10 s timeout gives `502`/`504` and costs extra points. Resource limit gives partial data |
| Jira and Confluence Cloud | `429` with `Retry-After`, `RateLimit-Reason`, `X-RateLimit-*`. Points-per-hour quotas (enforced since 2026-03-02; 65,000/hour default shared pool) apply to Forge, Connect, and OAuth 2.0 apps. **API token traffic is excluded** and stays on burst limits |

**How to avoid:**
- One limiter per provider credential in the server, shared by backfill and incremental work; each provider library
  classifies responses into wait, retry, or fail.
- A quota limit pauses the whole provider; a burst or per-endpoint limit slows only that endpoint.
- Send GitHub requests serially or nearly so, as GitHub advises. Use `ETag` conditional requests: an authorized `304`
  does not count against the primary limit.
- Use an Atlassian API token, and record that choice. Moving to OAuth later changes the throughput model.
- Persist "not before" times so a restart does not hammer a limited API.

**Warning signs:** Bursts of `403` treated as permission errors and skipped. Backfill rate far below the budget, or
repeated limit hits within one window.

**Phase to address:** P1 or P3 (limiter port), P4, P5, P6.

**Confidence:** HIGH.

---

### Pitfall 8: The checkpoint and the data disagree, and replays duplicate events

**What goes wrong:**
A checkpoint saved before the data is durable loses items on a crash. Saved after, without idempotency, it
duplicates them. Domain ids are UUIDv7 (adopted persistence decision), which are new every time, so backfill and
incremental runs record the same change twice under different ids.

**How to avoid:**
- Every change has a deterministic natural key from source facts: source instance, immutable item id, change kind,
  source change id (changelog id, version number, comment id plus `updated`, commit SHA, ref plus old and new SHA).
  Where the source has no change id, use a hash of canonical content.
- Keep the UUIDv7 as record id; de-duplicate on the natural key.
- Hashes must exclude volatile fields (expanding URLs, signed links, avatar URLs, rate fields), or every poll looks
  like a change.
- The checkpoint is part of the same commit as the records it covers, or is derived from the journal.
- Test by killing the process at every write step and re-running; the journal must converge.

**Warning signs:** Re-running a finished backfill adds records. Journal growth with no upstream activity.

**Phase to address:** P2.

**Confidence:** HIGH (design consequence of the adopted decisions).

---

### Pitfall 9: A backfill that only works if nothing goes wrong

**What goes wrong:**
An organization backfill runs for days. As an illustration, 100,000 pull requests and issues at an assumed 4 calls
each is 400,000 calls, or 80 hours at 5,000 per hour. During that time tokens expire (GitHub App installation tokens
last an hour), laptops sleep, containers restart, and one malformed item raises. A single task group cancels all
sibling work on the first error.

**How to avoid:**
- Small durable work units (one issue, one PR, one page), each committed on its own.
- A dead-letter list for items that fail repeatedly; the run finishes as partial and reports them.
- Separate failure classes: retry, skip and record, stop the provider (authentication), stop everything (disk full).
- Refresh credentials through a callable, not a value captured at start.
- Check free space and inodes before and during a run; stop cleanly when low.
- Run incremental ingest alongside backfill from the start, or the mirror is days stale when the backfill ends.
- Report progress and an estimated finish.

**Warning signs:** Restarting repeats hours of calls. One bad item aborts a run.

**Phase to address:** P2, P3, then each ingest phase.

**Confidence:** HIGH for the mechanics; the call estimate is an assumption.

---

### Pitfall 10: Updating the Git mirror destroys the history the mirror exists to keep

**What goes wrong:**
After a force push or branch deletion, a fetch moves or removes the ref. Bare repositories keep no reflog by default,
and `gc` (which can run automatically after a fetch) prunes unreachable objects after two weeks. Journal records then
point at commits that no longer exist.

A sharper trap, **reproduced during this research**: in a `git clone --mirror`, whose refspec is `+refs/*:refs/*`,
`git remote update --prune` also deletes refs that Kwatz created itself (`refs/kwatz/...` disappeared).

**How to avoid:**
- Do not use `--mirror` defaults. Use `git init --bare` with explicit refspecs for `refs/heads/*`, `refs/tags/*`, and
  `refs/pull/*/head`, so pruning cannot touch Kwatz's namespace.
- Before or atomically with every ref change, pin the old tip under `refs/kwatz/...` and journal ref, old SHA, new
  SHA, and observed time.
- Set `gc.pruneExpire=never`, fetch with `--no-auto-maintenance`, and run maintenance only from the single writer.
- Detect rewrites by ancestry (`merge-base --is-ancestor old new`), and a recreated default branch by the absence of
  a merge base. Record it as its own event.
- Leave out `refs/pull/*/merge`: GitHub regenerates these test merges, so pinning them grows without bound (LOW, my
  recall).
- Use the repository activity endpoint (`GET /repos/{o}/{r}/activity`): it lists pushes, force pushes, branch
  creation and deletion with before and after SHAs, timestamp, and actor. This recovers part of the "when did a
  commit arrive on a branch" history that the project context says Git cannot. Retention is not documented; capture
  it at first ingest.

**Warning signs:** `bad object` when resolving a journaled SHA. Object count falls after a fetch.

**Phase to address:** P4.

**Confidence:** HIGH (Git documentation and local reproduction; GitHub endpoint documentation).

---

### Pitfall 11: A clone is assumed to hold everything in the repository

**What goes wrong:**
- LFS objects are not in the Git history; only pointer files are. They need `git lfs fetch --all`, and only objects
  reachable from refs are found.
- **LFS downloads are billed to the repository owner** (10 GiB a month free, 250 GiB on Team and Enterprise). A
  backfill can exhaust it and disable LFS for the whole organization until next month.
- The wiki is a separate repository (`<repo>.wiki.git`) that exists only after a first page is created; `has_wiki`
  does not mean there is one. Token types that work for the code may not work for the wiki.
- `--depth` and `--filter` clones are not mirrors; a partial clone fetches missing blobs on demand, so it fails
  offline and after upstream removal.
- Submodules are separate repositories.
- On a case-insensitive filesystem (a macOS bind mount), branches differing only in case collide as ref files.
- A failed clone of a very large repository starts again from zero.

**How to avoid:**
- Full clones only. Fetch refs in stages for very large repositories so progress survives a failure.
- Make LFS an explicit per-repository setting with a size estimate and a budget, off until chosen; record skipped
  objects as gaps.
- Treat the wiki as its own source item with states: absent, empty, mirrored, access denied.
- Keep repositories on a Linux filesystem (named volume), or use the reftable ref format (LOW, my recall).

**Warning signs:** Files of about 130 bytes where binaries should be. LFS billing alerts. Wiki `404` logged and
ignored. A ref that changes on every fetch.

**Phase to address:** P4.

**Confidence:** HIGH for LFS, billing, wiki basics, shallow and partial clone; MEDIUM for wiki token behavior.

---

### Pitfall 12: A crash leaves a torn or half-published journal

**What goes wrong:**
Appends are not atomic; a kill mid-write leaves half a line. Write-then-rename without `fsync` of the file and then
its directory can survive as an empty or missing file. The adopted persistence decision says a failed commit cleans up
what it created, but a killed process cleans up nothing.

**How to avoid:**
- Publish through a commit marker: write data, `fsync`, then atomically record the committed segment length (or a
  manifest), then `fsync` the directory. Readers ignore anything beyond the marker.
- On startup, the writer truncates or quarantines the uncommitted tail before accepting work.
- Length or checksum per record so damage is detected, not parsed.
- Treat an `fsync` error as fatal; do not retry and continue.
- Group commit: one `fsync` per batch, not per record.
- Define the port so the same publish step maps to object storage, which has no append and no rename.
- Run a crash test that kills the writer at each step.

**Warning signs:** JSON decode error on the last line of a file. Zero-length files. Checkpoint ahead of the journal.

**Phase to address:** P2. This needs a record that builds on the persistence decision.

**Confidence:** HIGH.

---

### Pitfall 13: One file per record

**What goes wrong:**
500,000 items with about 20 changes each, stored raw and normalized, is 20 million files. ext4 at its common default
of one inode per 16 KiB gives roughly 65 million inodes per TiB, and Docker Desktop disks are smaller. Directory
walks, backups, `rg`, and object storage copies all scale with file count, long before disk space runs out.

**How to avoid:**
- Append-only segment files holding many records (newline-delimited JSON), sealed by size, named by sequence number.
  Sealed segments never change except by redaction.
- Keep segments small enough to rewrite one (tens to a few hundred MiB).
- Bounded, predictable directory fan-out (source, scope, date of observation).
- Load-test with synthetic data at target scale before freezing the layout.

**Warning signs:** `df -i` rising much faster than `df`. Listing a scope takes seconds.

**Phase to address:** P2.

**Confidence:** MEDIUM (arithmetic; inode default from recall).

---

### Pitfall 14: A second writer appears even though the design says there is one

**What goes wrong:**
Uvicorn takes its worker count from `$WEB_CONCURRENCY`, and each worker runs the lifespan, so each starts its own
scheduler and writer. The CLI "through Docker" (`docker compose run`) starts another container over the same volume.
A restart overlaps the old container.

**How to avoid:**
- Exactly one worker process, set explicitly; fail startup otherwise.
- An exclusive `flock` on the journal root held for the server's life; refuse to start without it. It is advisory,
  so every writer path must take it, and NFS and SMB change its semantics.
- The CLI talks to the server over HTTP and has no write access to the journal. Offline maintenance commands take the
  same lock.
- One run per source scope at a time, enforced in the server.

**Warning signs:** Duplicate run manifests for one schedule tick. Interleaved partial lines in a segment.

**Phase to address:** P3.

**Confidence:** HIGH for Uvicorn and `flock`; MEDIUM that the lock is reliable across containers sharing a volume.

---

### Pitfall 15: The store's location in Docker is chosen by accident

**What goes wrong:**
Bind mounts on Docker Desktop for macOS cross a file-sharing layer: several times slower than a named volume for many
small files, with different case rules, and with `fsync`, rename, and lock behavior that may differ from Linux. A
named volume avoids that but then `rg` on the host cannot see the files, which is a stated requirement.

**How to avoid:**
- Decide it explicitly. Recommended: named volume for journal and Git repositories, with `rg` run inside the
  container (ship it in the image), and a documented bind mount option for Linux hosts.
- Test on the macOS setup if any intended user has one.
- Run as a configurable non-root UID; otherwise host files are root-owned and Git refuses repositories with
  "dubious ownership".

**Warning signs:** Ingest CPU-idle but slow on one machine only. Permission errors after switching users.

**Phase to address:** P3; verify `rg` path in P2 and P8.

**Confidence:** MEDIUM (third-party benchmarks and reports).

---

### Pitfall 16: The mirrored content is on disk but `rg` cannot find it

**What goes wrong:**
- Jira and Confluence rich text in Atlassian Document Format is a tree; formatting splits a phrase across separate
  text nodes, so a phrase search over raw JSON misses it.
- Confluence storage format is XHTML with entities (`&rsquo;`, `&nbsp;`).
- JSON escapes hide quotes, newlines, and, if written ASCII-escaped, every non-ASCII word.
- Commits and wiki pages in bare repositories are compressed objects. `rg` sees none of them.
- `rg` by default skips hidden files and directories, ignored files, and any file containing a NUL byte.
- Multi-megabyte single-line records produce unusable output.

**Why it matters:** Poor upstream search is a reason the project exists, and `rg` is the only search in milestone 1.

**How to avoid:**
- Write a derived plain-text projection per item version (UTF-8, unescaped, one paragraph per line, header with ids),
  rebuildable from raw, and including wiki pages and commit messages.
- No dot-directories or `.gitignore` in the store.
- Acceptance test: phrases that cross formatting, contain apostrophes, or use non-ASCII text are found with plain
  `rg`.

**Warning signs:** A phrase visible in the web UI returns nothing.

**Phase to address:** P2 (projection in the layout), P4, P5, P6.

**Confidence:** HIGH for `rg` defaults and escaping; MEDIUM for the Document Format splitting (from its structure).

---

### Pitfall 17: The wall clock is used as the journal order

**What goes wrong:**
"Ordered by observation time" is implemented as ordering by timestamp or by UUIDv7. Clocks step backwards (time sync,
a Docker VM after host sleep). A consumer asking for "everything since my last visit" by time then misses records
written with an earlier stamp, and two records can tie.

**How to avoid:**
- A monotonic sequence number assigned by the single writer at commit is the order and the consumer cursor. Observed
  time is an attribute.
- Recover the counter from the journal at startup.
- Cursors are opaque, and carry a journal generation id so a rebuilt store is detected.

**Warning signs:** Observed times that decrease along the journal. APIs or CLI flags that accept only a time as the
resume point.

**Phase to address:** P2.

**Confidence:** HIGH (design reasoning).

---

### Pitfall 18: Source times and offsets are believed or rewritten

**What goes wrong:**
- "Wind back to the earlier time" implemented as `min()` overwrite lets one bad value (epoch zero, a backdated
  import, a wrong laptop clock in a Git author date) rewrite an item's history, against the no-overwrite default.
- Git author and committer dates are set by the client; neither is when the commit reached GitHub.
- A configured zone is attached to a value that has an offset. An offset does not identify a zone. `Whenever`
  rejects a `ZonedDateTime` whose offset disagrees with the zone; forcing it moves the instant.
- RFC 9557 strings are sorted as text, which is not time order (noted in the timestamp decision).

**How to avoid:**
- An earlier time is a new correcting record; the source-time index decides which value wins and can be rebuilt.
- Keep each source time with its origin (server-set, client-set, inferred) and prefer server-set for ordering.
  Flag implausible values (before the source existed, in the future).
- Values with an offset become instants directly (`Instant.parse_iso` accepts Jira's `-0800` form, checked locally).
  Use the configured zone only for values with no offset at all, and mark them inferred.
- Order on an instant, never on the string. The move to UTC needs its own decision record before P2 fixes the format.

**Warning signs:** Items dated 1970 or in the future. Times shifted by exactly 7 or 8 hours.

**Phase to address:** P1 (time types), P2.

**Confidence:** HIGH.

---

### Pitfall 19: The "raw" payload is not what was received

**What goes wrong:**
The response is decoded and re-encoded before storage. Reproduced during this research with `orjson`: an integer
beyond 64 bits silently became a float, long decimals lost precision, and duplicate keys were dropped. It also
rejects lone surrogates, so one odd comment can fail a whole page. A normalizer bug is then unrecoverable, because
the raw form carries the parser's choices.

**How to avoid:**
- Store response bytes as received, then decode from the stored bytes. A decode failure loses nothing.
- To split a page into items without re-encoding, slice the raw JSON (`msgspec.Raw` preserved bytes exactly in a
  local test).
- Keep with each payload: endpoint, parameters, API version, status, observed time. Never request headers.
- Framing for newline-delimited storage must tolerate pretty-printed payloads.

**Warning signs:** `json.dumps` or `orjson.dumps` anywhere on the raw path.

**Phase to address:** P2.

**Confidence:** HIGH.

---

### Pitfall 20: Redaction removes one copy and ingest puts it back

**What goes wrong:**
The secret also sits in the raw payload, the normalized record, the text projection, every later version, the Jira
changelog's old and new values, indexes, logs, temporary and dead-letter files, backups, consumers' replayed copies,
and Git objects. GitHub documents that even a history rewrite leaves it in `refs/pull/*`, cached views, forks, and
clones; a mirror is one of those clones. The next backfill or overlap window then fetches it again.

**How to avoid:**
- Separate record envelopes from content blobs, and keep the envelope (id, sequence, times) so cursors survive.
  Redaction replaces content with a tombstone and is itself journaled.
- A durable suppression list consulted on every ingest write, keyed by source item and by content fingerprint. Use a
  keyed hash: a plain hash of a short secret can be guessed.
- Find copies by content search, not only by item id.
- For Git: rewrite or delete the mirrored repository, remove the pinning refs from Pitfall 10, then expire and prune;
  never-prune settings must have this override.
- Rebuildable derived forms make this tractable: delete and regenerate.
- State what redaction does not reach (backups, consumer copies).
- Test: plant a marker, redact, re-ingest, search every byte of the store.

**Warning signs:** A redact command that takes a record id and touches one file.

**Phase to address:** P2 (format and suppression), P4 (Git), P8 (command and docs).

**Confidence:** HIGH for GitHub behavior; MEDIUM for the design.

---

### Pitfall 21: Tokens leak into logs, the journal, or Git config

**What goes wrong:**
Reproduced during this research with aiohttp 3.14.5: `repr()` of a `ClientResponseError`, and of its `request_info`,
contains the `Authorization` header; `str()` omits the header but includes the URL query. A traceback logger or an
error stored in a run manifest publishes the token. A clone URL with an embedded token is saved in `.git/config`;
a token on the command line shows in process listings and error messages. Attachment redirects carry signed URLs.

**How to avoid:**
- One HTTP client wrapper that converts library exceptions into domain errors with only method, path, and status.
- A secret type that does not print; a log filter as a second line.
- Never put tokens in remote URLs or arguments. Pass them to Git through a credential helper or environment-supplied
  config, and set `GIT_TERMINAL_PROMPT=0`.
- Secrets come from environment or mounted files, never from the source configuration that may be committed.
- Test: force failures with a sentinel token and search logs, manifests, and repository config for it.
- aiohttp drops `Authorization` on a redirect to another host. Keep that; do not re-add it by hand.

**Warning signs:** `logger.exception` around a raw client call. `https://x-access-token:` anywhere on disk.

**Phase to address:** P1, P4.

**Confidence:** HIGH.

---

### Pitfall 22: The unauthenticated server is reachable by others

**What goes wrong:**
`-p 8000:8000` publishes on every host interface, so the whole network can read the organization's content. Binding
the app to `127.0.0.1` inside the container breaks publishing, so the tempting fix is `0.0.0.0` everywhere with no
host restriction. Even bound to loopback, a web page in the user's browser can reach a local server through DNS
rebinding, and could trigger ingest or redaction. Before Docker 28.0.0, hosts on the same network segment could reach
loopback-published ports.

**How to avoid:**
- Ship Compose with `127.0.0.1:8000:8000`. The app binds `0.0.0.0` inside the container.
- Validate `Host` and `Origin` against an allow list on every route. The MCP specification requires `Origin`
  validation for Streamable HTTP; apply it to the HTTP API now.
- No permissive CORS. Require a non-simple content type for anything that changes state.
- State the accepted risk: anyone with the machine or the Docker socket reads everything, with the ingest account's
  permissions, so restricted issues and pages become visible to every local user of the mirror.
- Note for milestone 2: mirrored text is untrusted input to agents.

**Warning signs:** `ss -ltn` shows `0.0.0.0:8000` on the host. A request with a foreign `Host` succeeds.

**Phase to address:** P3.

**Confidence:** HIGH.

---

### Pitfall 23: Blocking calls and unbounded work on the event loop

**What goes wrong:**
- File writes, `fsync`, directory walks, and compression on the loop stall the API and time out requests.
- Parsing and normalizing large payloads is CPU work; a thread does not help much while the GIL is held.
- aiohttp defaults to a 300 s **total** timeout, which kills large downloads, and 100 connections, far above what
  these APIs want.
- `read()` and `json()` load the whole body.
- `git` with piped output deadlocks on `wait()`; `communicate()` buffers everything.
- Cancelling the awaiting task leaves `git` running; an interrupted `git` leaves `.lock` files that block later
  fetches.
- One task per item across 500,000 items.

**How to avoid:**
- A single writer thread (or small executor) owns journal I/O.
- Bounded queues between fetch, normalize, and write, so a slow disk slows fetching.
- Set `sock_connect` and `sock_read` timeouts, stream large bodies with `iter_chunked`, set connector limits.
- Stream Git output; on cancellation kill and await the child; clear stale locks only at startup while holding the
  journal lock; run the container with an init process to reap children.
- Run tests with asyncio debug mode and fail on slow callbacks.
- Measure before adding processes for normalization.

**Warning signs:** Health endpoint latency rises during ingest. "Executing took" warnings. Memory grows with page
size or repository size.

**Phase to address:** P1 (client defaults, executor port), P3, P4.

**Confidence:** HIGH.

---

### Pitfall 24: The record format and upstream API versions change under a long-lived store

**What goes wrong:**
Normalized records carry no version, the model changes, and old records fail domain validation on read. The "rebuild
from raw" promise was never run, so raw lacks something needed. Upstream moves too: Jira removed `/rest/api/3/search`
in favor of `/search/jql` with different paging; Confluence v1 endpoints are being retired endpoint by endpoint, while
CQL search still lives only in v1; GitHub has dated REST versions (`2022-11-28` ends 2028-03-10) and later answers
`410`.

**How to avoid:**
- A version on every record envelope, segment, and checkpoint from the first write. Readers ignore unknown fields.
- A `rebuild` operation from raw, exercised in tests with golden raw fixtures.
- Record the API version on each raw payload; send `X-GitHub-Api-Version` explicitly.
- Each provider library owns endpoint paths in one place; log `Deprecation` and `Sunset` headers as alerts.
- Treat `410` and unexpected response shapes as fatal, never as empty.
- Register each upstream API under `knowledge/integrations/`, and check the vendor changelogs at each milestone.

**Warning signs:** A parser with a default of empty list for a missing key (one reported bulkfetch bug stored zero
rows with no error this way).

**Phase to address:** P2, then each ingest phase.

**Confidence:** HIGH.

---

### Pitfall 25: Scheduling that overlaps, starves, or sleeps through

**What goes wrong:**
A run longer than its interval starts again on top of itself. After a laptop sleeps, timers drift and missed ticks
either vanish or fire together. A reconciliation sweep spends the hourly budget and incremental ingest stalls.

**How to avoid:**
- Schedule from "last successful completion per scope" stored durably, not from in-memory timers. On start, run what
  is due, once.
- Skip and record a tick if the scope is already running.
- Priority in the limiter: incremental over sweep over backfill, with a reserved share.
- Expose staleness per scope (age of last complete run) in status output.

**Warning signs:** "Current" sources with a last complete run days old and no error.

**Phase to address:** P7.

**Confidence:** MEDIUM.

---

### Pitfall 26: Git LFS is added after the image, or fights the hooks

**What goes wrong:**
An image committed before `.gitattributes` tracks it stays in history as a full blob until a rewrite of `main`.
`git lfs install` adds `pre-push`, `post-checkout`, `post-commit`, and `post-merge` hooks; tested locally, it coexists
with an existing `pre-commit` hook but stops if `pre-push` already exists, and `--force` would overwrite it. Each
clone needs the install; without it, the README image is a pointer file.

**How to avoid:**
- Order: `git lfs install --local`, commit `.gitattributes`, then add the image; check with `git lfs ls-files`.
- Do not use `--force`. If prek later adds a `pre-push` stage, merge with `git lfs update --manual`.
- prek's `check-added-large-files` skips `filter=lfs` files, so it keeps guarding everything else.
- Add the LFS step to the setup script and README.
- The image is a JPEG named `.png`; give it the right extension when it moves.
- Check the image renders in the README on GitHub.

**Warning signs:** `git count-objects -v` jumps by about 2 MB.

**Phase to address:** P1.

**Confidence:** HIGH.

---

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| One JSON file per record | Trivial writes, easy to inspect | Inode exhaustion, slow scans, migration of the whole store | Only as a throwaway spike |
| Store normalized records only | Half the disk | Every model change means a full re-backfill, and deleted items are lost | Never |
| Watermark = `max(updated)` | One line | Silent permanent gaps | Never |
| Page number pagination on `updated` | Simple | Skips; GitHub returns `422` at high page numbers on large sets | Never for large scopes; follow `Link` URLs as given |
| `--mirror` clone and `remote update --prune` | One command | Loses rewritten history | Never |
| No record version field | Less to write | Unreadable old data | Never |
| CLI writes the journal directly "for now" | CLI before server | Two writers | Never after P3 |
| Skip-and-log on 4xx | Runs stay green | Completeness claims are false | Only if recorded as a gap in the run manifest |
| Skip reconciliation sweeps | Saves budget | Deleted content stays forever | Until P7, if the gap is recorded |
| Shell out to `git` without a wrapper | Fast to write | Leaked tokens, orphans, locks | Never |
| Defer text projection to indexing | Smaller P2 | Milestone 1 search does not work | Only if raw-only `rg` limits are accepted in writing |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| Jira search | Calling removed `/search`; relying on `total`/`startAt`; unbounded JQL; omitting `fields` | `/search/jql`, token paging, bounded JQL, explicit `fields` |
| Jira scoped API tokens | Calling the site URL | Scoped tokens go through `api.atlassian.com/ex/jira/{cloudId}`; make base URL configurable |
| Jira and Confluence permissions | Using a personal account and assuming full view | Issue security, comment visibility, and page restrictions hide content silently; record which account ingested |
| Confluence pages | Assuming page version covers comments | Ingest footer and inline comments on their own cursor, sorted by modified date (LOW that the page version does not change) |
| Confluence search | Expecting a v2 CQL endpoint | CQL is v1 only; isolate it, and have a v2 `sort=-modified-date` listing as fallback |
| GitHub issues list | Forgetting it includes pull requests; default `state=open` | `state=all`, branch on the `pull_request` key, note its `id` is the issue id |
| GitHub pulls list | Looking for `since` | There is none; walk `sort=updated&direction=desc` to the overlap point, or use the issues list |
| GitHub GraphQL | Treating `200` as success | Check `errors`; any error makes the page partial |
| GitHub activity API | Not using it | Use it for push and force push times; capture early |
| Proxies | Assuming aiohttp reads `HTTPS_PROXY` | It does only with `trust_env=True`; `git` and `git-lfs` are configured separately |
| Docker image | Missing `git`, `git-lfs`, `rg`, CA certificates, time zone data | Test ingest inside the built image, not only on the host |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| `fsync` per record | Ingest bound by disk | Group commit | Thousands of records |
| Scanning the journal to de-duplicate | Ingest slows as it grows | Rebuildable key index, held or persisted per scope | Around 10^5 records |
| Loading whole segments or repositories into memory | OOM kill | Stream | Large repositories, first backfill |
| Per-item API calls where a bulk or repository-wide endpoint exists | Backfill takes weeks | Bulk changelog, repository-wide comment listings, id-only enumeration | 10^5 items |
| Fetching every Confluence version body | Call count is pages times versions | Page `/pages/{id}/versions` with bodies; checkpoint per page | Heavily edited spaces |
| Source-time index rebuilt on every start | Slow startup | Persist with a sequence high-water mark | Millions of records |
| Unbounded pinned refs | Slow fetches | Exclude generated refs; pin only on non-fast-forward or deletion | Busy repositories over months |

## Security Mistakes

| Mistake | Risk | Prevention |
|---------|------|------------|
| Publishing without `127.0.0.1` | Network-wide read of private content | Pitfall 22 |
| No `Host`/`Origin` check | A web page drives the local server | Allow list |
| Admin-level or write-scoped tokens | A leak can change upstream | Read-only scoped tokens; document minimum scopes |
| Store directory world-readable, or inside a synced or committed folder | Content copied to cloud or Git | Restrictive mode; default location outside any repository |
| Titles, branch names, or file names used as paths | Path traversal, case collisions | Paths from ids and sequence numbers only |
| Real payloads copied into test fixtures | Private data in this repository | Synthetic fixtures only; review before commit |
| Running repository content (hooks, filters, checkout) | Code execution from a mirrored repository | Bare repositories, no checkout, hooks disabled |

## UX Pitfalls

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| Backfill with no progress or estimate | Restarted repeatedly | Per-scope counts, rate, waiting-on-limit state |
| "Success" for partial runs | False trust | Complete, partial, failed, with gaps listed |
| Waiting on a rate limit looks like a hang | Killed by the user | Show "waiting until" |
| Configuration errors found hours in | Wasted run | Validate credentials, scopes, disk, and time zone at startup |
| No dry run | LFS bill or disk surprise | Estimate items, bytes, LFS size, and calls before backfill |

## "Looks Done But Isn't" Checklist

- [ ] **Incremental sync:** passes with an account far west of UTC, edits during paging, and many items sharing one
  minute.
- [ ] **Authentication:** an expired token fails the run; watermark does not move.
- [ ] **Backfill:** killed at random points, resumes, and ends identical to an uninterrupted run.
- [ ] **Re-run:** a second backfill adds zero change records.
- [ ] **Issue history:** an issue with more than 100 changes is complete.
- [ ] **Removal:** a deleted issue, trashed page, transferred issue, and revoked project each produce the right state.
- [ ] **Git:** after a force push, a branch delete, and a recreated default branch, old SHAs still resolve after
  `git gc`.
- [ ] **Wiki and LFS:** absent, empty, and denied are distinct; LFS skips are recorded.
- [ ] **Journal:** survives a kill between every write step.
- [ ] **Single writer:** a second server or CLI process is refused.
- [ ] **Search:** `rg` finds a phrase split by bold text and a non-ASCII word.
- [ ] **Redaction:** marker absent everywhere after redact and re-ingest.
- [ ] **Exposure:** only loopback listens on the host; foreign `Host` is rejected.
- [ ] **Rebuild:** normalized records regenerate from raw and match.

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Skipped items from a bad cursor | MEDIUM | Fix, run id reconciliation, backfill the difference |
| False removals from a dead token | LOW if corrections are additive | Restore access, sweep, append reappearance records |
| History lost to prune or `gc` | HIGH, often impossible | Fetch whatever GitHub still serves; record the gap |
| Re-serialized raw payloads | HIGH | Full re-backfill; items since removed upstream are unrecoverable |
| Wrong layout (file count) | HIGH | Offline migration into segments |
| Torn segment | LOW with commit markers, else MEDIUM | Truncate to marker; re-ingest the window |
| Token in logs or store | MEDIUM | Revoke first, then redact |
| Secret mirrored from a source | MEDIUM | Rotate at source, redact, add suppression, purge Git objects |
| Image committed outside LFS | LOW now, HIGH later | `git lfs migrate` and force push while the repository has one user |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| 26 LFS and hooks | P1 | `git lfs ls-files` lists the image; `prek run --all-files` passes |
| 21 Token leaks | P1, P4 | Sentinel token test |
| 18 Time handling | P1, P2 | Offset, zoneless, and implausible value tests |
| 8 Idempotency and checkpoints | P2 | Re-run adds nothing; crash convergence |
| 12 Torn writes | P2 | Fault injection |
| 13 File count | P2 | Synthetic load at target scale |
| 16 Searchability | P2, P4-P6 | `rg` acceptance phrases |
| 17 Sequence ordering | P2 | Backwards clock test |
| 19 Raw bytes | P2 | Byte-for-byte comparison |
| 20 Redaction | P2, P4, P8 | Marker test |
| 6 Completeness | P2, P4-P6, P8 | Inventory reviewed; `verify` matches source counts |
| 24 Versions and deprecations | P2 onward | Rebuild test; old-version fixtures |
| 14 Second writer | P3 | Second process refused |
| 15 Volume choice | P3 | Ingest and `rg` timed on each target host |
| 22 Exposure | P3 | Listener and foreign `Host` tests |
| 23 Event loop | P1, P3, P4 | Debug mode clean; memory flat under load |
| 7 Rate limits | P3, P4-P6 | Fakes for every signal shape |
| 9 Backfill resilience | P3, P4-P6 | Kill and resume |
| 10 Git history loss | P4 | Force push, delete, recreate, then `gc` |
| 11 Incomplete clone | P4 | Repository with LFS, wiki, and case-clashing branches |
| 1 Silent auth failure | P5, P6 | Expired token fake |
| 2 Cursor skips | P4-P6 | Mutating-result-set fake |
| 3 Query time zone | P5, P6 | Fake account in `Pacific/Auckland` and `America/Los_Angeles` |
| 4 Search truncation | P5 | 150-change issue fixture |
| 5 Removals and moves | P2, P4-P6, P7 | State transition tests |
| 25 Scheduling | P7 | Overrun and suspended-clock tests |

## Research spikes to schedule

Run these against real sites before planning the phase that depends on them.

| Before | Question |
|--------|----------|
| P4 | Which token type clones code, wiki, and LFS and reads activity? How far back does activity go? |
| P5 | Does `/search/jql` return `200` empty for a bad token? Do comment edits or deletes appear in history? What is bulkfetch's timestamp format? Do comment changes move `updated`? |
| P6 | Does a move, a comment, or a restriction change affect page version or `lastmodified`? Does CQL use the profile zone on this site? Which v1 endpoints still answer? |

## Sources

Atlassian:

- https://developer.atlassian.com/cloud/jira/platform/rate-limiting/
- https://developer.atlassian.com/cloud/confluence/rate-limiting/
- https://developer.atlassian.com/cloud/jira/platform/search-and-reconcile/
- https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json (Jira Cloud REST v3 spec)
- https://dac-static.atlassian.com/cloud/confluence/openapi-v2.v3.json and `swagger.v3.json` (Confluence specs)
- https://developer.atlassian.com/cloud/confluence/advanced-searching-using-cql/
- https://developer.atlassian.com/cloud/confluence/changelog/
- https://support.atlassian.com/jira/kb/jira-cloud-jql-search-rest-api-returns-200-ok-without-api-token/
- https://jira.atlassian.com/browse/JRACLOUD-96459
- https://confluence.atlassian.com/jirakb/jira-cloud-rest-api-limits-the-number-of-changelogs-returned-938840277.html

GitHub:

- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- https://docs.github.com/en/rest/issues/issues
- https://docs.github.com/en/rest/pulls/pulls
- https://docs.github.com/en/rest/repos/repos#list-repository-activities
- https://docs.github.com/en/rest/about-the-rest-api/api-versions
- https://docs.github.com/en/billing/concepts/product-billing/git-lfs
- https://docs.github.com/en/repositories/creating-and-managing-repositories/duplicating-a-repository
- https://docs.github.com/en/communities/documenting-your-project-with-wikis/adding-or-editing-wiki-pages
- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

Git, runtime, and platform:

- https://git-scm.com/docs/git-clone, https://git-scm.com/docs/git-fetch, https://git-scm.com/docs/git-gc
- https://docs.docker.com/engine/network/port-publishing/
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http
- https://docs.python.org/3.14/library/asyncio-dev.html and `asyncio-subprocess.html`
- https://man7.org/linux/man-pages/man2/flock.2.html
- https://danluu.com/file-consistency/
- https://github.com/BurntSushi/ripgrep/blob/master/GUIDE.md
- Context7: `/websites/aiohttp_en_stable`, `/ariebovenberg/whenever`, `/j178/prek`, `/websites/uvicorn_dev`

Connector issue reports (community; lower weight):

- https://github.com/airbytehq/airbyte/issues/48492 (Jira time zone record loss)
- https://github.com/airbytehq/airbyte/pull/86435 (GitHub cursor pagination on large sets)
- https://docs.airbyte.com/integrations/sources/jira (lookback window)
- https://github.com/apache/incubator-devlake/issues/7534 (deleted Jira issues persist)
- https://github.com/sthadka/jai/pull/31 (bulkfetch response shape)
- https://github.com/CGSeb/factorydeck/pull/632 (bulkfetch timestamps)
- https://github.com/fullsend-ai/rfe-creator/issues/260 (expired token reads as idle)
- https://www.paolomainardi.com/posts/docker-performance-macos-2025/ (bind mount performance)

Local reproductions (2026-12-22, scratch directories): mirror clone prune deleting `refs/kwatz/*` (Git 2.56.1);
`orjson` number handling and `Whenever` 0.11.1 offset parsing; aiohttp 3.14.5 exception `repr` leaking
`Authorization`; `msgspec` 0.23.0 raw slicing; git-lfs 3.8.1 hook installation.

---
*Pitfalls research for: local time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub*
*Researched: 2026-12-22*

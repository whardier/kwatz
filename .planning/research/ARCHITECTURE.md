# Architecture Research

**Domain:** local, time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub (Python 3.14, async, hexagonal,
flat-file journal, one always-on server as the only writer)
**Researched:** 2026-12-22
**Confidence:** MEDIUM overall. The journal and git designs are HIGH where tested locally; upstream API behavior is
LOW to MEDIUM and needs phase research.

Evidence tags used below:

| Tag | Meaning | Confidence |
|-----|---------|------------|
| [run] | Run locally during this research (git 2.56.1, coreutils sort) | HIGH, for that version |
| [docs] | Official documentation, read through Context7 or a page fetch | MEDIUM |
| [web] | Search summaries or third-party reports | LOW |
| [design] | My recommendation from the constraints; no external proof | judgment |

## The five decisions that shape everything

1. **The journal is made of raw observations. Normalized change records are a rebuildable projection of them.**
   Sequence numbers and observed time belong to the raw observation, so a consumer's cursor survives a rebuild.
   [design]
2. **Nothing is ever appended to a published file.** Each unit of work publishes new immutable JSON Lines segments,
   then one commit file that names them. The commit file is the commit point. [design]
3. **The ingest checkpoint is stored inside the commit file,** so data and cursor move together or not at all.
   [design]
4. **Redaction is a segment rewrite plus a suppression list.** Without the list, the next overlapping poll brings the
   content back. [design]
5. **Git stays git.** A bare repository with explicit refspecs is the raw form; ref movements are journal
   observations because a repository cannot reproduce them. Do not use `git clone --mirror`. [run]

## Standard Architecture

Systems like this (change-data-capture mirrors, connector platforms, event stores) share one shape: connectors that
read a source from a checkpoint, an append-only log as the source of truth, and projections that consume the log by
cursor. Airbyte connectors emit state messages beside records so a later attempt resumes where an earlier one stopped
[web]. Delta Lake and Iceberg publish immutable data files and make them visible with one small ordered or atomically
swapped metadata write [docs]. Kwatz should follow that shape at a much smaller size.

### System Overview

```
  Jira Cloud          Confluence Cloud          GitHub (git, wiki git, REST)
      |                      |                             |
+-----v----------------------v-----------------------------v----------------+
| DRIVEN ADAPTERS: sources (one package per upstream)                       |
|   SourceReader (async, pages from a checkpoint)   Normalizer (pure)       |
+-----------------------------------+---------------------------------------+
                                    | domain types and bytes only
+-----------------------------------v---------------------------------------+
| kwatz-core                                                                |
|   use_cases:  RunSync  Reconcile  Redact  Rebuild  ReadJournal  Verify    |
|   domain:     Observation, ChangeRecord, Checkpoint, Coverage,            |
|               Suppression, sync planning (pure), ports                    |
+-----------------------------------+---------------------------------------+
                                    | UnitOfWork (write), JournalReader (read)
+-----------------------------------v---------------------------------------+
| DRIVEN ADAPTER: kwatz-storage-filesystem                                  |
|   commits/  raw/  changes/  snapshots/  derived/ (disposable)             |
+---------------------------------------------------------------------------+
      ^ driven by
+-----+---------------------------------------------------------------------+
| kwatz-server: composition root, settings, scheduler loop, HTTP            |
|               controllers, store lock. Mounts kwatz-mcp in milestone 2.   |
+---------^-------------------------------^---------------------------------+
          | HTTP                          | streamable HTTP (milestone 2)
     kwatz-cli                        MCP clients
```

### Component Responsibilities

| Component | Owns | Talks to | Must not |
|-----------|------|----------|----------|
| `domain` (in core) | Models, identity and ordering rules, sync planning, ports, errors | nothing | do I/O, import libraries with I/O |
| `use_cases` (in core) | One class per operation; dedup, suppression check, commit | ports only | call each other, know upstream JSON |
| Source packages | Auth, paging, rate-limit headers, upstream checkpoint format, raw-to-change mapping, git repositories | the upstream; core types | write the journal, import each other or storage |
| Storage package | Segment and commit format, atomic publish, recovery, sequence assignment, redaction rewrite | the disk (later an object store) | know any upstream |
| Server | Wiring, settings, lifespan, scheduler loop, HTTP controllers, single-writer lock | use cases, factories | hold domain rules |
| CLI | Parse arguments, call the HTTP API, print | the server | open the store for writing |
| MCP (M2) | Its own tools, descriptions, limits, result shaping | use cases directly | derive tools from HTTP routes |

## Recommended Project Structure

### Workspace packages

| Package (import name) | Milestone | Depends on | Holds |
|-----------------------|-----------|------------|-------|
| `kwatz-core` (`kwatz_core`) | 1 | nothing | `domain/`, `use_cases/` |
| `kwatz-storage-filesystem` | 1 | core | journal, unit of work, JSON mappers, derived state |
| `kwatz-ingest-jira-cloud` | 1 | core, atlassian | Jira reader and normalizer |
| `kwatz-ingest-confluence-cloud` | 1 | core, atlassian | Confluence reader and normalizer |
| `kwatz-ingest-github` | 1 | core | git mirroring (code and wiki), REST reader, normalizer |
| `kwatz-atlassian` | 1, when the second Atlassian source starts | core | shared auth, paging, rate headers, ADF to plain text |
| `kwatz-server` | 1 | all of the above | composition root, settings, scheduler, HTTP controllers |
| `kwatz-cli` | 1 | an HTTP client only | commands |
| `kwatz-mcp` | 2 | core | MCP controllers |
| `kwatz-retrieval-sqlite` | 2 | core | source-time index projection and queries |
| `kwatz-ingest-jira-datacenter`, `kwatz-ingest-confluence-datacenter` | 2 | core | untested adapters |
| later: `kwatz-storage-s3`, `kwatz-storage-postgres` | - | core | other backends |

Name the Cloud packages `-cloud` from the start so Data Center does not force a rename. `kwatz-ingest-github` covers
git because the owner asked for one library per upstream; split out `kwatz-ingest-git` only if a second git host
appears. [design]

Wire packages explicitly in the server. Do not add entry-point discovery until a package is published outside this
repository. [design]

### Repository layout

```
pyproject.toml                 # virtual workspace root: members, Ruff, ty, pytest, import-linter
uv.lock
packages/
  kwatz-core/src/kwatz_core/{domain,use_cases}/
  kwatz-storage-filesystem/src/kwatz_storage_filesystem/
  kwatz-ingest-jira-cloud/src/kwatz_ingest_jira_cloud/
  ...
  kwatz-server/src/kwatz_server/{infrastructure,adapters/http,adapters/schedule}/
  kwatz-cli/src/kwatz_cli/
docs/assets/                   # project image through Git LFS
```

### Import contracts

import-linter takes `root_packages = [...]` and `independence` contracts [docs]. A uv workspace installs every
member into one environment, so only a contract stops an undeclared import. Write one set at the root [design]:

- `layers` inside `kwatz_core`: `use_cases` over `domain`.
- `forbidden`: `kwatz_core` imports no outside client, web, or validation library.
- `independence`: the source packages, the storage packages, and `kwatz_cli` against each other.
- `forbidden`: nothing imports `kwatz_server`.

## The journal

### Layout

```
<store>/
  FORMAT                     {"format":"kwatz-journal","version":1}
  LOCK                       flock held by the one writer
  commits/<yyyy-mm>/<commit:020d>.json
  raw/<source>/<scope>/<yyyy-mm>/<first_seq:020d>-<run_id>.jsonl
  changes/v<N>/<source>/<scope>/<yyyy-mm>/<first_seq:020d>-<run_id>.jsonl
  git/<source>/<repo_id>.git/          (and <repo_id>.wiki.git)
  .staging/                            same filesystem; hidden, so ripgrep skips it; swept at startup
  snapshots/<commit:020d>.json         fold of all commits, for fast startup
  derived/                             indexes and caches; safe to delete
```

`<yyyy-mm>` is the observed month. `<scope>` is the configured scope name (project key, space key, owner--repo),
chosen for ripgrep readability; the stable upstream id is inside each record. `v<N>` is the normalizer schema
version.

Why this layout [design]:

- `rg pattern <store>/changes/v1/jira/ABC` narrows by path with no index.
- The global order is not in the directory tree; it is in `commits/`. Partitions can therefore follow how people
  search, and "everything since my last visit" still needs one cursor. Delta Lake separates its ordered `_delta_log`
  from the data files the same way [docs].
- Every file is written once, which is what an object store can do. S3 rejects a second write to a key when
  `If-None-Match: *` is set [docs], which is the object-store form of "never overwrite".
- The run identifier in the file name keeps the persistence record's "written under the run's identifier" rule.

### Segments, size, and rotation

A segment is one batch: one source, one scope, one stream, normally one upstream page. There is no active segment and
no rotation logic. Flush a batch at about 1,000 observations or 16 MiB, whichever comes first, and never publish an
empty one. These two numbers are starting guesses to be measured. Backfill makes full segments; frequent polling makes
small ones. Do not build compaction in milestone 1; count files during the scale phase and decide then. [design]

One JSON object per line, UTF-8 with non-ASCII characters left unescaped, identifying keys first. Commit files are
one JSON object each.

### Commit protocol

The single writer runs this for each unit of work [design; the fsync rule is docs]:

1. Write raw and change files into `.staging/`, `fsync` each.
2. Link each into its final path with a call that fails if the target exists (`os.link`, then unlink the staged
   name). `os.rename` silently replaces an existing file, so it does not give "never overwrite". `fsync` the parent
   directories; `fsync` on a file does not make its directory entry durable [docs].
3. Write the commit file the same way. **This is the commit point.**

| Crash after | State | Startup action |
|-------------|-------|----------------|
| step 1 | staged files only | empty `.staging/` |
| step 2 | data files no commit names | delete or quarantine them, so ripgrep does not see them |
| step 3 | committed | nothing |

No file is ever truncated or repaired, unlike Kafka, which scans and truncates its newest segment on startup [docs].
Readers use only files that a commit names. This is the Maildir discipline: write aside, then publish with one atomic
step [web].

### Commit file (the manifest)

```json
{"commit": 4211, "kind": "ingest", "run_id": "0198...", "source": "jira", "scope": "ABC", "stream": "issues",
 "first_seq": 184001, "last_seq": 184467, "observed_at": "2026-12-22T19:00:00+00:00[UTC]",
 "files": [{"role": "raw", "path": "raw/jira/ABC/2026-12/...jsonl", "records": 467, "bytes": 2201877,
            "sha256": "...", "min_source_at": "...", "max_source_at": "..."}],
 "window": {"from": "...", "to": "..."},
 "checkpoint": {"format": 1, "opaque": {}},
 "replaces": []}
```

- `kind` is `ingest`, `redaction`, `rebuild`, or `census`.
- Per-file counts and source-time bounds let a reader skip segments before any index exists. Table formats keep
  per-file rows in manifests for the same reason [docs].
- `window` records what was asked of the upstream. It is the basis for proving completeness (see below).
- A commit file holds no item content, so redaction never has to touch it.
- `commit` numbers are contiguous; a gap means damage.

### Sequence, observed time, and cursors

- `seq` is one global counter over observations, assigned by the storage adapter at commit time under an
  `asyncio.Lock`. Fetches run concurrently; commits run one at a time.
- `observed_at` is clamped to never go backwards (`max(now, last)`), so month directories and `seq` agree even if the
  host clock jumps.
- A consumer cursor is a `seq`, never a timestamp. Timestamps tie and clocks move.

### Compression

Leave segments uncompressed in milestone 1. ripgrep's `-z` can search zstd, but by running the `zstd` binary as a
separate process [docs], and `raw/` is the only part large enough to be worth it. Python 3.14 has `compression.zstd`
in the standard library [docs], so add a per-file `codec` field to the manifest now and compress sealed raw segments
later if disk use demands it. [design]

### What ripgrep needs from the data

- Put a **plain-text rendering** of every rich body in the change record. Jira and Confluence rich text is a node
  tree, so a phrase that crosses a formatting mark does not exist as a string in the raw JSON. [design; confirm the
  body format in phase research]
- Records can be very long lines. Document `rg --max-columns 300 --max-columns-preview` in the README.
- ripgrep skips paths matched by ignore files, so a store inside a Git checkout can look empty. Document
  `--no-ignore`, or keep the store outside any checkout.
- Git objects are compressed, so ripgrep cannot search the bare repositories. Commit messages and paths are in the
  change records; `git grep <ref>` searches file content. Whether milestone 1 also keeps a checkout of each default
  branch for ripgrep is a question for the owner.

### Derived state

Dedup needs "latest content hash for this identity" across millions of items. Keep it in SQLite under `derived/`,
record the last applied commit in it, and rebuild it from the journal when missing or behind. It is never the source
of truth, so "flat files first" holds. JSON shard files would be rewritten on nearly every commit. [design; this is a
decision to record]

## The change model

### Two record types

**Observation** (raw, immutable, source of truth): `seq`, `observation_id` (UUIDv7), `observed_at`, `source`,
`instance`, `scope`, `stream`, `item_kind`, `item_id`, `version_key`, `content_hash`, `request` (endpoint and
parameters), `payload`.

Store one observation per upstream item (issue, changelog entry, comment, page version, pull request, event, ref
movement), split out of the response page. Keep the item's JSON complete, including key order and original time
strings, re-serialized onto one line. This is lossless in meaning, not byte-for-byte. Byte-exact response blobs would
make redaction and rebuild much harder. Ask the owner to confirm this reading of "as received". [design]

**ChangeRecord** (normalized, rebuildable): derived by `normalize(observation, prior) -> list[ChangeRecord]`, pure and
deterministic, run in `seq` order.

```json
{"item":"ABC-123","kind":"field_changed","source":"jira","scope":"ABC","seq":184102,"n":0,"schema":1,
 "item_kind":"issue","item_id":"10457",
 "change_key":"jira/<instance>/issue/10457/history/99812/status",
 "source_at":"2026-01-04T17:02:11+00:00[UTC]","source_at_basis":"reported",
 "observed_at":"2026-12-22T19:00:00+00:00[UTC]",
 "actor":{"id":"...","name":"..."},
 "fields":[{"name":"status","from":"To Do","to":"In Progress"}],
 "text":null,"links":[],"supersedes":null}
```

`kind` values: `created`, `field_changed`, `content_changed`, `commented`, `linked`, `unlinked`, `moved`,
`committed`, `ref_moved`, `state_changed`, `reviewed`, `observed` (current state with no history behind it),
`disappeared`, `redacted`.

### Identity and de-duplication

Two keys do two jobs: `content_hash` decides whether to journal an observation at all; `change_key` says two records
describe the same upstream fact.

| Source item | Identity | New version when |
|-------------|----------|------------------|
| Jira issue | instance + numeric issue id (the key changes when an issue moves) | content hash differs |
| Jira history entry | issue id + history id | never expected; hash differs if rewritten |
| Jira comment | issue id + comment id | `updated` or body differs |
| Confluence page version | page id + version number | a new number |
| Git commit | repository id + object id | never |
| Git ref movement | repository id + ref + old id + new id + run id | every movement |
| Pull request or issue | repository id + number | content hash differs |
| Review, comment, event | upstream node id; content hash where an event has none | hash differs |

- Hash canonical JSON with **volatile fields removed** (self links, avatar URLs, expansion markers, counters). Each
  source package declares its list. Without this, every overlapping poll journals every item again.
- Incremental polls must overlap the previous window. Third-party reports say Jira and Confluence date queries have
  minute precision and are read in the account's time zone, and that items are missed at the boundary [web]. Overlap
  plus hash dedup makes this harmless.

### Ordering

- **Journal order** is `(seq, n)`. It is total and authoritative.
- **Source order** is `(source_at, source, item_id, upstream sequence, seq, n)`, where upstream sequence is the
  history id, version number, or git topological position. For commits, parent links beat timestamps.
- `source_at_basis` says how far to trust a time: `reported`, `zone_assumed` (input had no offset),
  `activity_api`, `pull_request`, `committer_date`, `observed_only`.

### Two times (bitemporal)

`source_at` is valid time; `observed_at` with `seq` is transaction time. Bitemporal models correct by adding rows,
never editing, so "what did we know then" stays answerable [web].

| Question | Rule |
|----------|------|
| What do we believe now? | per `change_key`, the record with the highest `seq` |
| What did we believe at cursor S? | the same, over records with `seq <= S` |
| When did it happen? | the **earliest** `source_at` ever reported for that `change_key` (the owner's wind-back rule) |
| What is new since my visit? | records with `seq > cursor`, late-arriving old history included |

Content takes the latest observation; time takes the earliest. Nothing is rewritten to wind back: a later observation
with an earlier time is one more record with `supersedes` set, and the source-time index applies the rule. State this
as a decision, because a genuine upstream time correction forward would be ignored.

**The source-time index (milestone 2)** is a projection with its own cursor:
`(scope, source_at, seq, n) -> (file, offset)`. Rebuild it by replaying commits. Milestone 1 only needs the per-file
bounds in the manifest.

### Schema versions and rebuild

Every change record carries `schema`. A rebuild reads `raw/` in `seq` order, writes `changes/v2/` beside `v1/`, and
publishes one `rebuild` commit that switches the current version. `seq` values do not change, so cursors hold. Delete
`v1/` afterwards; it is derived. Prove in the first source phase that a rebuild reproduces the ingest output
exactly; otherwise the guarantee rots. [design]

Git caveat: the normalizer needs objects from the bare repository. A commit observation therefore lists object ids
and ref values, and rebuild depends on those objects being retained.

## Redaction

| Approach | Removes content | Keeps ripgrep | Cost | Verdict |
|----------|-----------------|---------------|------|---------|
| Tombstone record only | No. Still on disk | yes | lowest | Rejected: not redaction |
| Crypto-shredding | By destroying a key [web] | **No**: segments would be ciphertext | key management; disputed as erasure [web] | Rejected |
| Rewrite affected segments | Yes, within the store | yes | rewrites up to 16 MiB per hit; needs a full scan to find hits | **Use this** |

Procedure [design]:

1. **Select** by item identity, or by literal or regex across all content. Pattern selection matters: a pasted secret
   recurs in the issue snapshot, the changelog `from` and `to`, later snapshots, plain text, and quoting comments.
2. **Dry run** lists every hit in `raw/`, every `changes/v*`, derived state, and git.
3. **Rewrite** each affected file to a new name (`...-r1.jsonl`). A redacted line keeps `seq`, identity, and times,
   and drops content.
4. **Commit** kind `redaction` with `replaces: [{old, new}]` and the suppression entries. It also journals a
   `redacted` record with a new `seq`, so a consumer that already pulled the content learns it must drop it.
5. **Delete** the old files. Startup repeats any deletion a crash left undone.

**Suppression list:** checked by `RunSync` before staging anything. By default it holds identity plus the content hash
of each redacted observation, and never the removed text, so the same version cannot return. A **later** version that
still carries the text would be ingested: the real fix is to remove it upstream first, and otherwise the operator adds
an item-level block or a pattern rule. A literal pattern rule is the secret itself, so prefer a shape (a regex for the
token type) and keep rules out of `commits/`.

**Git:** a one-blob test [run] found that a bare repository rebuilt without that blob still fetches but fails `gc`
and `fsck`. Marking its packs as promisor packs (`extensions.partialClone`, `remote.origin.promisor`, `.promisor`
files), disabling bitmap writing, and setting `GIT_NO_LAZY_FETCH=1` made `gc` and `fsck` pass, and later fetches did
not restore it. With lazy fetch allowed, the first `git log -p` pulled the blob back. So: set that variable on every
git subprocess, check suppressed ids after every fetch, and make derivation tolerate a missing object. Removing a
**commit or tree** object was not tested and probably breaks history walks; the fallback is to drop that repository's
mirror and exclude the ref.

**Outside Kwatz's reach:** backups, filesystem snapshots, object-store version history, and copies a consumer already
made. Say so in the README. Never log payloads.

## Architectural Patterns

### Pattern 1: Source reader yields pages; the use case commits them

**What:** the adapter owns upstream paging and the meaning of its checkpoint; the core stores the checkpoint as an
opaque value and commits it with the data.
**Trade-off:** the core cannot inspect a checkpoint, so progress reporting comes from the `window` and counts.

```python
class SourceReader(Protocol):
    def read(self, stream: StreamRef, since: Checkpoint | None) -> AsyncIterator[SourcePage]:
        """Yield pages in an order that makes each page's checkpoint safe to resume from."""
        ...

    def census(self, stream: StreamRef) -> AsyncIterator[ItemRef]:
        """Yield the identity of every item the upstream currently holds."""
        ...


class Normalizer(Protocol):
    def normalize(self, observation: Observation, prior: PriorState | None) -> tuple[ChangeRecord, ...]: ...


class RunSync:
    async def execute(self, request: RunSyncRequest) -> RunSyncResult:
        async with self._uow_factory() as uow:
            since = await uow.checkpoints.get(request.stream)
        async for page in self._source.read(request.stream, since):
            async with self._uow_factory() as uow:
                fresh = await self._dedup_and_suppress(uow, page.observations)
                uow.journal.stage(fresh, self._normalize(fresh))
                uow.checkpoints.stage(request.stream, page.checkpoint, page.window)
                await uow.commit()
```

A page with nothing new may still move the checkpoint: publish a commit with no files, never an empty segment. A
poll that finds nothing and moves no checkpoint writes no commit; keep its "last succeeded at" time in `derived/`
for status.

`RunSync` is given a unit-of-work factory because one run spans many commits. The lifecycle record names that as an
option it did not adopt; see the conflicts section.

### Pattern 2: Coordination is pure planning in the core, a loop in the server

The core decides what is due, in what order, and with what share of a rate budget (incremental before backfill; one
budget per upstream credential, shared by all its scopes). The server holds the timer and task group and calls
`RunSync`. A scheduler is a driving adapter. Retry upstream calls in one place only, the connector factory, and have
the reader report `retry_after` and remaining quota as domain values.

Backfill and incremental are two streams with separate checkpoints over the same reader, so a month-long backfill
never delays current changes.

### Pattern 3: Prove completeness with a census

The core value is that completeness can be proved. "Updated since" queries cannot see deletions or items the upstream
search skipped. A scheduled `Reconcile` use case lists every id per scope, compares it with what is held, fetches what
is missing, journals `disappeared` for what is gone, and publishes a `census` commit with both counts. Coverage is
then a report over `window` and `census` commits. Put `window` in the commit format from the first day. [design]

### Pattern 4: Every reader of the journal is a projection with a cursor

Dedup state, the source-time index, future indexers, replay clients, and search all consume commits after a cursor
and record where they got to. "Trigger indexing" then needs no new mechanism: the server notifies after a commit, and
the projection catches up.

## Git ingest

**Raw form: keep the bare repository.** It already is content-addressed, compressed, and exact. Encoding commits as
JSON would duplicate it and still not hold file content. [design]

**Do not use `git clone --mirror`.** Its refspec covers `refs/*`, and `fetch --prune` deleted a locally added
`refs/kwatz/keep/...` ref in a test; a bare repository with explicit refspecs kept it [run]. Configure:

```
+refs/heads/*:refs/heads/*
+refs/tags/*:refs/tags/*
+refs/pull/*:refs/pull/*
```

plus `gc.pruneExpire=never` and automatic maintenance off. GitHub pull request refs are read-only and keep old history
after a force push [docs].

**Derive ref movements from state, not from fetch output.** Compare the refs recorded in the last commit with the
refs now in the repository. If the process dies between a fetch and the journal commit, the difference is still
there next time. `git fetch --porcelain` reports old id, new id, and a `+` flag for forced updates [docs], which is
good for logging.

**Keep unreachable commits.** On a non-fast-forward or deleted ref, create `refs/kwatz/keep/<old id>` before
committing the movement. Intermediate tips pushed and replaced between two polls are lost; that is the best-effort
limit.

**Arrival times.** GitHub's `GET /repos/{owner}/{repo}/activity` returns `before`, `after`, `ref`, `timestamp`, and
types including `force_push`, `branch_creation`, and `branch_deletion` [docs]. This is better evidence of when a
commit reached a branch than pull request metadata. The page states no retention period, so test it early. Whether
the replaced objects can still be fetched by id is not checked.

**Rewritten default branch: one journal, not separate logs keyed by base commit.** A squash or rebase normally keeps
the root commit, so a base-commit key would not separate anything [design]. Instead:

- A `ref_moved` record carries `forced`, `merge_base` (null means unrelated history, a recreated branch), and an
  `epoch` counter per ref that increases on each non-fast-forward.
- Commits are identified by object id, so unchanged commits are never duplicated.
- Each commit record stores its tree id and `git patch-id --stable`.
- Equivalence is a derived link, computed in this order: same tree; same patch id (rebase, cherry-pick); patch id of
  a combined old range equal to the new commit (squash). In a test, individual patch ids did **not** match a squash,
  while the combined range diff and the trees did [run].

Milestone 1 records movements, trees, patch ids, and keeps objects. Equivalence detection is milestone 2, and it can
be computed later because nothing was discarded.

**Wikis** are git repositories at `<repo>.wiki.git`, live on the default branch only [docs]. Use the same pipeline; a
repository with no wiki is not an error.

## Data Flow

### Ingest

```
scheduler loop (server)
  -> RunSync (core)
       -> SourceReader.read(stream, checkpoint)          upstream -> raw items
       -> drop: unchanged content hash, suppressed identity
       -> Normalizer.normalize                           raw -> change records
       -> UnitOfWork.stage(observations, changes, checkpoint, window)
       -> UnitOfWork.commit                              staging -> final files -> commit file
  -> notify projections (dedup state now; indexes in milestone 2)
```

### Read

```
CLI -> HTTP controller -> ReadJournal -> JournalReader -> commits after cursor -> segments
MCP tool (M2) -> MCP controller (own limits) -> same use cases
ripgrep -> files on disk (bypasses Kwatz; sees only published files after startup sweep)
```

### Server, CLI, MCP, and the single writer

- **CLI: an HTTP client of the server.** One writer, one code path, and `docker compose exec kwatz kwatz ...` works.
  Do not give it an in-process mode that opens the store.
- **Enforcement:** the server takes an exclusive `flock` on `<store>/LOCK` for its whole life and refuses to start
  without it; run one Uvicorn worker. `flock` is advisory, and behaves differently over NFS and SMB [docs]. Locking
  across Docker Desktop's shared folders was not checked: document a local disk or named volume, and test it.
  Include `rg` in the image so a named volume stays searchable.
- **Offline maintenance** (verify, rebuild) may also run as a server subcommand that takes the same lock.
- **Three doors, shared concepts:** HTTP and MCP each have their own controllers, schemas, limits, and error table
  over the same use cases. Do not generate MCP tools from routes. Mount the MCP streamable HTTP app inside
  `kwatz-server` so it reads in process; a mounted app's lifespan never runs, so the server lifespan has to enter
  `mcp.session_manager.run()` [docs]. Those docs show the SDK's newer `MCPServer` API; check the installed version.
  A stdio bridge for clients that need it can come later.
- Register the HTTP route groups, MCP tools, CLI output, journal format, and consumed upstream APIs as integration
  control registrations. The journal format matters most, because ripgrep users and consumers read it directly.

## Scaling Considerations

Scale here is data volume, not users. The numbers are assumptions to measure: about 10 million observations, tens of
gigabytes of raw JSON, and tens of thousands of segments for a full backfill.

| Concern | Small (one project) | Organization backfill | Years of polling |
|---------|---------------------|-----------------------|------------------|
| Startup | read all commits | load a snapshot, then newer commits | same |
| File count | trivial | tens of thousands, fine on ext4 | many small files; consider compaction |
| ripgrep | instant | seconds when warm; narrow by path | compress raw; narrow by path |
| Dedup state | in SQLite | index on identity; batch lookups | rebuild time matters; snapshot it |
| Disk | - | raw dominates, plus full git history | zstd sealed raw segments |

**First bottleneck:** upstream rate limits, so backfill runs for days. Resumability and a fair budget matter more than
write speed.
**Second bottleneck:** small files and `fsync` from frequent polling. Commit only when data or a checkpoint changed.

Object storage later: segments and commit files map one to one; put-if-absent replaces `link`; the lock and the
SQLite state need other answers; bare git repositories do not map and would need to stay on disk or be shipped as
bundles or packs. Do not solve this now, but keep every key a `PurePosixPath`.

## Anti-Patterns

### Anti-Pattern 1: Appending to an active file like a write-ahead log
**Why wrong:** needs truncation on recovery, does not map to object storage, and clashes with staged writes.
**Instead:** one immutable segment per batch, published by a commit file.

### Anti-Pattern 2: Making normalized records the source of truth
**Why wrong:** every model change renumbers history and breaks every consumer's cursor.
**Instead:** `seq` belongs to observations; change records are a projection.

### Anti-Pattern 3: A checkpoint file beside the data
**Why wrong:** a crash between the two writes skips or repeats data, and skipping is silent.
**Instead:** the checkpoint is a field of the commit.

### Anti-Pattern 4: Cursors that are timestamps
**Why wrong:** ties, clock steps, and late-committing batches lose records.
**Instead:** `seq`.

### Anti-Pattern 5: Treating a successful search query as complete
**Why wrong:** deletions and skipped items never appear, which defeats the core value.
**Instead:** census and coverage.

### Anti-Pattern 6: Redaction added after the format
**Why wrong:** a format that cannot express "this file replaces that one" needs a migration, and the first leaked
secret will not wait.
**Instead:** `replaces`, `redaction`, and the suppression check exist from the first journal phases.

## Integration Points

### External Services

| Service | Pattern | Notes for phase research |
|---------|---------|--------------------------|
| Jira Cloud | `search/jql` with `nextPageToken`; `changelog/bulkfetch` | Old `/search` is being removed. Bulkfetch takes up to 1,000 issues, oldest first; reports of duplicates depending on page size and an "experimental" label. JQL zone and precision. All [web]. |
| Confluence Cloud | v2 pages and versions | Reports that v2 does not return bodies of old versions, and that version paging breaks past 50 [web]. **Could block "pages with their versions".** Spike first. |
| GitHub git | HTTPS fetch with explicit refspecs | Use the `git` binary as a subprocess. |
| GitHub REST | pulls, issues, comments, reviews, activity | Activity retention unknown; rate budget shared across repositories. |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| core and sources | `SourceReader`, `Normalizer` | payload crosses as bytes |
| core and storage | `UnitOfWork`, `JournalReader` | no paths cross; keys are `PurePosixPath` |
| server and CLI | HTTP and JSON | CLI imports no server code; commit the OpenAPI document and test it for staleness |
| sources and storage | none | the git directory is handed to the GitHub package by wiring |

## Conflicts with recorded decisions

Each of these needs a record or an explicit "no change". None should be worked around silently.

1. **Project layout (draft).** "The areas are the three in the project description: `kwatz-ingest-*`,
   `kwatz-retrieval-*`, `kwatz-synthesis-*`." There is no storage area, no server, and no home for shared Atlassian
   code. "`kwatz-cli` and `kwatz-mcp` hold the driving adapters" omits HTTP, and a CLI that is an HTTP client holds no
   use-case controllers. "A capability package ... implements one port" is too narrow: a source implements a reader, a
   normalizer, and git redaction. It also leaves open where the composition root lives (recommended: `kwatz-server`).
   It is a draft, so revise it before adopting.
2. **Persistence (adopted).** "Outputs are written under the run's identifier, so a run never overwrites an earlier
   one." Redaction writes a new file and then **deletes** an earlier run's output. A new record should state that
   deliberate redaction is the one removal, and that nothing is changed in place.
3. **Persistence (adopted).** "**One repository port per aggregate**" and "Every aggregate costs a storage model and
   three mapper functions", one of them "to apply changes to an existing row". The journal is not a set of mutable
   rows. Recommended reading that stays inside the record: the aggregate is the **batch**; the journal repository has
   `stage` and no `save`; reads go through a separate streaming `JournalReader` outside the unit of work. That last
   part departs from "Use cases reach persistence only through a unit of work" and needs saying.
4. **Persistence (adopted).** "Identifiers are generated in the domain (UUID version 7) and passed down." Keep UUIDv7
   for observations and runs. Change records are identified by a natural `change_key`, because a rebuild must
   reproduce identity and random ids cannot.
5. **Timestamps (adopted).** Normalizing to UTC does **not** require dropping the recorded type or format:
   `ZonedDateTime` in `UTC`, written `...+00:00[UTC]`, satisfies both. That form also sorts correctly as text (checked
   with whole and fractional seconds) [run], which helps ripgrep. What changes is the context's concern that an
   offset "loses the time zone": Kwatz would stop keeping the source's zone, although the original string stays in
   raw. Recommendation: keep `ZonedDateTime` and RFC 9557, normalize to UTC, and record that. A value **with** an
   offset already fixes the instant, so no zone needs inferring (Whenever parses it as an `Instant` [docs]). The
   configured zone is only needed for values with no offset, for query literals such as JQL, and for display. The
   "drop the named-zone requirement" line in `PROJECT.md` goes further than is needed.
6. **Application lifecycle (adopted).** "objects live for the process or one request": a sync run is neither, and one
   run makes many commits, so `RunSync` takes a unit-of-work factory. "The command line and the MCP server open
   connectors through the same factories": a client-only CLI opens one HTTP client, and a mounted MCP server shares
   the server's. "Values are passed in as environment variables": lists of sources and scopes are awkward that way; a
   configuration file for structure with environment variables for secrets needs a record.
7. **Container platforms (adopted).** "Tests need to run in a container on both architectures" against `PROJECT.md`
   "Testing on arm64 ... assumed to work until CI/CD exists". Record the temporary gap as accepted.

## Suggested Build Order

```
1 -> 2 -> 3 -> 4 -> 5 -> 6 --\
                \--> 7 -> 8 --+--> 9 -> 10
```

| # | Phase | Delivers | Needs | Phase research? |
|---|-------|----------|-------|-----------------|
| 1 | Workspace and guardrails | uv workspace, core and server skeletons, import contracts, tests, hooks, Docker image, Git LFS, README | layout revised | Low: image build from a workspace |
| 2 | Domain model and ports | Observation, change record v1, identity and time rules, ports, in-memory fakes with shared contract tests | 1; timestamp and envelope records | Low |
| 3 | Filesystem journal | layout, commit protocol, cursors, checkpoint in commit, recovery, `replaces`, verify; passes the contract tests | 2; format record | Medium: fsync cost, hard links and locks on Docker volumes, crash-injection tests |
| 4 | Walking skeleton | settings, lock, `RunSync`, suppression check, planner and loop, HTTP control routes, CLI, a fake source, all running in Docker | 3 | Low |
| 5 | Jira Cloud ingest | backfill and incremental, rate budget, normalizer, plain text, **rebuild equals ingest** | 4 | **High**: changelog, JQL, limits, comment history |
| 6 | Confluence Cloud ingest | pages and versions; extract `kwatz-atlassian` | 4, 5 | **High**: old version bodies |
| 7 | Git mirroring | code and wikis, ref movements, keep refs, commit records, patch ids | 4 | Medium: large repositories |
| 8 | GitHub API ingest | pull requests, issues, reviews, events, activity times | 7 | **High**: activity retention, rate limits |
| 9 | Redaction | select, dry run, rewrite, git, `redacted` records, rebuild command | 5 to 8 | **High**: git commit and tree removal |
| 10 | Completeness and scale | census, coverage report, full backfill soak, file-count and ripgrep measurements | 5 to 9 | Medium |

Phase 7 can run beside 5 and 6. Order rationale:

- The format (3) and a fake-source skeleton (4) come before any real upstream, because a format change after a
  multi-day backfill means doing it again.
- Jira is the first source because field-level history exercises the change model and the time rules hardest. Do a
  short Confluence version-body spike early anyway, since a bad answer changes scope.
- Redaction (9) comes before the full backfill (10): an organization's history will contain secrets. Its format hooks
  are in 3 and 4.
- Git sits before the GitHub API because pull request records refer to commits.

Milestone 2 then adds, on the same journal: the source-time index projection, time and item queries, replay, HTTP
read routes, MCP, default-branch equivalence, and the Data Center adapters.

## Open questions

- Is per-item, re-serialized JSON acceptable as "the raw payload as received"?
- Should ripgrep reach file contents (a checkout per default branch), or only commit metadata?
- Attachments were not mentioned in `PROJECT.md`. If wanted, store them by content hash outside the segments and
  decide before phase 5.
- Jira comment edit history is, as far as I know, not exposed; not checked.
- Segment thresholds, snapshot frequency, and compaction need measurements.

## Sources

- [Delta transaction protocol](https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md) (first part read)
- [Iceberg table specification](https://iceberg.apache.org/spec/) (part read)
- [Kafka log implementation](https://kafka.apache.org/42/implementation/log/)
- [Airbyte protocol](https://docs.airbyte.com/platform/understanding-airbyte/airbyte-protocol)
- [Maildir](https://cr.yp.to/proto/maildir.html) (through search results; the page fetch failed)
- [S3 conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html)
- [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html), [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html)
- [Bitemporal modeling](https://www.wikipedia.org/wiki/Bitemporal_model)
- [Crypto-shredding](https://verraes.net/2019/05/eventsourcing-patterns-throw-away-the-key/)
- [ripgrep](https://github.com/burntsushi/ripgrep) guide and FAQ (Context7)
- [Git documentation](https://github.com/git/htmldocs): fetch, patch-id, prune, cruft packs (Context7)
- [GitHub repository activity](https://docs.github.com/en/rest/repos/repos#list-repository-activities),
  [wikis](https://docs.github.com/en/communities/documenting-your-project-with-wikis/adding-or-editing-wiki-pages),
  [removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [Jira issues API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/) (page truncated on
  fetch; details come from search summaries, including [JRACLOUD-94906](https://jira.atlassian.com/browse/JRACLOUD-94906))
- [Confluence v2 versions](https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-version/) (search summary)
- [MCP Python SDK, ASGI](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/run/asgi.md) (Context7)
- [uv workspaces](https://github.com/astral-sh/uv/blob/main/docs/concepts/projects/workspaces.md),
  [import-linter](https://github.com/import-linter/import-linter/blob/main/docs/get_started/configure.md),
  [Whenever](https://github.com/ariebovenberg/whenever) (Context7)
- [Python 3.14 compression.zstd](https://docs.python.org/3.14/library/compression.zstd.html)

---
*Architecture research for: a local time-series mirror of Jira, Confluence, and GitHub*
*Researched: 2026-12-22*

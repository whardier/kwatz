# Feature Research

**Domain:** Local, time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub.com
**Researched:** 2026-12-22
**Confidence:** HIGH for the API inventory read from vendor specs and docs; MEDIUM for the feature categories

## How to read this

**Confidence levels.**

| Level | Meaning |
|-------|---------|
| HIGH | Read in the vendor's published OpenAPI spec, GraphQL schema, or documentation during this research |
| MEDIUM | Official but indirect (help article, issue tracker), observed by experiment, or a third-party tool's documented experience |
| LOW | Inference or recall. Not verified. Treat as a spike before relying on it |

These levels are a judgement about the source. The GSD `classify-confidence` seam rates any directly fetched page LOW,
including vendor documentation, so it was not used to tag the vendor facts here.

**Retrievability.**

| Mark | Meaning |
|------|---------|
| FULL | Past states or events can be fetched now |
| PART | Some history can be fetched; named gaps cannot |
| NOW | Only the current state can be fetched. History starts at Kwatz's first observation |
| NONE | Not available through the API at all |

**Source IDs** such as [J1] are listed under Sources.

## Headline findings for requirements

1. **Completeness can only be proved relative to what the credential can see and when Kwatz looked.** Every source
   silently filters by permission [J1][C1][A1]. A completeness claim has to name the identity, the scope, and the
   sweep time. HIGH.
2. **GitHub does record when a commit arrived on a branch.** The repository activity endpoint returns ref, before,
   after, type (including force push), actor, and a server timestamp [G3]. On public repositories the records reach
   back to 2023-03-07 and no further [G4]. GitHub documents no retention period. `.planning/PROJECT.md` says Git
   does not record this; that is true of Git, not of GitHub. HIGH for the endpoint, MEDIUM for the depth.
3. **A Confluence version number is not a stable key.** Deleting a version renumbers the later ones [C4]. HIGH.
4. **Jira comment bodies have no history.** Only the current text can be fetched [J1][J6][J7]. HIGH.
5. **No source offers a complete deletion feed.** Deletions are found by comparing inventories (a reconciliation
   sweep), with partial help from a few endpoints. HIGH.
6. **Webhooks need a reachable URL and still need polling behind them** [J3][G11]. For a local Docker service,
   polling is the design. HIGH.

## History inventory by source

### Jira Cloud (platform REST v3 and Software REST 1.0)

| Entity | History | What can be fetched, and what cannot | Conf. | Src |
|--------|---------|--------------------------------------|-------|-----|
| Issue field values | FULL | Per-issue changelog (paged, oldest first) or `changelog/bulkfetch` (up to 1,000 issues, optionally up to 10 field IDs). Each entry has author, `created`, and items with `field`, `fieldId`, `from`, `fromString`, `to`, `toString` | HIGH | J1 |
| Initial issue state | PART | The changelog holds changes. The state at creation has to be derived by walking back from the current issue | MEDIUM | J1 (inferred) |
| Long text diffs in changelog | unknown | Whether old description text is returned complete and in what markup is not stated. Test on a real site | LOW | - |
| `expand=changelog` | PART | Returns recent entries only. Do not use it for backfill | HIGH | J1 |
| Comments | NOW | Current body, `created`, `updated`, `author`, `updateAuthor`. No version or history endpoint. Deleted comments disappear | HIGH | J1, J6, J7 |
| Worklogs | NOW plus deletion feed | Per-issue list. `worklog/updated` and `worklog/deleted` give IDs and times since a timestamp, 1,000 a page, excluding the last minute. Previous values are not returned | HIGH | J1 |
| Attachments | PART | Metadata (`created`, `author`, `size`) and content download. No update or version concept. Content of a deleted attachment is gone (MEDIUM) | HIGH | J1 |
| Issue links | PART | Current links on the issue. A link object has no timestamp. Add and remove times come only from changelog entries (MEDIUM) | HIGH | J1 |
| Sprints and boards | NOW | Sprint has `state`, `startDate`, `endDate`, `completeDate`, `goal`, and no history. Membership changes show in the issue changelog (MEDIUM). Several board and sprint issue listings are marked deprecated and being removed | HIGH | J2 |
| Projects, fields, statuses | NOW | Current metadata. Projects carry `archived` and `deleted` flags; a trashed-fields listing exists. Renames are not dated | HIGH | J1 |
| Moves | PART | Issue ID stays, key changes. A lookup by the old key finds the moved issue (HIGH). The key change appears in issue history (MEDIUM) | - | J1, J8 |
| Deletions | NONE | No deleted-issue listing. Search simply stops returning the issue. A `jira:issue_deleted` webhook exists. A deleted issue cannot be restored without a backup | HIGH | J1, J3, J9 |
| Archived | - | Archived projects are left out of search unless `includeArchivedProjects` is set. Absence is not deletion | HIGH | J1 |

**Incremental sync.** `GET`/`POST /rest/api/3/search/jql` with token paging; the query must be bounded; default
result is IDs only, up to 5,000 per page. Then `issue/bulkfetch` (100 issues, 1,000 under conditions). The old
`/search` endpoints are being removed [J1]. HIGH.

- Search is eventually consistent, from seconds to minutes; `reconcileIssues` covers at most 50 IDs [J4]. HIGH.
- Date strings in JQL are read in the account's configured time zone, to the minute. JQL also accepts epoch
  milliseconds, which avoids the time zone [J5]. HIGH. A widely used connector fixed data gaps this way [A1].
- Which changes move `updated` (comment edit, comment delete, link, worklog) is not documented. LOW: spike it,
  because it decides whether comment edits can be seen at all.

**Webhooks.** At-least-once, up to five retries. API-token clients cannot register them by REST (Connect and OAuth
apps only; an admin can create them by hand); REST-registered ones expire after 30 days [J1][J3]. HIGH.

**Rate limits.** API-token traffic is not under the points quota; per-second burst limits apply (documented
defaults for GET: 100 paid, 25 free, per endpoint). OAuth apps also have an hourly points quota. HTTP 429 with
`Retry-After`, `X-RateLimit-*`, and `RateLimit-Reason` [J10]. HIGH.

**Credentials.** API tokens now expire after at most one year; scoped tokens use a different base URL
(`api.atlassian.com/ex/jira/{cloudId}`) [A2]. HIGH.

### Confluence Cloud (REST v2, plus v1 for CQL and audit)

| Entity | History | What can be fetched, and what cannot | Conf. | Src |
|--------|---------|--------------------------------------|-------|-----|
| Page bodies | FULL, except deleted versions | `/pages/{id}/versions` accepts `body-format` and lists each version with `createdAt`, `authorId`, `message`, `minorEdit`; `/pages/{id}?version=N` fetches one | HIGH | C1 |
| Deleted versions | NONE | Deletion is permanent and the remaining versions are renumbered | HIGH | C4 |
| Blog posts | FULL, same exception | Same version endpoints | HIGH | C1 |
| Footer and inline comments | FULL for body edits | Each has a versions endpoint. Inline resolution carries only the last modifier and time | HIGH | C1 |
| Attachments | FULL metadata | Attachment version listing. Whether every old version's bytes download is not verified (LOW) | HIGH | C1 |
| Labels | NOW | A label is `id`, `name`, `prefix`. No time, no author | HIGH | C1 |
| Spaces, properties | NOW | Current metadata only. Space status: current, archived, trashed | HIGH | C1 |
| Page moves and reordering | NOW | `parentId`, `spaceId`, `position` are current values. Whether a move makes a version is not documented (LOW) | - | C1 |
| Trash | PART | `status` filter accepts `trashed` and `deleted` on pages. Delete moves to trash; restore is possible; purge removes the page with all versions and attachments | HIGH | C1, C5 |
| Purged content | NONE | Visible only as an ID that is no longer returned | HIGH | C5 |
| Audit log | PART | v1 `/audit` needs the Confluence administrator permission. Which content events it records was not checked | HIGH | C2 |
| Live docs, whiteboards, databases, folders | unknown | Pages carry a `subtype`. Version behaviour of live docs, and content retrieval for whiteboards and databases, were not checked | LOW | C1 |

**Incremental sync.** v2 listings for pages, blog posts, footer comments, inline comments, and attachments sort by
`-modified-date` with cursor paging, up to 250 a page [C1]. HIGH. There is no `since` parameter, so ingest reads
newest first until it passes its checkpoint, with an overlap. CQL `lastModified` is minute-precision in the
account's time zone [C3]. HIGH. A new comment does not edit the page, so comments need their own listing (LOW).

**v1 versus v2.** The current v1 spec no longer lists the old get-content and content-version operations. Build on
v2; use v1 for CQL search and audit [C1][C2]. HIGH.

**Rate limits.** Same model as Jira: API-token traffic keeps burst limits; OAuth apps have points; 429 with
`Retry-After` and `RateLimit-Reason` [C6]. HIGH.

### GitHub.com (Git protocol, REST, GraphQL)

| Entity | History | What can be fetched, and what cannot | Conf. | Src |
|--------|---------|--------------------------------------|-------|-----|
| Commits on current branches and tags | FULL | By Git fetch. Author and committer dates are set by the client, so they are source claims | HIGH | G1 (dates: Git design) |
| Commit push time | NONE per commit | GraphQL `pushedDate` was removed in 2023 | HIGH | G1 |
| Ref movement | PART | Activity endpoint: push, force push, branch creation and deletion, PR merge, merge queue merge, with before, after, ref, time, actor. Needs Contents read | HIGH | G3 |
| Depth of activity records | PART | Observed floor 2023-03-07 on several old public repositories; younger repositories start at creation. Retention undocumented | MEDIUM | G4 |
| Events API | PART | At most 300 events, 30 days, latency 30 seconds to 6 hours. Since October 2025 push events carry no commit list. A supplement only | HIGH | G2, G5 |
| Audit log Git events | PART | Kept 7 days; Enterprise | HIGH | G6 |
| Commits dropped by a force push | PART | Old heads are named by activity and PR force-push events. PR heads stay under `refs/pull/N/head`. GitHub warns old commits may remain reachable by hash; fetching them is not promised | MEDIUM | G7, G8 |
| Recreated default branch | detectable | Force push or delete-and-create activity; new head not descended from old; changed root commits | MEDIUM | G3 (inferred) |
| Pull requests | PART | Current state plus timeline. GraphQL gives `HeadRefForcePushedEvent` and `BaseRefForcePushedEvent` with before and after commits, and `BaseRefChangedEvent` with old and new base name. REST PR commit list stops at 250 | HIGH | G1, G9 |
| Reviews | NOW by REST | REST reviews have `submitted_at` and no `updated_at`. Edits show only through GraphQL | HIGH | G1, G10 |
| Issue and PR timeline | FULL for listed event types | Labels, assignment, state, rename, transfer, cross-reference, deleted comment (who and when, not the text) | HIGH | G1 |
| Body and comment edit history | PART | GraphQL `userContentEdits` on issues, PRs, comments, reviews, review comments, commit comments, discussions, with `editedAt`, `editor`, `diff`, `deletedAt`. REST has none. Anyone with write access can erase the content of a revision | HIGH | G1, G12 |
| What `diff` contains | unknown | The schema calls it a summary of the changes. Whether it is the full prior text needs a test. This decides how good GitHub edit history is | LOW | G1 |
| Issue transfer and deletion | PART | 301 when transferred, 410 when deleted with read access, 404 without. No deleted-issue listing | HIGH | G13 |
| Wiki | FULL by Git, NONE by API | A separate repository, `<repo>.wiki.git`. The GraphQL schema has no wiki page types. No push times found for wikis (MEDIUM) | HIGH | G1, G14 |
| Releases | NOW | List endpoint; drafts visible only with push access; tags without a release are not listed | HIGH | G15 |
| Discussions | PART | GraphQL only; `updatedAt` ordering and edit history | HIGH | G1 |
| Uploaded images and files in bodies | NOW | Not API objects. Fine-grained and App tokens cannot download some of them from private repositories | MEDIUM | T3 |

**Incremental sync.** Git fetch for commits and wikis. Repository-wide `since` exists on issues, issue comments, and
PR review comments. The PR list has no `since`: sort by updated and stop at the checkpoint [G10][G16]. HIGH. A
cross-reference from elsewhere does not move an issue's `updated_at`, so timelines can change unnoticed [T3]. MEDIUM.

**Rate limits** [G17][G18][G19]. HIGH.

- REST: 5,000 requests an hour for a user (15,000 for some Enterprise Cloud apps). GraphQL: 5,000 points an hour.
- Secondary: 100 concurrent requests; 900 points a minute REST, 2,000 GraphQL; CPU-time limits. GitHub asks for
  serial requests.
- Signals: `x-ratelimit-remaining`, `x-ratelimit-reset`, `retry-after`. A `304` to an authorized conditional request
  does not count.

**Webhooks.** No automatic redelivery; manual redelivery for 3 days; payloads over 25 MB are not sent; push payloads
list at most 2,048 commits [G11][G20]. HIGH.

## Feature Landscape

Milestone: **M1** = Mirror (write side), **M2** = Access (read side). IDs are for dependencies below.

### Table Stakes (Users Expect These)

| ID | Feature | M | Why Expected | Complexity | Notes |
|----|---------|---|--------------|------------|-------|
| T1 | Scope configuration with explicit include and exclude | 1 | Nothing runs without it | LOW | A new scope must backfill itself. A popular connector does not do this [A3] |
| T2 | Credential preflight ("doctor") | 1 | Permission gaps look like empty data | MEDIUM | Report identity, visible projects, spaces, repos, missing permissions, token expiry |
| T3 | Append-only journal with observed time and source time, raw and normalized | 1 | The product | HIGH | Atomic, crash-safe writes; torn tail recovery; format version from day one |
| T4 | Resumable backfill with checkpoints per scope and stream | 1 | Organization-scale backfill runs for days | HIGH | Advance a checkpoint only after its records are durable |
| T5 | Incremental sync with overlap window and de-duplication | 1 | Eventual consistency and minute-precision filters drop records otherwise | MEDIUM | Re-observing unchanged content must add nothing |
| T6 | Stable record identity | 1 | Needed for T5, T7, T9 | MEDIUM | Immutable IDs, never Jira keys, names, or Confluence version numbers |
| T7 | Deletion and disappearance detection by reconciliation sweep | 1 | A mirror that never forgets upstream deletions is wrong | HIGH | Record "no longer visible" with cause unknown unless proved. Never infer deletion from one failed or partial listing |
| T8 | Rate-limit handling per upstream | 1 | Backfill is bounded by limits | MEDIUM | Honour headers; serial GitHub requests; conditional requests; share budget between backfill and incremental |
| T9 | Redaction that survives re-ingest | 1 | Required by PROJECT.md | HIGH | Covers raw, normalized, and any copy. Needs a suppression list or the next sync restores the content. Git objects need their own answer |
| T10 | Scheduler in the single-writer server | 1 | Mirrors must stay current unattended | MEDIUM | No overlapping runs of a scope; manual trigger; pause |
| T11 | Failure isolation with a recorded gap ledger | 1 | One bad item must not stop a run | MEDIUM | Every skip is recorded and retried. One connector logs and skips HTTP 400 and still finishes successfully [A1] |
| T12 | Status through the CLI | 1 | Long jobs need progress and lag | MEDIUM | Per scope: checkpoint, last success, lag, errors, remaining budget |
| T13 | Journal verify | 1 | Trust in flat files | LOW | Check checksums, sequence, and raw-to-normalized consistency |
| T14 | Rebuild normalized records from raw | 1 | The change model will change | MEDIUM | Offline, no upstream calls |
| T15 | Plain-text layout usable with ripgrep | 1 | Required by PROJECT.md | LOW | Constrains compression and escaping choices in T3 |
| T16 | Docker image and CLI through Docker | 1 | Primary run target | LOW | Volume for the store; secrets kept out of the journal and logs |
| T17 | Query by scope and time range, by either clock | 2 | The reason to read | MEDIUM | Needs the source-time index |
| T18 | Cursor-based "everything since my last visit" replay | 2 | Stated consumer need | LOW on T3 | Opaque cursor over observation order; redaction must be visible to consumers |
| T19 | Item query: what is in range and how much, without content | 2 | Lets a caller size a pull | MEDIUM | Counts and byte sizes per item; token estimates help agents |
| T20 | Read one item with its history | 2 | Every query leads here | MEDIUM | Current or last known state plus ordered changes |
| T21 | HTTP API, MCP server, CLI with bounded, paged results | 2 | Three stated doors | MEDIUM | MCP tools are narrower, per PROJECT.md |

### Differentiators (Competitive Advantage)

| ID | Feature | M | Value Proposition | Complexity | Notes |
|----|---------|---|-------------------|------------|-------|
| D1 | Coverage manifest: what was enumerated, when, by which identity, and what is missing | 1 | The Core Value. None of the surveyed tools documents one | HIGH | Sweep records written into the journal; upstream counts beside held counts; known gaps from T11. Jira counts are approximate [J1] |
| D2 | Provenance on every change: recorded upstream, observed by Kwatz, or derived | 1 | A consumer knows how much to trust a time or a value | MEDIUM | Also marks "history begins at first observation" for NOW entities |
| D3 | Full upstream history backfill, not only current state | 1 | Jira changelog, Confluence versions, GitHub timeline | HIGH | Cannot be added cheaply later for large sites |
| D4 | GitHub ref journal: activity endpoint backfill plus a ref snapshot each sync | 1 | Recovers when commits reached branches, and survives force pushes | MEDIUM | Keep local refs to old heads so Git does not prune them. Visit-plus-full-snapshot is Software Heritage's model [T5] |
| D5 | Edit history capture (GitHub `userContentEdits`, Confluence comment versions) | 1 | Most mirrors keep only the latest text | MEDIUM | GitHub value depends on the `diff` spike |
| D6 | Deletion keeps the content; redaction removes it | 1 | Two different intents, both explicit | LOW on T7, T9 | Same idea as XTDB history versus `ERASE` [T8] |
| D7 | One change model and one observation order across three sources | 1 | One cursor covers everything | HIGH | Raw per source, normalized shared. DevLake layers raw, tool, and domain data similarly [T6] |
| D8 | Cost estimate and dry run before backfill | 1 | Says how long days-long work will take | LOW | Counts, expected requests, budget |
| D9 | Completeness statement returned with query results | 2 | Turns D1 into something a caller sees | MEDIUM | "Covered through time T for these scopes, with these gaps" |
| D10 | State of an item or scope as of a time | 2 | Expected of bitemporal stores | HIGH | Not in the PROJECT.md list. Ask before adding |
| D11 | Rewrite detection and common-content de-duplication | 2 | Already in PROJECT.md | HIGH | Depends on D4 data captured in M1 |

### Anti-Features (Commonly Requested, Often Problematic)

Out of scope by `.planning/PROJECT.md`. Listed so they are not re-proposed.

| Anti-Feature | Why Requested | Status in PROJECT.md | Alternative |
|--------------|---------------|----------------------|-------------|
| Summarization windows | Smaller agent context | Out; undecided owner | T19 sizes, consumer summarizes |
| Trajectory and requirements analysis | The reason the mirror exists | Out; a consumer's job | T18 replay |
| Synthesis agents | Answers instead of data | Out; later milestone | MCP tools over raw history |
| Indexing and search beyond the source-time index | Better retrieval | Out for now | T15 ripgrep |
| Authentication and authorization | Sharing the service | Out; local only | Bind locally |
| Data Center testing | Some sites run it | Out; adapters exist untested | Cloud only |

Recommended against by this research.

| Anti-Feature | Why Requested | Why Problematic | Alternative |
|--------------|---------------|-----------------|-------------|
| Webhook receiver as the sync method | Near-real-time | Needs a public URL; lossy; Jira registration limits; polling still required | Scheduled polling; webhooks later as hints |
| Events API as GitHub history | Looks like a feed | 30 days, 300 events, delayed, trimmed | Activity endpoint, Git, timelines |
| Snapshot-and-overwrite sync | Simple | Destroys history, the point of the product | Append observations |
| Writing back or restoring to upstream | Backup tools offer it | Needs write scopes; large surface | Read-only credentials |
| Generic connector plugin framework | More sources later | Three known sources differ too much | Three libraries behind core ports |
| Embedding Airbyte, Fivetran, or Singer taps as the ingest engine | Ready connectors | Row-oriented current state; weak history and deletion handling; Airbyte's Confluence source is full refresh only [A4] | Own adapters; read theirs for edge cases |
| Rendered HTML as the stored form | Readable | Derived, changes when rendering changes | Store source representations; render on read |

## Feature Dependencies

```
T1 config -> T2 preflight -> T4 backfill
T3 journal -> T4, T5, T7, T9, T13, T14, T15, T18
T6 identity -> T5, T7, T9, T14
T8 rate limits -> T4, T5, T7
T10 single-writer scheduler -> T5, T7
T4 + T5 -> T7 reconciliation -> D1 coverage manifest -> D9
T11 gap ledger -> D1
D2 provenance -> T3 (field in the record from the first write)
D4 ref journal -> D11
T3 -> source-time index -> T17 -> T19, T20 -> T21
T18 -> T3 and T9 (redaction events in the stream)

T9 redaction  conflicts with  a strictly append-only journal, unless the format allows content removal
T15 ripgrep   conflicts with  compressed or packed journal files
T5 overlap    conflicts with  append-only, unless T6 de-duplicates
```

### Dependency Notes

- **D2 and T6 belong in the record schema before the first ingest.** Adding them later means a re-ingest, and NOW
  history cannot be re-observed.
- **T9 shapes T3.** Decide how content is removed from an append-only layout before fixing the layout.
- **T7 needs a full inventory pass.** Its cost in rate budget competes with incremental sync; schedule it apart and
  less often.
- **D4 should start with the first GitHub ingest.** The activity window is finite in an unknown way.

## MVP Definition

### Launch With (v1: Milestone 1, Mirror)

Suggested order inside the milestone:

- [ ] Spikes first: GitHub `userContentEdits.diff`; what moves Jira `updated`; Jira changelog long-text fidelity;
      Confluence move and live-doc versioning
- [ ] Journal, record identity, provenance, redaction design (T3, T6, D2, T9)
- [ ] Configuration, preflight, server with single writer, CLI status (T1, T2, T10, T12, T16)
- [ ] One source end to end with resumable backfill, incremental sync, rate limits, gap ledger (T4, T5, T8, T11)
- [ ] The other two sources, with full history (D3, D4, D5, D7)
- [ ] Reconciliation and coverage manifest (T7, D1)
- [ ] Verify, rebuild, dry run (T13, T14, D8)

### Add After Validation (v1.x: Milestone 2, Access)

- [ ] Source-time index, time-range and item queries (T17, T19, T20)
- [ ] Replay and cursors (T18)
- [ ] HTTP API, MCP, CLI read commands (T21)
- [ ] Completeness statement and rewrite de-duplication (D9, D11)

### Future Consideration (v2+)

- [ ] As-of reconstruction (D10), if a consumer asks
- [ ] Webhooks as change hints, if polling lag matters
- [ ] Indexing, search, and synthesis: already later work in PROJECT.md

## Scope questions requirements must answer

The Core Value says "everything"; the Active list is narrower. Each item below is in or out, not both.

| Item | In Active list? | Recommendation |
|------|-----------------|----------------|
| Confluence footer and inline comments | No | In for M1: versioned, and most discussion lives there |
| Confluence blog posts | No | In for M1: same endpoints as pages |
| Jira worklogs, sprint metadata | No | In for M1: small; sprint state is lost if not observed |
| Attachment metadata (all sources) | No | In for M1 |
| Attachment bytes | No | Decide explicitly; storage and budget cost is large. Upstream deletion loses them |
| Labels, space and project metadata | No | In for M1: current-only, so observation must start early |
| GitHub releases | No | In for M1: small |
| GitHub discussions | No | Decide explicitly |
| Git LFS content, images uploaded into bodies | No | Defer, and record as a known gap in D1 |

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| T3, T6, D2 journal, identity, provenance | HIGH | HIGH | P1 |
| T4, T5, T8 backfill, incremental, limits | HIGH | HIGH | P1 |
| D3 upstream history | HIGH | HIGH | P1 |
| T7, D1 reconciliation and coverage | HIGH | HIGH | P1 |
| D4 ref journal | HIGH | MEDIUM | P1 |
| T9 redaction | MEDIUM | HIGH | P1 (stated requirement) |
| T2, T11, T12 preflight, gaps, status | HIGH | MEDIUM | P1 |
| T13, T14, D8 verify, rebuild, dry run | MEDIUM | LOW | P2 |
| D5 edit history | MEDIUM | MEDIUM | P2 |
| T17 to T21 read side | HIGH | MEDIUM | P1 in M2 |
| D10 as-of state | MEDIUM | HIGH | P3 |

**Priority key:** P1 must have for its milestone; P2 should have; P3 later.

## Competitor Feature Analysis

| Tool | What it does well | Gap for this goal | Our Approach |
|------|-------------------|-------------------|--------------|
| Airbyte [A1][A3][A4] | Cursor state, checkpoints, lookback window, Jira changelog stream | Confluence full refresh only; new repos not back-filled; incremental Jira streams default to two years; some errors skipped | Take checkpoint and lookback ideas |
| Fivetran [T1][T2] | History mode keeps row versions; Jira deletes via webhooks | Deletes made before capture was enabled are missed; hosted; delete capture needs admin permission (MEDIUM) | Backfill upstream history; reconcile without admin |
| Apache DevLake [T6] | Keeps raw API responses, then tool and domain layers | Built for engineering metrics | Same raw-then-normalized split, journaled |
| Meltano `tap-jira` [T7] | Configurable JQL and fields | Extraction only | Read for API handling |
| python-github-backup [T3] | Issues, PRs, wikis, timelines, attachments; per-resource checkpoints | GitHub only; files hold latest state; warns errors can leave holes | Borrow its token and cross-reference edge cases |
| ghorg [T4] | Bulk `git clone --mirror` with wikis | Git only; no observation history | Mirror clone plus ref journal |
| GH Archive [T9] | Hourly public event archives | Public events only | Not usable for private organizations |
| Software Heritage [T5] | Each visit records a full snapshot of refs | Source code only | Adopt the visit and snapshot idea |
| Jira and Confluence native export or backup | Restores a site | A point-in-time copy, not a change series (MEDIUM) | Not a substitute |
| XTDB [T8] | Two time axes and `ERASE` | A database, and PROJECT.md starts on flat files | Borrow the model: source time, observed time, explicit erase |

## Sources

**Jira**

- [J1] Platform REST v3 spec: https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json
  (reference: https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/)
- [J2] Software REST spec: https://developer.atlassian.com/cloud/jira/software/swagger.v3.json
- [J3] https://developer.atlassian.com/cloud/jira/platform/webhooks/
- [J4] https://developer.atlassian.com/cloud/jira/platform/search-and-reconcile/
- [J5] https://support.atlassian.com/jira-software-cloud/docs/jql-fields/
- [J6] https://jira.atlassian.com/browse/JRACLOUD-12400 (comment change history, Won't Fix)
- [J7] https://jira.atlassian.com/browse/JRACLOUD-94821 (track comment edits and deletions, open)
- [J8] https://support.atlassian.com/automation/kb/how-to-store-the-old-issue-key-when-an-issue-is-moved-from-one-project-to/
- [J9] https://support.atlassian.com/jira/kb/restore-deleted-work-items-in-jira-cloud-using-local-backup-files/
- [J10] https://developer.atlassian.com/cloud/jira/platform/rate-limiting/

**Confluence**

- [C1] REST v2 spec: https://developer.atlassian.com/cloud/confluence/openapi-v2.v3.json
- [C2] REST v1 spec: https://developer.atlassian.com/cloud/confluence/swagger.v3.json
- [C3] https://developer.atlassian.com/cloud/confluence/advanced-searching-using-cql/
- [C4] https://support.atlassian.com/confluence-cloud/docs/create-edit-and-publish-a-page/
- [C5] https://support.atlassian.com/confluence-cloud/docs/delete-restore-or-purge-a-page/
- [C6] https://developer.atlassian.com/cloud/confluence/rate-limiting/

**GitHub**

- [G1] GraphQL public schema: https://docs.github.com/public/fpt/schema.docs.graphql
- [G2] https://docs.github.com/en/rest/activity/events
- [G3] https://docs.github.com/en/rest/repos/repos#list-repository-activities
- [G4] Experiment, 2026-12-22: anonymous `GET /repos/{repo}/activity?direction=asc` on `python/cpython`,
  `python/peps`, `django/django`, `torvalds/linux` (all start 2023-03-07) and `astral-sh/uv` (starts 2023-10-04)
- [G5] https://github.blog/changelog/2025-08-08-upcoming-changes-to-github-events-api-payloads/
- [G6] https://docs.github.com/en/enterprise-cloud@latest/admin/monitoring-activity-in-your-enterprise/reviewing-audit-logs-for-your-enterprise/about-the-audit-log-for-your-enterprise
- [G7] https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- [G8] https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally
- [G9] https://docs.github.com/en/rest/pulls/pulls#list-commits-on-a-pull-request
- [G10] https://docs.github.com/en/rest/pulls/reviews and https://docs.github.com/en/rest/pulls/pulls
- [G11] https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries and
  https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/redelivering-webhooks
- [G12] https://docs.github.com/en/communities/moderating-comments-and-conversations/tracking-changes-in-a-comment
- [G13] https://docs.github.com/en/rest/issues/issues#get-an-issue
- [G14] https://docs.github.com/en/communities/documenting-your-project-with-wikis/adding-or-editing-wiki-pages
- [G15] https://docs.github.com/en/rest/releases/releases
- [G16] https://docs.github.com/en/rest/issues/issues , https://docs.github.com/en/rest/issues/comments ,
  https://docs.github.com/en/rest/pulls/comments
- [G17] https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- [G18] https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- [G19] https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- [G20] https://docs.github.com/en/webhooks/webhook-events-and-payloads

**Comparable tools and shared**

- [A1] https://github.com/airbytehq/airbyte/blob/master/docs/integrations/sources/jira.md
- [A2] https://support.atlassian.com/atlassian-account/docs/manage-api-tokens-for-your-atlassian-account/
- [A3] https://github.com/airbytehq/airbyte/blob/master/docs/integrations/sources/github.md
- [A4] https://github.com/airbytehq/airbyte/blob/master/docs/integrations/sources/confluence.md
- [T1] https://fivetran.com/docs/core-concepts/sync-modes/history-mode
- [T2] https://fivetran.com/docs/connectors/applications/jira/changelog (read through search results)
- [T3] https://github.com/josegonzalez/python-github-backup
- [T4] https://github.com/gabrie30/ghorg
- [T5] https://docs.softwareheritage.org/devel/swh-model/data-model.html
- [T6] https://devlake.apache.org/docs/Overview/Architecture/
- [T7] https://github.com/MeltanoLabs/tap-jira
- [T8] XTDB documentation through Context7 (`/xtdb/xtdb`)
- [T9] https://www.gharchive.org/

---
*Feature research for: local time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub*
*Researched: 2026-12-22*

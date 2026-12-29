# Requirements: Kwatz

**Defined:** 2026-12-22
**Core Value:** Everything from the configured Jira projects, Confluence spaces, and GitHub repositories is held
locally, complete and current, organized by time, so that a query's completeness can be proved instead of trusted.

## v1 Requirements

Requirements for milestone 1, Mirror (the write side). Each maps to one roadmap phase, except WORK-05, which is listed
under two (see [Traceability](#traceability)).

### Workspace

- [ ] **WORK-01**: The repository is a uv workspace with `kwatz-core` and one package per ingest source, storage
      backend, server, and CLI, and `uv sync` builds it from a clean clone
- [ ] **WORK-02**: Import contracts fail the build when a layer or package imports one it must not
- [ ] **WORK-03**: Lint, format, type check, and tests run from one documented command and from the commit hooks
- [ ] **WORK-04**: Git LFS is installed in the repository, the project image is stored through it under
      `docs/assets/`, and the LFS hooks and the prek hooks both run
- [ ] **WORK-05**: Outbound HTTP in Kwatz's own code uses aiohttp. This is a preference with no tool enforcing it; a
      direct dependency that needs `httpx` or `httpx2` is weighed before it is taken

### Configuration

- [ ] **CONF-01**: An operator lists sources and scopes (Jira projects, Confluence spaces, GitHub repositories),
      with includes and excludes, in a configuration file with a published schema
- [ ] **CONF-02**: Secrets come from the environment only and never appear in the configuration file, the journal,
      or the logs
- [ ] **CONF-03**: The server refuses to start on invalid configuration and names the field at fault
- [ ] **CONF-04**: An operator sets a default time zone, used only for a source value that has no offset
- [ ] **CONF-05**: A proxy can be configured for outbound requests

### Journal

- [ ] **JRNL-01**: Observations are written to immutable JSON Lines segments in a directory layout by source and
      scope that also maps onto object storage
- [ ] **JRNL-02**: A batch becomes visible only when its commit marker is published, and the ingest checkpoint is
      part of that commit
- [ ] **JRNL-03**: After a crash or kill, startup recovery removes unpublished work and the journal verifies clean
- [ ] **JRNL-04**: Every observation has a sequence number assigned by the single writer, which is the journal's
      order and a consumer's cursor
- [ ] **JRNL-05**: The raw payload is stored as the bytes received
- [ ] **JRNL-06**: A normalized change record is derived from each raw payload, carries a format version, and can be
      rebuilt from raw with the same identity
- [ ] **JRNL-07**: A change's identity is a stable key built from the source's immutable IDs, so backfill and
      incremental runs do not produce duplicates
- [ ] **JRNL-08**: Every change is marked as recorded by the source, observed by Kwatz, or derived
- [ ] **JRNL-09**: Journal files are uncompressed plain text, and a plain-text form of rich content (such as Jira
      and Confluence document bodies) is kept so that ripgrep finds phrases in it
- [ ] **JRNL-10**: Binary content such as attachments is stored beside the journal and referred to from it
- [ ] **JRNL-11**: A verify command checks the journal's integrity and reports what it finds

### Time

- [ ] **TIME-01**: Every record carries the time the change happened at the source and the time Kwatz observed it
- [ ] **TIME-02**: Every timestamp Kwatz holds, stores, and indexes is in UTC, written in the RFC 9557 format as
      `+00:00[UTC]`; the source's original offset is not kept in normalized records and remains only in the raw payload
- [ ] **TIME-03**: When a later ingest reports an earlier source time for something, the earlier time wins, without
      rewriting what was already published
- [ ] **TIME-04**: Queries sent to a source that filters by date account for the time zone that source applies

### Redaction

- [ ] **RDCT-01**: An operator can redact content, which removes it from raw payloads, normalized records, the
      plain-text form, and stored binary content
- [ ] **RDCT-02**: Redacted content does not return on a later ingest
- [ ] **RDCT-03**: Nothing is overwritten or removed except by redaction, and each redaction leaves a record of
      what was removed, when, and why
- [ ] **RDCT-04**: Redaction of content held in a mirrored Git repository is supported as far as research shows is
      feasible, and its limits are documented
- [ ] **RDCT-05**: An item that disappears upstream is recorded as no longer visible and its content is kept

### Server

- [ ] **SRV-01**: A server runs continuously in Docker and is the only writer to the store, enforced by a lock that
      stops a second writer from starting
- [ ] **SRV-02**: The server publishes on the loopback interface by default and rejects requests from unexpected
      hosts or origins
- [ ] **SRV-03**: The server reports its health and readiness
- [ ] **SRV-04**: The store survives a container restart and is readable from the host with ripgrep

### Run control

- [ ] **RUN-01**: A backfill resumes from its checkpoint after an interruption without repeating finished work
- [ ] **RUN-02**: The server schedules incremental ingest for each scope, with an overlap window so that nothing
      is missed between runs
- [ ] **RUN-03**: Each source's rate limits are honored from its response headers, and a run waits instead of failing
- [ ] **RUN-04**: A failure in one scope or stream does not stop the others, and each gap is recorded
- [ ] **RUN-05**: A reconciliation sweep compares a fresh inventory with what is held, to find removals
- [ ] **RUN-06**: A sudden mass disappearance or an empty result where content is expected stops the run and is
      reported, instead of being recorded as deletion
- [ ] **RUN-07**: A preflight check reports the identity each credential belongs to, what it can see, and when it
      expires
- [ ] **RUN-08**: Each run records what it enumerated, by which identity, when, and what is missing
- [ ] **RUN-09**: An operator can estimate the cost of a backfill before starting it

### Git

- [ ] **GIT-01**: Every branch and tag of each configured repository, and each repository's wiki, is mirrored
      locally and kept current
- [ ] **GIT-02**: Commits replaced by a force push are kept and stay reachable
- [ ] **GIT-03**: Every movement of a branch is journaled, including force pushes, creation, and deletion, and a
      rewritten default branch is marked as a new epoch
- [ ] **GIT-04**: GitHub's record of when pushes happened is captured from the first ingest onward
- [ ] **GIT-05**: A working copy of every branch is kept on disk and kept current
- [ ] **GIT-06**: Commit records are broken out per branch as plain text and include the code change

### GitHub

- [ ] **GH-01**: All pull requests are ingested with their metadata, commits, and timeline events
- [ ] **GH-02**: Pull request reviews and review threads are ingested
- [ ] **GH-03**: All issues are ingested with their comments and timeline events
- [ ] **GH-04**: Releases are ingested
- [ ] **GH-05**: Kwatz authenticates with either a personal access token or a GitHub App
- [ ] **GH-06**: GitHub is read through its REST API only

### Jira

- [ ] **JIRA-01**: Issues in the configured projects are ingested with all fields
- [ ] **JIRA-02**: Each issue's field history is ingested as individual changes with their source times
- [ ] **JIRA-03**: Comments and issue links are ingested
- [ ] **JIRA-04**: Worklogs are ingested, including their deletions
- [ ] **JIRA-05**: Sprints and boards are ingested
- [ ] **JIRA-06**: Attachments are ingested with their metadata and their bytes
- [ ] **JIRA-07**: What Jira exposes as development information for an issue (linked branches, commits, and pull
      requests) is discovered against a real site, and ingested as far as it proves reliable

### Confluence

- [ ] **CNFL-01**: Pages in the configured spaces are ingested with their current content
- [ ] **CNFL-02**: Every surviving historical version of each page is ingested, identified by something more stable
      than its version number
- [ ] **CNFL-03**: Blog posts are ingested with their versions
- [ ] **CNFL-04**: Page and inline comments are ingested
- [ ] **CNFL-05**: Attachments are ingested with their metadata and their bytes

### CLI

- [ ] **CLI-01**: An operator can start, stop, and resume ingest for a scope from the command line
- [ ] **CLI-02**: An operator can see status for each scope: checkpoint, last success, lag, errors, and remaining
      rate-limit budget
- [ ] **CLI-03**: The CLI works through the server and never writes to the store itself
- [ ] **CLI-04**: The CLI runs through Docker as well as directly

### Documentation

- [ ] **DOCS-01**: The README is updated in every phase and shows the project image
- [ ] **DOCS-02**: Each decision that outlives its phase is recorded in `knowledge/decisions/`
- [ ] **DOCS-03**: The journal's on-disk layout is documented well enough to search it with ripgrep

## v2 Requirements

Deferred. Tracked, and not in the milestone 1 roadmap.

### Access (milestone 2)

- **QRY-01**: A caller asks what changed in a scope between two times
- **QRY-02**: A caller asks what is in scope for a time range, and how much, without pulling the content
- **QRY-03**: A consumer replays changes in order from a cursor, including what was learned since its last visit
- **QRY-04**: Results come with a statement of how complete they are
- **QRY-05**: A source-time index over the journal, in UTC, serves range queries
- **API-01**: An HTTP API over the queries, with bounded, paged results
- **API-02**: A range request may name a time zone, and the results then carry their timestamps converted to that
  zone, in the RFC 9557 format with the offset and the zone name; without one they are in UTC. This holds for the HTTP
  API, the MCP tools, and the CLI read commands
- **MCP-01**: An MCP server with its own narrower tools, limits, and descriptions, written in the project as a
  thin implementation without FastAPI-MCP or the official MCP SDK
- **CLI-05**: Read commands in the CLI
- **GIT-07**: Common content is found and de-duplicated across a rewritten default branch
- **DC-01**: Jira and Confluence Data Center adapters exist, marked untested

### Later

- **GH-07**: Edit history of issue, pull request, and comment text
- **GH-08**: GitHub Discussions
- **GIT-08**: Git LFS content of mirrored repositories
- **QRY-06**: The state of an item as of a given time
- **STOR-01**: An embedded database, a database server, and object storage as storage backends
- **IDX-01**: Indexing and search expansion
- **SYN-01**: Synthesis agents

## Out of Scope

| Feature | Reason |
|---------|--------|
| Summarization windows | Left to consumers until the store holds real data |
| Trajectory and requirements analysis | Done by a consumer such as Ummon |
| Authentication and authorization | Local only, in Docker, for specific individuals |
| Testing against Data Center | Only Cloud can be tested |
| Testing on arm64 | Assumed to work until CI/CD exists |
| Pull requests and CI/CD for this repository | Work goes straight to `main` for now |
| GitHub's GraphQL API | REST only, by the project owner's choice; this is why GH-07 and GH-08 are deferred |
| Webhooks as the sync method | They need a reachable URL and still need polling behind them |
| Writing back to a source | Kwatz is a mirror |
| A general connector plugin framework | One repository and one maintainer group for now |
| FastAPI-MCP and the official MCP SDK | They bring in too much for a door that needs to be thin; the MCP door is written in the project |

## Traceability

Filled in during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| WORK-01 | Phase 1 | Gaps Found |
| WORK-02 | Phase 1 | Gaps Found |
| WORK-03 | Phase 1 | Gaps Found |
| WORK-04 | Phase 1 | Gaps Found |
| WORK-05 | Phase 1 (the preference is recorded), Phase 4 (aiohttp) | Gaps Found |
| CONF-01 | Phase 4 | Pending |
| CONF-02 | Phase 4 | Pending |
| CONF-03 | Phase 4 | Pending |
| CONF-04 | Phase 4 | Pending |
| CONF-05 | Phase 5 | Pending |
| JRNL-01 | Phase 2 | Pending |
| JRNL-02 | Phase 2 | Pending |
| JRNL-03 | Phase 2 | Pending |
| JRNL-04 | Phase 2 | Pending |
| JRNL-05 | Phase 2 | Pending |
| JRNL-06 | Phase 3 | Pending |
| JRNL-07 | Phase 3 | Pending |
| JRNL-08 | Phase 3 | Pending |
| JRNL-09 | Phase 3 | Pending |
| JRNL-10 | Phase 2 | Pending |
| JRNL-11 | Phase 2 | Pending |
| TIME-01 | Phase 3 | Pending |
| TIME-02 | Phase 3 | Pending |
| TIME-03 | Phase 3 | Pending |
| TIME-04 | Phase 9 | Pending |
| RDCT-01 | Phase 6 | Pending |
| RDCT-02 | Phase 6 | Pending |
| RDCT-03 | Phase 6 | Pending |
| RDCT-04 | Phase 7 | Pending |
| RDCT-05 | Phase 6 | Pending |
| SRV-01 | Phase 4 | Pending |
| SRV-02 | Phase 4 | Pending |
| SRV-03 | Phase 4 | Pending |
| SRV-04 | Phase 4 | Pending |
| RUN-01 | Phase 4 | Pending |
| RUN-02 | Phase 5 | Pending |
| RUN-03 | Phase 5 | Pending |
| RUN-04 | Phase 5 | Pending |
| RUN-05 | Phase 6 | Pending |
| RUN-06 | Phase 6 | Pending |
| RUN-07 | Phase 5 | Pending |
| RUN-08 | Phase 5 | Pending |
| RUN-09 | Phase 5 | Pending |
| GIT-01 | Phase 7 | Pending |
| GIT-02 | Phase 7 | Pending |
| GIT-03 | Phase 7 | Pending |
| GIT-04 | Phase 7 | Pending |
| GIT-05 | Phase 7 | Pending |
| GIT-06 | Phase 7 | Pending |
| GH-01 | Phase 8 | Pending |
| GH-02 | Phase 8 | Pending |
| GH-03 | Phase 8 | Pending |
| GH-04 | Phase 8 | Pending |
| GH-05 | Phase 7 | Pending |
| GH-06 | Phase 8 | Pending |
| JIRA-01 | Phase 9 | Pending |
| JIRA-02 | Phase 9 | Pending |
| JIRA-03 | Phase 9 | Pending |
| JIRA-04 | Phase 9 | Pending |
| JIRA-05 | Phase 9 | Pending |
| JIRA-06 | Phase 9 | Pending |
| JIRA-07 | Phase 9 | Pending |
| CNFL-01 | Phase 10 | Pending |
| CNFL-02 | Phase 10 | Pending |
| CNFL-03 | Phase 10 | Pending |
| CNFL-04 | Phase 10 | Pending |
| CNFL-05 | Phase 10 | Pending |
| CLI-01 | Phase 4 | Pending |
| CLI-02 | Phase 5 | Pending |
| CLI-03 | Phase 4 | Pending |
| CLI-04 | Phase 4 | Pending |
| DOCS-01 | Phase 1 | Gaps Found |
| DOCS-02 | Phase 1 | Gaps Found |
| DOCS-03 | Phase 3 | Pending |

**Coverage:**
- v1 requirements: 74 total
- Mapped to phases: 74
- Unmapped: 0

**WORK-05 is listed under two phases.** Phase 1 records the preference; the import ban it first built was removed on
2026-12-23 at the project owner's direction. Phase 4 makes "outbound HTTP uses aiohttp" true, because its CLI makes the
project's first HTTP calls. GSD marks the requirement complete at the end
of each phase that lists it, so the whole of it is met only after Phase 4.

---
*Requirements defined: 2026-12-22*
*Last updated: 2026-12-23, WORK-05 reworded as a preference without tool enforcement*

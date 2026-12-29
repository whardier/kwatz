# Roadmap: Kwatz

## Overview

Milestone 1 builds the write side: a server in Docker that mirrors GitHub, Jira Cloud, and Confluence Cloud into a
journal on local disk and keeps it current. The on-disk format comes first, because changing it after a backfill that
runs for days means running the backfill again. Next comes the server, as the only writer, proved end to end with a
fake source. Run control, removal, and redaction are then built once for all sources, so that redaction works before
any real source is read at scale. The sources follow one at a time: Git, GitHub, Jira, Confluence.

## Milestones

- 🚧 **v1.0 Mirror** - Phases 1-10, the write side
- **v2.0 Access** - the read side, sketched at the end of this file and not broken into phases

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Workspace and Guardrails** - A clean clone builds every package, and the agreed rules are enforced on commit
- [ ] **Phase 2: Crash-Safe Journal** - Observations are kept in order on flat files and survive a crash at any step
- [ ] **Phase 3: Change Records and On-Disk Search** - Every observation becomes a rebuildable, dated change that ripgrep can find
- [ ] **Phase 4: Server, CLI, and Docker** - An operator drives a fake source end to end through one always-on writer
- [ ] **Phase 5: Run Control and Coverage** - Scopes stay current unattended, and every run says what it covered
- [ ] **Phase 6: Removals and Redaction** - Content leaves the store only when an operator redacts it
- [ ] **Phase 7: Git Mirroring** - Every branch, tag, and wiki is held, checked out, and searchable, rewritten history included
- [ ] **Phase 8: GitHub Pull Requests, Issues, and Releases** - The discussion around the code is held, through REST only
- [ ] **Phase 9: Jira Cloud** - Issues are held with their field history, comments, worklogs, sprints, and attachments
- [ ] **Phase 10: Confluence Cloud and Full Scope** - Spaces are held with every surviving version, and all three sources run at full scope

## Rules for Every Phase

- **README and decisions.** The last success criterion of every phase is DOCS-01 and DOCS-02. Both are mapped to
  Phase 1 for traceability only; they are not finished until the milestone is.
- **The CLI goes through the server.** From Phase 4 on, each new operator action (rebuild, preflight, estimate, redact)
  is a CLI command that calls the server. Any command that writes to the store runs inside the server.
- **Real sites.** Spikes may read a real site at small scale with read-only credentials at any time, and the payloads
  they capture stay out of Git. No organization-scale backfill runs before Phase 6 is complete, nor for a given source
  before the planted-marker redaction test passes on that source's content.
- **Run control is proved twice.** Phases 5 and 6 complete it against fake upstreams. Phases 7 to 10 prove it again for
  their own source: preflight, estimate, limits, resume, gaps, reconciliation, and coverage.
- **Interfaces are registered.** An interface Kwatz publishes or depends on gets a registration in
  `knowledge/integrations/` in the phase that introduces it: the journal format (3), the HTTP routes and the CLI (4),
  and each upstream API (7 to 10).
- **Process.** Work goes straight to `main` with no pull requests. Only amd64 is tested in this milestone.

## Phase Details

### Phase 1: Workspace and Guardrails
**Goal**: A developer can clone the repository, build every package, and rely on the agreed rules being enforced automatically
**Depends on**: Nothing
**Requirements**: WORK-01, WORK-02, WORK-03, WORK-04, WORK-05, DOCS-01, DOCS-02
**Success Criteria** (what must be TRUE):
  1. From a clean clone, `uv sync` installs `kwatz-core` and one package each for the three ingest sources, the filesystem store, the server, and the CLI (WORK-01)
  2. One documented command runs lint, format, type check, import contracts, and tests, and a commit runs the same checks (WORK-03)
  3. A deliberate violation is rejected: `kwatz-core` importing an adapter, or one source package importing another (WORK-02). The aiohttp preference is recorded and no tool enforces it (WORK-05)
  4. The README shows the project image, `git lfs ls-files` lists that image under `docs/assets/`, and both the LFS hooks and the prek hooks run (WORK-04, DOCS-01)
  5. The README explains how to set up a clone, and the workspace, project layout, and commit hooks records carry the status the project owner chose instead of `draft` (DOCS-01, DOCS-02)
**Plans:** 13/15 plans executed

Plans:
**Wave 1**
- [x] 01-01-PLAN.md — Owner approval of the package list, then the workspace root, `kwatz-core`, the `httpx` ban, and `uv run poe check` (wave 1)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 01-02-PLAN.md — Core layers and library rules, and `kwatz-ingest-github` with the inward-only package rule (wave 2)
- [x] 01-03-PLAN.md — Test guards: no ambient settings, no network, runtime type checks, each with a canary (wave 2)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 01-04-PLAN.md — `kwatz-ingest-jira-cloud` and `kwatz-ingest-confluence-cloud`, with sources kept independent (wave 3)

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 01-05-PLAN.md — `kwatz-storage-filesystem` and `kwatz-server`, with the server on top (wave 4)

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 01-06-PLAN.md — `kwatz-cli`, the client-only rule, and tests that no package is unregistered or undeclared (wave 5)

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 01-07-PLAN.md — The same checks on every commit, and `uv run poe setup` (wave 6)

**Wave 7** *(blocked on Wave 6 completion)*
- [x] 01-08-PLAN.md — README and developer docs, and a record for every decision of the phase (wave 7)

**Wave 8** *(gap closure, blocked on Wave 7 completion)*
- [x] 01-09-PLAN.md — The checks run on merge commits too, and the docs say what stays unchecked (wave 8)

**Wave 9** *(gap closure, blocked on Wave 8 completion)*
- [x] 01-10-PLAN.md — Shell settings hidden from the whole test run, and every connection and datagram to an outside host refused for the whole run (wave 9)

**Wave 10** *(gap closure, blocked on Wave 9 completion)*
- [x] 01-11-PLAN.md — Setup again in the main checkout, by the project owner or with their word, so merges there are checked (wave 10)

**Wave 11** *(gap closure, blocked on Wave 10 completion)*
- [x] 01-12-PLAN.md — No hook setting can make a commit check less than `uv run poe check` without failing a test, and the guide leads out of a refused merge (wave 11)

**Wave 12** *(gap closure, blocked on Wave 11 completion)*
- [x] 01-13-PLAN.md — The guide's way out also covers files that Ruff rewrote outside the merge, a check dropped from `uv run poe check` fails a test, and an aborted merge no longer blocks later commits (wave 12)

**Wave 13** *(gap closure, blocked on Wave 12 completion)*
- [ ] 01-14-PLAN.md — Name lookups refused, a refused call fails the run even when a library swallows it, and the guards set before any other `conftest.py` (wave 13)

**Wave 14** *(gap closure, blocked on Wave 13 completion)*
- [ ] 01-15-PLAN.md — The test task and the commit hook run without a network, and the guide, README, and draft testing record follow (wave 14)

**Settle with the project owner first:**
- The three draft records. The layout draft has no place for storage, the server, or code shared by the two Atlassian
  sources, and it does not say where the composition root lives. The workspace draft leaves open whether the root is a
  package and how versions work across packages. The commit hooks draft needs its hook list and formatter confirmed.
- Settled on 2026-12-23: aiohttp is a recorded preference (`knowledge/decisions/2026-12-22-preferred-http-client.md`).
  Nine Python skills still assume httpx (`TODO.md`).
- The image file is a JPEG named `.png`: rename it when it moves, or keep the name.

**Spikes**: None against a real site.

**Planning notes**: Commit `.gitattributes` before adding the image. Confirm that a plain `uv sync` reaches every
workspace member. WORK-05 is met here by recording the preference; the import ban first built was removed on 2026-12-23. "Outbound
HTTP uses aiohttp" is deferred to Phase 4, because the skeletons make no HTTP calls.

### Phase 2: Crash-Safe Journal
**Goal**: Observations are kept on flat files in the order Kwatz saw them, and no crash can lose, tear, or half-publish one
**Depends on**: Phase 1
**Requirements**: JRNL-01, JRNL-02, JRNL-03, JRNL-04, JRNL-05, JRNL-10, JRNL-11
**Success Criteria** (what must be TRUE):
  1. When the writer is killed at any step of a batch, the journal verifies clean after startup recovery, holds only whole batches, and has a checkpoint that matches the last one (JRNL-02, JRNL-03)
  2. A reader that gives a sequence number gets every later observation exactly once and in order, even if the system clock moved backwards (JRNL-04)
  3. A stored payload reads back byte for byte as received, a binary file is found through its reference in the journal, and every path works unchanged as an object storage key (JRNL-01, JRNL-05, JRNL-10)
  4. The verify command names each file that was deliberately damaged, removed, or left unpublished (JRNL-11)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- Where duplicate-detection state lives: a disposable SQLite file rebuilt from the journal, or memory.
- New records that build on the adopted persistence record: a batch is what gets committed, reads stream outside the
  unit of work, and redaction is the one case where an earlier run's output is removed.
- Which host systems will run the server. It decides which volumes have to be tested.

**Spikes** (on the target Docker volumes, not an upstream): the cost of syncing a batch to disk; whether hard links work
on a named volume and on a bind mount.

**Planning notes**: The format must already allow redaction to replace a segment (Phase 6), because it cannot change
cheaply later. Verify only reads, so it can run before the server exists.

### Phase 3: Change Records and On-Disk Search
**Goal**: Every observation becomes a change with a stable identity, two UTC times, and a stated origin, which can be rebuilt from raw and found with ripgrep
**Depends on**: Phase 2
**Requirements**: JRNL-06, JRNL-07, JRNL-08, JRNL-09, TIME-01, TIME-02, TIME-03, DOCS-03
**Success Criteria** (what must be TRUE):
  1. Deleting the normalized records and rebuilding them from raw gives the same records with the same identities, and ingesting the same content again adds none (JRNL-06, JRNL-07)
  2. Every change shows when it happened at the source and when Kwatz observed it, both in UTC, and whether it was recorded by the source, observed by Kwatz, or derived (TIME-01, TIME-02, JRNL-08)
  3. When a later payload reports an earlier source time, reading that change gives the earlier time, and no published file has changed (TIME-03)
  4. Following only the documented layout, a person finds with `rg` a phrase that crosses bold text in a Jira or Confluence body, and a phrase with an apostrophe or a non-ASCII word (JRNL-09, DOCS-03)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- A record that change identity is a natural key. The adopted persistence record says identifiers are UUIDv7.

**Spikes** (recommended here, required by Phases 9 and 10): the Jira and Confluence spikes need no Kwatz code. Running
them before this phase lets the change record be shaped by real payloads. The Confluence question about old version
bodies matters most, because a bad answer changes scope.

**Planning notes**: Test the change record against sample payloads from all three sources, not only one.

### Phase 4: Server, CLI, and Docker
**Goal**: An operator runs Kwatz in Docker and drives an ingest end to end from the command line, with a fake source standing in for the upstreams
**Depends on**: Phase 3
**Requirements**: SRV-01, SRV-02, SRV-03, SRV-04, CONF-01, CONF-02, CONF-03, CONF-04, CLI-01, CLI-03, CLI-04, RUN-01, WORK-05
**Success Criteria** (what must be TRUE):
  1. The operator starts the server in Docker and sees it report healthy and ready; it answers on the loopback interface only and rejects a request with an unexpected host or origin (SRV-01, SRV-02, SRV-03)
  2. From the CLI, run directly or through Docker, the operator starts, stops, and resumes ingest for one scope; a backfill whose container was killed continues from its checkpoint without repeating finished work (CLI-01, CLI-04, RUN-01)
  3. A second server on the same store refuses to start, the CLI changes the store only by asking the server, and after a container restart `rg` on the host finds the ingested content (SRV-01, SRV-04, CLI-03)
  4. Sources, scopes, and the default time zone come from a file with a published schema; an invalid value stops startup and names the field; and a planted secret, given through the environment, appears in neither the journal nor the logs (CONF-01, CONF-02, CONF-03, CONF-04)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- The default store location. The research prefers a Docker named volume, but SRV-04 needs the store readable from the
  host, which a bind mount gives directly.
- New records that build on the adopted lifecycle record: a file for sources and scopes with the environment for
  secrets, a run as a scope of its own, a CLI that is only a client of the server, and where settings load (`TODO.md`).
- A record that accepts arm64 as untested for now. The adopted container record says tests run on both architectures.

**Spikes** (on the target Docker volumes, not an upstream): whether the store lock holds between two containers on a
named volume and on a bind mount; whether `rg` on the host can read what the container wrote.

**Planning notes**: The CLI makes the project's first HTTP calls, to the server, so the second half of WORK-05,
"outbound HTTP uses aiohttp", is made true here. Phase 1 only recorded the preference, so WORK-05 may already read
complete when this phase starts, and it still needs a plan here.

### Phase 5: Run Control and Coverage
**Goal**: Kwatz keeps scopes current unattended and within each source's limits, and can state what it looked at, as whom, when, and what is missing
**Depends on**: Phase 4
**Requirements**: RUN-02, RUN-03, RUN-04, RUN-07, RUN-08, RUN-09, CLI-02, CONF-05
**Success Criteria** (what must be TRUE):
  1. A server left alone runs incremental ingest for each scope on schedule, and a change made while the previous run was in progress is still picked up (RUN-02)
  2. When an upstream signals a limit, the run waits as long as it was told and then continues; when one scope fails, the others finish and the failure is listed as a gap (RUN-03, RUN-04)
  3. Before a backfill, the operator can see which identity each credential belongs to, what it can see, when it expires, and what the backfill is estimated to cost; with a proxy configured, those requests go through it (RUN-07, RUN-09, CONF-05)
  4. CLI status shows each scope's checkpoint, last success, lag, errors, and remaining budget, and each run's record states what it enumerated, by which identity, when, and what is missing (CLI-02, RUN-08)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- Whether the environment needs a SOCKS proxy or an `https://` proxy URL. The research found that aiohttp supports
  neither.

**Spikes** (real sites, read-only): send one request to each upstream through the proxy, if there is one; capture the
rate-limit headers each upstream really sends, so the fakes match them.

### Phase 6: Removals and Redaction
**Goal**: Content leaves the store only when an operator redacts it, and a disappearance upstream is recorded without losing what was held
**Depends on**: Phase 5
**Requirements**: RUN-05, RUN-06, RDCT-01, RDCT-02, RDCT-03, RDCT-05
**Success Criteria** (what must be TRUE):
  1. After an item disappears upstream, the next reconciliation sweep records it as no longer visible, and its content can still be read (RUN-05, RDCT-05)
  2. When a large share of a scope disappears at once, or a scope that should hold content comes back empty, the run stops and reports it, and no removal is recorded (RUN-06)
  3. An operator redacts a planted marker from the CLI, and a search of every byte in the store finds no copy in raw payloads, normalized records, plain text, or binary content (RDCT-01)
  4. Ingesting again from a source that still holds the marker does not bring it back, and neither does a rebuild; the redaction's record says what was removed, when, and why, without repeating it (RDCT-02, RDCT-03)
  5. The README describes what works after this phase, including what redaction cannot reach, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- Suppression uses a keyed fingerprint, so that a short secret cannot be guessed from its hash. Is a secret key
  acceptable, and where does it live?
- How far RDCT-02 reaches. The researched default blocks the redacted version only, so a later version that still
  carries the text would come back in.

**Spikes**: None against a real site. This phase is the gate for organization-scale backfills.

### Phase 7: Git Mirroring
**Goal**: Every branch, tag, and wiki of the configured repositories is held locally, checked out, and searchable, including history that was later rewritten
**Depends on**: Phase 6
**Requirements**: GIT-01, GIT-02, GIT-03, GIT-04, GIT-05, GIT-06, GH-05, RDCT-04
**Success Criteria** (what must be TRUE):
  1. With either a personal access token or a GitHub App, every branch, tag, and wiki of a configured repository matches GitHub after a run, and every branch has a current working copy on disk (GIT-01, GIT-05, GH-05)
  2. After a force push, a branch deletion, and a recreated default branch, the replaced commits still resolve once Git has cleaned up; the journal shows each movement, with GitHub's own push times from the first ingest onward, and marks the rewritten default branch as a new epoch (GIT-02, GIT-03, GIT-04)
  3. `rg` on the host finds a changed line of code in the plain-text commit records, and the record names its branch and commit (GIT-06)
  4. A planted marker in a commit is redacted from the working copies, the commit records, and the mirror as far as proved feasible, and the limits are documented (RDCT-04)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- Whether to mirror pull request refs. Commits of a pull request from a fork are on no branch of the repository. The
  research suggests the head refs and not the merge refs, which regenerate.
- What a commit reachable from many branches costs in GIT-06, once the size spike has measured it.

**Spikes** (real site, before planning):
- Which credential types can clone the code, clone the wiki, and read the repository activity endpoint?
- How far back does the activity endpoint go on the organization's repositories?
- Can commits replaced by a force push still be fetched by ID?
- For a large repository, how big are the mirror, a checkout of every branch, and the per-branch commit records?
- Locally, not on a site: what happens to a bare repository when a commit or tree object is removed? Only removing file
  content has been tested.

**Planning notes**: This phase makes the first GitHub REST calls, so both credential types land here. A repository's own
`.gitignore` hides files from plain `rg`, so the search documentation has to cover working copies. Mirrored
repositories are untrusted input to a checkout.

### Phase 8: GitHub Pull Requests, Issues, and Releases
**Goal**: The discussion around the code is held locally with as much history as GitHub's REST API gives
**Depends on**: Phase 7
**Requirements**: GH-01, GH-02, GH-03, GH-04, GH-06
**Success Criteria** (what must be TRUE):
  1. Every pull request in a configured repository, open or closed, is held with its metadata, timeline events, and all of its commits, including one with more commits than the REST list returns (GH-01)
  2. Every review and review comment is held, and the comments can be read as threads (GH-02)
  3. Every issue is held with its comments and timeline events, and every release is held (GH-03, GH-04)
  4. On a real repository, an interrupted backfill finishes, a second run adds no change records, held counts match a fresh inventory, and no GraphQL request is made (GH-06)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- GH-02 under GH-06. GitHub's published REST description, read on 2026-12-22, links a review comment to the one it
  replies to, so threads can be rebuilt. It has no operation that reads whether a thread is resolved; that appears only
  in a webhook payload. Accept the resolved state as a recorded gap, or make an exception.

**Spikes** (real site, before planning):
- Do the `since` listings miss deleted comments and cross-references, and does a cross-reference move `updated_at`?
- How do rate limits behave with serial and conditional requests?

**Planning notes**: The research's GraphQL plans, edit history included, are dropped. GH-07 and GH-08 are deferred.

### Phase 9: Jira Cloud
**Goal**: Everything the credential can see in the configured Jira projects is held, with field-level history at source times
**Depends on**: Phase 6, Phase 8
**Requirements**: JIRA-01, JIRA-02, JIRA-03, JIRA-04, JIRA-05, JIRA-06, JIRA-07, TIME-04
**Success Criteria** (what must be TRUE):
  1. Every issue in a configured project is held with all fields, comments, and links, and each field change is its own record with its source time, complete even for an issue with more than 100 changes (JIRA-01, JIRA-02, JIRA-03)
  2. Worklogs and their deletions, sprints, and boards are held, and each attachment's stored bytes match a fresh download (JIRA-04, JIRA-05, JIRA-06)
  3. With an account whose profile time zone is far from UTC, an incremental run misses no edit; with an expired token, the run fails visibly and moves no checkpoint (TIME-04)
  4. For a sample of real issues, the operator can read what development information Jira exposes and how it compares with the branches, commits, and pull requests held from GitHub; what proved reliable is ingested (JIRA-07)
  5. The README describes what works after this phase, and each decision that outlives it is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Settle with the project owner first:**
- Which account reads each Atlassian site, and whether the organization uses scoped API tokens. Scoped tokens change
  the base URL and need the site's cloud ID.
- What to do if development information can be read only through an undocumented interface.

**Spikes** (real site, before planning):
- Does issue search answer `200` with an empty list for a missing or expired token?
- Do comment edits, comment deletions, links, and worklog changes move an issue's `updated` time?
- What timestamp format does the bulk changelog return, and are long text changes complete?
- Are comments embedded in an issue complete, and are archived projects left out of search?
- Do JQL date bounds use the account's profile time zone on this site?
- **Development information (JIRA-07).** The project research did not cover this. Atlassian's published specifications,
  read on 2026-12-22, have no operation that reads it for an issue. The Jira Software one offers it only by repository
  ID, in the interface that data providers use. The spike starts with where it can be read at all, and may end in a
  recorded gap.

### Phase 10: Confluence Cloud and Full Scope
**Goal**: The configured Confluence spaces are held with every surviving version, and the whole mirror is complete at the organization's full scope
**Depends on**: Phase 9
**Requirements**: CNFL-01, CNFL-02, CNFL-03, CNFL-04, CNFL-05
**Success Criteria** (what must be TRUE):
  1. Every page and blog post in a configured space is held with its current content and each surviving version, and a version deleted upstream, which renumbers the later ones, causes no duplicate or mislabeled version (CNFL-01, CNFL-02, CNFL-03)
  2. Page and inline comments are held, and each attachment's stored bytes match a fresh download (CNFL-04, CNFL-05)
  3. A phrase a person can see on a Confluence page is found with `rg`, and a page that was moved or put in the trash is recorded correctly with its content kept (CNFL-01)
  4. With every configured repository, project, and space backfilled, each scope's coverage record states what was enumerated, by which identity, when, and what is missing, and the journal verifies clean (proves RUN-08 and JRNL-11 at full scope)
  5. The README describes the finished milestone, and each decision that outlives the phase is recorded (DOCS-01, DOCS-02)
**Plans**: TBD

**Spikes** (real site, before planning; the first one early, see Phase 3):
- Does the versions endpoint return the bodies of old versions? If not, CNFL-02 and CNFL-03 shrink to what can be
  observed from the first ingest onward.
- Does paging past 50 versions work?
- Do a move, a comment, or a restriction change affect the version number or the last-modified time?
- Which v1 endpoints still answer, and does CQL use the account's profile time zone?
- Can an old version of a replaced attachment still be downloaded?
- How do live docs, whiteboards, and databases appear in listings?

**Planning notes**: Code shared with Jira is extracted here, now that a second Atlassian source needs it. TIME-04 applies
again to CQL. Measure file counts and `rg` times at full scope to settle the segment size.

## Research Cross-Reference

The research numbers its phases differently from this roadmap. Where the research conflicts with a decision the project
owner made after it, the decision and `REQUIREMENTS.md` win.

| Phase | Phase in `research/SUMMARY.md` | Pitfalls in `research/PITFALLS.md` | Research before planning |
|-------|--------------------------------|------------------------------------|--------------------------|
| 1 | 1 | 26 | Skip |
| 2 | 2, 3 | 8, 12, 13, 17, 19, 24 | Yes: disk behavior on Docker volumes, crash testing |
| 3 | 2, 3 | 16, 18, 24 | Light |
| 4 | 4 | 14, 15, 21, 22, 23 | Light |
| 5 | 5 | 1, 2, 6, 7, 9, 25 | Light |
| 6 | 5, 9 | 5, 20 | Yes: suppression, finding every copy |
| 7 | 6, 7 | 10, 11, 21, 23 | Yes: scale of full checkouts, removing Git objects |
| 8 | 7 | 2, 7, 24 | Yes: gaps in the REST listings |
| 9 | 8 | 1, 2, 3, 4, 5, 24 | Yes: all Jira spikes, and development information from the start |
| 10 | 10 | 1, 2, 3, 5, 16, 24 | Yes: old version bodies |

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Workspace and Guardrails | 13/15 | In Progress | - |
| 2. Crash-Safe Journal | 0/TBD | Not started | - |
| 3. Change Records and On-Disk Search | 0/TBD | Not started | - |
| 4. Server, CLI, and Docker | 0/TBD | Not started | - |
| 5. Run Control and Coverage | 0/TBD | Not started | - |
| 6. Removals and Redaction | 0/TBD | Not started | - |
| 7. Git Mirroring | 0/TBD | Not started | - |
| 8. GitHub Pull Requests, Issues, and Releases | 0/TBD | Not started | - |
| 9. Jira Cloud | 0/TBD | Not started | - |
| 10. Confluence Cloud and Full Scope | 0/TBD | Not started | - |

## Next Milestone Sketch: Access

The read side over the same journal. It is broken into phases when milestone 1 is complete and the store holds real
data.

- **Queries**: what changed between two times, what is in scope and how much, and replay from a cursor, each with a
  statement of how complete it is, over a source-time index (QRY-01 to QRY-05)
- **Doors**: a paged HTTP API (API-01), CLI read commands (CLI-05), and a thin MCP server written in the project, with
  no FastAPI-MCP and no MCP SDK (MCP-01). On each, a range request may name a time zone for its results (API-02)
- **Sources**: common content found across a rewritten default branch (GIT-07), and Jira and Confluence Data Center
  adapters marked untested (DC-01)

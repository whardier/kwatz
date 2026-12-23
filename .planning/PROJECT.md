# Kwatz

## What This Is

Kwatz is a local Python service that mirrors an organization's Jira, Confluence, and GitHub content onto local
storage as a time series of changes, not as a snapshot of current state. It is built first for internal use, by a
few individuals who run it in Docker on their own machines, so that agents and people can get at all of that
content, and at how it changed over time, without going through the upstream APIs.

It is composed of modules for ingest, retrieval (which includes indexing what was ingested), and synthesis (a small
number of pointed LLM agents). It is reached through an HTTP API, an MCP server, and a CLI.

The name is from "KWATZ!" in the Hyperion Cantos. Ummon, from the same books, may become a follow-up project: a
harness that consumes what Kwatz holds. Ummon is not part of this project.

## Core Value

Everything from the configured Jira projects, Confluence spaces, and GitHub repositories is held locally, complete
and current, organized by time, so that a query's completeness can be proved instead of trusted.

Completeness is relative to what the ingest credential can see and to when Kwatz last looked. Every source filters
by permission, so a completeness claim names the identity, the scope, and the time of the sweep.

## Requirements

### Validated

(None yet — ship to validate)

### Active

Milestone 1, Mirror (the write side):

- [ ] A uv workspace of several packages, starting with `kwatz-core`, laid out by the recorded decisions
- [ ] Configuration schemas for sources, scopes, storage, the server, and time zone handling
- [ ] A journal on flat files: a directory structure that is appended to in the order Kwatz observed things, that can
      be scanned quickly, and that maps cleanly onto object storage
- [ ] Every record carries two times: when the change happened at the source, and when Kwatz observed it
- [ ] Every record is kept in two forms: the source's raw payload as received, and a normalized change record that
      can be rebuilt from the raw form
- [ ] Redaction is built in: records are not overwritten by default, and a deliberate redaction can remove content
- [ ] A server that is always running, in Docker, and is the single writer to the store; it coordinates ingest and
      will later trigger indexing
- [ ] Ingest coordination in the core, with one distinct library per upstream
- [ ] Ingest from GitHub: every branch at the commit level, all pull requests, all issues, and all wiki content
- [ ] Ingest from Jira Cloud: issues with their history, comments, and links
- [ ] Ingest from Confluence Cloud: pages with their versions
- [ ] Backfill that is resumable from a checkpoint, because a full backfill at organization scale takes a long time
      under upstream rate limits
- [ ] Mirrored sources are kept current by ingest that the server schedules
- [ ] Backfilled history may be inserted into the past by source time; a later ingest that finds an earlier time for
      something winds it back
- [ ] A CLI to drive and inspect ingest and the journal, also usable through Docker
- [ ] The mirrored content can be searched with ripgrep on disk before any indexer exists
- [ ] The README is maintained at every phase, with the project image at its top
- [ ] The project image lives in `docs/assets/`, stored through Git LFS, with Git LFS installed in the repository
      and its hooks reconciled with prek

Milestone 2, Access (the read side), planned and not yet broken into phases:

- [ ] Time-sliced queries: what changed in a scope between two times
- [ ] Item queries: what is in scope for a time range, and roughly how much, without pulling the content, so a
      caller can decide how much to pull
- [ ] Replay: an external process pulls a range and replays it event by event, including what was learned since its
      last visit
- [ ] An HTTP API, an MCP server, and the CLI over the same domain handling
- [ ] The MCP surface has its own, narrower tools with their own limits and descriptions, so an agent is not
      overwhelmed and knows how a tool is meant to be used
- [ ] A source-time index over the journal
- [ ] Detection of a default branch that was rewritten, squashed, or rebased, with the common content found and
      de-duplicated
- [ ] Jira and Confluence Data Center adapters, present and marked untested

### Out of Scope

- Summarization windows over time — undecided whether Kwatz should own them; left to consumers until the store
  holds real data
- Trajectory and requirements analysis — the reason the mirror exists, but done by a consumer such as Ummon; no
  spike in these milestones
- Synthesis agents (LangChain, LangGraph, deep agents) — a later milestone, after there is something to synthesize
- Indexing and search expansion — how indexers should work is not sorted out; ingest comes first and ripgrep covers
  the gap
- Authentication and authorization — local only, in a Docker container, for specific individuals; the project
  would be reworked if it had to become an enterprise service
- Testing against Jira or Confluence Data Center — only Cloud can be supported; the adapters will exist untested
- Testing on arm64 — assumed to work until CI/CD exists to test it
- Pull requests and a CI/CD process for this repository — work goes straight to `main` for now
- Community-maintained packages — one repository, one maintainer group, for now
- Ummon — a separate project

## Context

**Why it exists.** Agents hit the live Atlassian and GitHub APIs today. They are subject to rate limits, and the
upstream search is poor: it cannot find some words that are in Jira tickets, it sometimes stops early, and there is
no way to prove a query retrieved everything it should have. Getting all the data local removes the limits and
makes retrieval something that can be improved and checked.

**Who consumes it.** An external request or harness first. Agents use the CLI or MCP depending on the use case. A
person uses the CLI, MCP, or a traditional API that is less MCP-focused.

**Scale.** Organization-sized from the first milestone: hundreds of thousands of issues and pages, large
repositories, years of history, across multiple Jira projects, Confluence spaces, and GitHub repositories.

**Two clocks.** A change has the time it happened at the source and the time Kwatz observed it. The journal is
ordered by observation, so it only grows at the end even while old history is being backfilled. Ordering by source
time is an index built from the journal. This is what lets a long-running consumer ask for everything learned
since its last visit.

**Best effort history.** Some history cannot be backfilled, only observed from the first ingest onward:

- Git does not record when a commit arrived on a branch. GitHub does, in part: its repository activity endpoint
  reports pushes, force pushes, and branch creation and deletion with times. Research on 2026-12-22 saw records
  reaching back to March 2023 on old public repositories; how long they are kept is not documented. Pull request
  metadata and the commit log of a pull request branch recover more.
- Jira comment bodies have no history at the source, only the current text.
- No source reports deletions completely. They are found by comparing a fresh inventory with what Kwatz holds.
- A default branch can be recreated entirely. Kwatz may keep separate logs by base commit, or another strategy;
  replay has to account for it.
- Jira is best effort: Kwatz tries to retain original times, and winds an element back when a later ingest shows an
  earlier time.

Source times are not trusted for ordering on their own.

**Time zones.** Values that need to be UTC are UTC. The project owner leans toward normalizing everything to UTC
and dropping the named-time-zone requirement, with a configured time zone (for example America/Los_Angeles) used
where a source value does not say enough, and time zone handling treated as a value the system adds. Research on
2026-12-22 found that a value stored in UTC already meets the recorded timestamp decision as written
(`+00:00[UTC]`), that a value with an offset converts to an instant without any inference, and that the configured
zone is needed only for a value with no offset at all. Whether the named-zone type is dropped as well is the
project owner's call and is not settled.

**Ingest path.** Whether an upstream library writes directly to persistence and the journal or hands its output to
the server was open. Two writers on a flat-file store is a real problem, which points to the server handling that
part of ingest, and to a server that is always running. Docker makes that supportable, and the CLI can be exposed
through Docker too.

**Existing groundwork.** The repository already holds an OKF knowledge base in `knowledge/` with adopted decisions
on hexagonal architecture, persistence and the unit of work, domain models and errors, application lifecycle,
timestamps, testing, code style, dependencies, and Docker; consolidated Python skills in `.claude/skills/`; and
commit hooks. The uv workspace and project layout decisions are drafts. There is no application code.

**Architectural review, 2026-12-22.** A review of this document's content against the recorded decisions raised
twelve findings. The project owner's answers are folded into the requirements, constraints, and key decisions
here.

## Constraints

- **Language**: Python 3.14, async first — recorded decision; speed matters, so fast JSON parsing and other
  accelerators are wanted
- **Architecture**: Hexagonal with DDD, in four layers, with import contracts — recorded decision
- **Packaging**: One uv workspace, `kwatz-core` plus one package per capability and implementation — draft decisions
- **Runtime**: FastAPI for the server; Docker is the primary way to run it — recorded decisions
- **HTTP client**: aiohttp, provided it supports proxies where needed; a preference for the project's own code, not enforced by tools — project
  owner's direction; aiohttp's documentation shows proxy support by argument and from the environment
- **MCP**: Written in the project and kept thin; no FastAPI-MCP, no MCP SDK — project owner's direction, recorded
  in `knowledge/decisions/2026-12-22-no-mcp-sdk.md`
- **Libraries**: Well-supported, low-churn async libraries for file and HTTP work — project owner's direction
- **Persistence**: Flat files first (JSON, for speed); the boundary must not rule out an embedded database, a
  database server, or object storage — several backends are a stated goal
- **Upstreams**: Atlassian Cloud only can be tested — the project owner has no Data Center to test against
- **Security**: No authentication; local only — accepted for internal use by specific individuals
- **Process**: Commits go straight to `main`; decisions are recorded in `knowledge/` — current working agreement
- **Repository**: No large binary files in Git history where it can be avoided; Git LFS for images — project
  owner's preference

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| One project with milestones; Ummon is separate | The module families share one core and one change model | — Pending |
| Two milestones: Mirror (write side), then Access (read side) | The first milestone was too large; every adopted concept is kept across both | — Pending |
| All three sources ingest in the first milestone | Making many considerations early has given a better success rate | — Pending |
| The journal is ordered by observation time; source-time order is an index | Reconciles an append-only store with inserting backfilled history into the past | — Pending |
| Every record keeps source time and observed time | A consumer can ask what was learned since its last visit | — Pending |
| Raw payload and normalized record are both kept | The normalized form can be rebuilt when the model changes | — Pending |
| No overwrite by default, with redaction built in | Records need a clear means of removal | — Pending |
| The server is always running and is the single writer | Two writers on flat files is a real problem; Docker makes an always-on server supportable | — Pending |
| Ingest coordination in the core; one library per upstream | Stated by the project owner | — Pending |
| The MCP door has its own controllers and limits, not derived from the HTTP routes | Not being DRY here is accepted; the doors share concepts, not code | — Pending |
| The MCP door is a thin internal implementation, without FastAPI-MCP or the official MCP SDK | They bring in too much for something that needs to be fairly thin | — Pending |
| aiohttp for the project's own HTTP | A more standardized interface; a preference, not a ban | — Pending |
| Normalize stored timestamps to UTC; whether to drop the named-zone type is open | Sources give instants and bare offsets; a configured zone covers values with no offset | — Pending |
| Storage packages and an HTTP server package join the layout | The layout draft names neither | — Pending |
| Summaries and trajectory analysis are out, with no spike | Left to consumers until the store holds real data | — Pending |
| Cloud only; Data Center adapters exist untested | Only Cloud can be supported | — Pending |
| No authentication, local only | Internal use; rework the project if that changes | — Pending |
| arm64 is not tested in the first milestone | Assumed to work until CI/CD can test it | — Pending |
| Straight to `main`, no pull requests yet | A better CI/CD process comes later | — Pending |
| The project image is stored through Git LFS | Avoid blobs in source | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-12-22 after project research*

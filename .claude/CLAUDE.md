<!-- GSD:project-start source:PROJECT.md -->

## Project

**Kwatz**

Kwatz is a local Python service that mirrors an organization's Jira, Confluence, and GitHub content onto local
storage as a time series of changes, not as a snapshot of current state. It is built first for internal use, by a
few individuals who run it in Docker on their own machines, so that agents and people can get at all of that
content, and at how it changed over time, without going through the upstream APIs.

It is composed of modules for ingest, retrieval (which includes indexing what was ingested), and synthesis (a small
number of pointed LLM agents). It is reached through an HTTP API, an MCP server, and a CLI.

The name is from "KWATZ!" in the Hyperion Cantos. Ummon, from the same books, may become a follow-up project: a
harness that consumes what Kwatz holds. Ummon is not part of this project.

**Core Value:** Everything from the configured Jira projects, Confluence spaces, and GitHub repositories is held locally, complete
and current, organized by time, so that a query's completeness can be proved instead of trusted.

Completeness is relative to what the ingest credential can see and to when Kwatz last looked. Every source filters
by permission, so a completeness claim names the identity, the scope, and the time of the sweep.

### Constraints

- **Language**: Python 3.14, async first — recorded decision; speed matters, so fast JSON parsing and other
  accelerators are wanted
- **Architecture**: Hexagonal with DDD, in four layers, with import contracts — recorded decision
- **Packaging**: One uv workspace, `kwatz-core` plus one package per capability and implementation — draft decisions
- **Runtime**: FastAPI for the server; Docker is the primary way to run it — recorded decisions
- **HTTP client**: aiohttp, provided it supports proxies where needed; httpx is out of consideration — project
  owner's direction; aiohttp's documentation shows proxy support by argument and from the environment
- **MCP**: Written in the project and kept thin; no FastAPI-MCP, no MCP SDK — project owner's direction, recorded
  in `knowledge/decisions/2026-12-22-mcp-server.md`
- **Libraries**: Well-supported, low-churn async libraries for file and HTTP work — project owner's direction
- **Persistence**: Flat files first (JSON, for speed); the boundary must not rule out an embedded database, a
  database server, or object storage — several backends are a stated goal
- **Upstreams**: Atlassian Cloud only can be tested — the project owner has no Data Center to test against
- **Security**: No authentication; local only — accepted for internal use by specific individuals
- **Process**: Commits go straight to `main`; decisions are recorded in `knowledge/` — current working agreement
- **Repository**: No large binary files in Git history where it can be avoided; Git LFS for images — project
  owner's preference
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->

## Technology Stack

## Short answer

- **Decided after this research, on 2026-12-22.** The next five items override anything below that differs.
- **MCP:** the MCP door is a thin implementation written in the project. No official `mcp` SDK, no FastAPI-MCP, no
- **GitHub:** REST only, no GraphQL. Both a personal access token and a GitHub App are supported.
- **Git:** a working copy of every branch is kept, and commit records are written per branch with the code change.
- **Timestamps:** stored in UTC, with no original offset kept in normalized records.
- **Scope:** attachment bytes are ingested for Jira and Confluence.
- HTTP: `aiohttp`. Thin hand-written clients for all three upstreams. No upstream SDK.
- JSON: `msgspec` only. Do not add `orjson`.
- Files: blocking I/O in a plain function, called once per batch with `asyncio.to_thread`. No file library.
- Git: the `git` CLI through `asyncio.create_subprocess_exec`. No Git library.
- Compression: the standard library's `compression.zstd`. No package.
- Scheduling and locking: standard library. No scheduler package.
- CLI: `click`. MCP (milestone 2): the research recommended the official `mcp` SDK; superseded by the MCP item above.
## Conflicts with recorded decisions

| Point | Detail |
|-------|--------|
| Timestamps record versus the owner's UTC direction | `PROJECT.md` wants UTC and no named zone. The adopted record requires `ZonedDateTime` and RFC 9557. This needs a new record. It does not change the library: **tested**, `whenever.Instant.parse_iso` and `OffsetDateTime.parse_iso` accept `+0000`, `-0800`, `-08:00`, and `Z`, including Jira's colon-less form. |
| "httpx out of consideration" versus `mcp` 2.x | `mcp` 2.4.0 has a hard dependency on `httpx2`, and Starlette's `TestClient` asks for `httpx2`. Milestone 2 cannot use the official MCP SDK and also keep `httpx2` out of the lockfile. Recommended reading of the direction: no project code imports `httpx` or `httpx2`; a transitive dependency is accepted. The owner has to confirm. |
| Skills teach httpx | Already listed in `TODO.md`. The `python-resilience` retry predicate is wrong for aiohttp; do not copy it. |
| Version targets | No library has a row. The project needs rows before a skill may pin any of these. |
| prek version | The target is 0.6. The installed `prek` here is 0.5.3. |

## Recommended Stack

### Core Technologies

| Technology | Specifier (latest usable) | Purpose | Why Recommended | Confidence |
|------------|---------------------------|---------|-----------------|------------|
| Python | `>=3.14` (recorded) | Runtime | Brings `compression.zstd` and `uuid.uuid7` into the standard library, which removes two dependencies. Both **tested**. | HIGH |
| FastAPI | `fastapi~=0.168.3` (recorded) | HTTP server | Recorded. Do not add `ORJSONResponse`: it is deprecated, and a response model already serializes through Pydantic's Rust path. | HIGH |
| Uvicorn | `uvicorn~=0.58.0` | ASGI server, **one worker** | The server is the single writer, so more than one worker process is a defect, not a tuning knob. | HIGH |
| uvloop, httptools | `uvloop~=0.24.0`, `httptools~=0.9.0` | Faster loop and HTTP parser | Both ship cp314 wheels for amd64 and arm64. Name them directly; `uvicorn[standard]` also pulls watchfiles, websockets, PyYAML, and python-dotenv. | HIGH |
| aiohttp | `aiohttp~=3.14` (3.14.5) | All upstream HTTP, and the CLI's calls to the server | Owner's direction, and it covers every requirement (below). Maintained by `aio-libs`, pushed to the day of research. | HIGH |
| msgspec | `msgspec~=0.23.0` | Raw payload decoding, journal encode and decode | `msgspec.Raw` returns each item of a page as its original bytes, so "raw payload as received" needs no re-encoding. Below 1.0: the minor is the breaking unit. | HIGH |
| Whenever | `whenever~=0.11.1` (recorded) | Timestamps | Recorded. Keep it out of storage structs: store strings, convert in the mappers. | HIGH |
| Pydantic, pydantic-settings | `pydantic~=2.14`, `pydantic-settings~=2.16` | API schemas and configuration | Settled by the persistence and lifecycle records and the `python-configuration` skill. | HIGH |
| git CLI | 2.36 or newer, from the base image's packages | Mirroring repositories and wikis | See "Git". | HIGH |

### Supporting Libraries

| Library | Specifier | Purpose | When to Use | Confidence |
|---------|-----------|---------|-------------|------------|
| tenacity | `tenacity~=9.2` | Retry and backoff | One `AsyncRetrying` per upstream, built in the connector factory, with a custom `wait` that honors `Retry-After` and GitHub's reset header. Already what the `python-resilience` skill teaches. | HIGH |
| click | `click~=8.5` | CLI | `uvicorn` already depends on it, so it adds nothing. Stable on 8.x since 2021. | MEDIUM |
| `compression.zstd` | stdlib | Compressing raw payloads and sealed journal segments | See "Compression". | HIGH |
| `asyncio`, `fcntl`, `hashlib`, `uuid`, `logging` | stdlib | Scheduling, single-writer lock, content hashes, UUIDv7, logs | Logging library is still undecided; `logging` is the recorded holding position. | HIGH |
| mcp | `mcp~=2.4` (milestone 2) | MCP server | See "MCP". | MEDIUM |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| uv 0.14, Ruff 0.17, ty 1, pytest 9, pytest-asyncio 1, prek 0.6, import-linter 2 | Recorded | Versions are in `knowledge/standards/version-targets.md`. |
| `aiohttp.web` with `aiohttp.test_utils.TestServer` | Fake GitHub, Jira, and Confluence in adapter tests | Matches the testing record (test against an emulator, not a mocked client). No new dependency; binds 127.0.0.1, which `pytest-socket` allows. |
| Uvicorn on an ephemeral port plus `aiohttp` | Functional tests of the server | Avoids `TestClient` and `httpx.ASGITransport`, and runs the real lifespan. |
| Git LFS 3.x | The README image | See "Git LFS". |

## Installation

## HTTP client: aiohttp

### Requirements check

| Need | aiohttp | What to do |
|------|---------|------------|
| Proxies | `proxy=` and `proxy_headers=` on the session or request; `trust_env=True` reads `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` and `~/.netrc`. Environment variables are ignored unless `trust_env` is set. | Set `trust_env=True` in the factory. |
| Proxy limits | Plain HTTP proxies and CONNECT tunnels work. `https://` proxy URLs have limited support, and the environment reader ignores them with a warning. SOCKS is not listed. | State this in the configuration docs. A SOCKS need would take a third-party connector, not evaluated here. |
| Retries and backoff | Client middleware exists. No retry policy is built in. | Retry with tenacity at one layer only. Do not also add retry middleware. |
| Rate-limit headers | Response headers are available on every response and on `ClientResponseError.headers`. | One gate object per upstream holding a "not before" time, shared by all its requests. |
| Large responses | `response.content.iter_chunked(n)` streams. | Stream attachments; `await response.read()` is fine for JSON pages. |
| Pooling | `TCPConnector(limit=100 default, limit_per_host=0 default)`. | One `ClientSession` per upstream, `limit_per_host` set low and configurable. |
| Timeouts | Default is `total=300` s; `connect` and `sock_read` are off. | Set `ClientTimeout(sock_connect=..., sock_read=...)` explicitly; bound a whole operation with `asyncio.timeout()`. |
| Compression | Decodes zstd on 3.14 with no extra package. | Nothing. |

### What "httpx2" is

## Async file I/O: what it really is

| Approach | Time |
|----------|------|
| `aiofiles`, one `write` per record | 74 ms |
| `asyncio.to_thread` per record | 72 ms |
| One `asyncio.to_thread` for the whole batch, with flush and fsync | 2.5 ms |

## JSON and JSON Lines

| Operation | stdlib `json` | `orjson` 3.13.0 | `msgspec` 0.23.0 |
|-----------|---------------|-----------------|------------------|
| Decode, untyped | 1.17 ms | 0.52 ms | 0.54 ms |
| Split into per-item raw bytes, decoding `id` and `key` | n/a | n/a | 0.44 ms |
| Encode from dicts | 1.21 ms | 0.15 ms | 0.26 ms |
- `orjson` encodes plain dicts faster. msgspec's own benchmarks show its `Struct` encode and decode as fastest, which
- `msgspec.Raw` keeps each item byte for byte (**tested**).
- **Tested:** `orjson.loads` turned a 30-digit integer into a float. msgspec kept it exact.
- `msgspec.json.format(buf, indent=-1)` removes newlines from a raw payload without altering numbers such as `1.50` or
- `Encoder.encode_lines`, `Encoder.encode_into`, and `Decoder.decode_lines` cover JSON Lines.
- Unknown fields are skipped by default, so upstream additions do not break decoding.

## Compression

| Method | Ratio | Compress | Decompress |
|--------|-------|----------|------------|
| Level 1, one stream | 4.0 | 482 MB/s | 1004 MB/s |
| Level 3, one stream | 4.4 | 277 MB/s | 1050 MB/s |
| Level 9, one stream | 4.7 | 75 MB/s | 1001 MB/s |
| Level 19, one stream | 5.3 | 4 MB/s | 907 MB/s |
| Level 3, one frame per record | 2.6 | | |
| Level 3, per record with a trained dictionary | 4.0 | | |
- Active segment: plain `.jsonl`, so appends and crash recovery stay simple.
- Sealed segments and raw payload files: `.jsonl.zst`, switchable off in configuration.
- Ship `zstd` in the image and document `rg -z`.
- Skip trained dictionaries. A lost dictionary makes data unreadable, and `rg -z` cannot be given one through this flow.

## Git

### Use the `git` CLI (HIGH)

| Option | Verdict |
|--------|---------|
| `git` CLI via `asyncio.create_subprocess_exec` | **Use.** Truly non-blocking from the loop's side, complete protocol support, proxy and credential handling already solved, its own memory space for large repositories. |
| pygit2 1.21.1 | Do not use. Synchronous libgit2 bindings, so every call needs a thread. A native dependency. Has a mirror-clone recipe, but buys nothing over the CLI here. |
| dulwich 1.2.22 | Do not use. Pure-Python Git; synchronous, and likely slow on large packs (reasoned, not measured). |
| GitPython 3.2.1 | Do not use. Its README says it is in maintenance mode and "not suited for long-running processes (like daemons) as it tends to leak system resources". |

### Operations

- `git clone --mirror`, then `git fetch --prune`. A mirror maps every ref, including `refs/pull/*`. A public repository
- Record branch movement by diffing `git for-each-ref` output before and after each fetch.
- Read commits with `git log` or `git rev-list` using `-z` and a custom `--format`, and objects through one
- Wikis are Git repositories at `<repo>.wiki.git`. Use the same adapter.
- Credentials: `GIT_ASKPASS` or a credential helper that reads the environment, with `GIT_TERMINAL_PROMPT=0`. Never put a
- `--filter=blob:none` cuts size a great deal, but file content is then fetched on demand. Decide in the GitHub phase

### Two traps that lose history (HIGH)

## GitHub API

| Client | Why not |
|--------|---------|
| githubkit 0.18.0 | Depends on `httpx` and `hishel[httpx]`. Ruled out by the owner's direction. |
| PyGithub 2.11.0 | Built on `requests`, so synchronous. Not evaluated beyond its metadata. |
| gidgethub 6.0.1 | The closest fit: async, works with aiohttp, follows `Link` pagination, has GraphQL. It returns decoded objects, and the journal needs the response bytes and headers, so the useful part is small. |
- **REST first.** Repository-wide lists with `since` exist for issues, issue comments, and review comments, which makes
- **Serialize requests** per token; GitHub's guidance is one at a time, to avoid secondary limits. Read
- **GraphQL only where REST cannot answer.** `userContentEdits` on issues, pull requests, reviews, and comments exposes
- **Repository activity** (`GET /repos/{owner}/{repo}/activity`) returns pushes, force pushes, branch creation and
- Authentication: a token for milestone 1. GitHub App authentication would add JWT signing.

## Atlassian Cloud API

| Need | Endpoint | Notes |
|------|----------|-------|
| Jira issue search | `/rest/api/3/search/jql` | The old `/search` is being removed. Requires a bounded JQL query. `nextPageToken` pagination is sequential, so parallelize by project or time window, not by page. |
| Jira history | `POST /rest/api/3/changelog/bulkfetch` | Up to 1,000 issues per request, filterable by up to 10 fields, oldest first. Far fewer calls than per-issue changelogs. |
| Jira issues by id | `POST /rest/api/3/issue/bulkfetch` | 100 per call, 1,000 only under listed conditions. |
| Jira comments, links | Issue fields and the per-issue comment endpoint | Check in the Jira phase whether embedded comments are complete. |
| Confluence pages | `/wiki/api/v2/spaces/{id}/pages` | Cursor pagination through the `Link` header. |
| Confluence versions | `/wiki/api/v2/pages/{id}/versions` | Accepts `body-format`. One or more calls per page, which dominates backfill time. |
| Confluence comments | v2 footer and inline comment endpoints | Each has its own versions endpoint. |
- Use v3 for Jira and v2 for Confluence. Bodies are structured documents, so normalization needs its own decision.
- Both rate-limit pages say API-token traffic is not subject to the new points quotas and stays under burst limits
- API tokens expire within a year. Scoped tokens must call `https://api.atlassian.com/ex/{jira|confluence}/{cloudId}`,
- Deletions and permission changes do not appear in "updated since" queries. Plan a reconciliation pass.

## Scheduling inside the server

- A sequential loop cannot overlap itself, which is what `max_instances` and `coalesce` exist to handle.
- Checkpoints in the journal are already the durable schedule state. A second job store would be a second writer.
- Catch and record failures inside each loop, so one source cannot cancel the others through the `TaskGroup`.

## CLI

- **cyclopts 5.8.1:** choose it if type-hint-driven commands and native `async def` matter more. It is younger, and its
- **Typer 0.29.5:** not recommended. Below 1.0, six minor versions in 2026, and 0.26 replaced its Click dependency with a

## Configuration

## MCP (milestone 2)

- `@tool(name=..., description=...)` on functions written for MCP gives the narrow surface and separate limits the owner
- Mount `streamable_http_app()` in the FastAPI application. A mounted sub-application's lifespan does not run, so the
- `stdio` is the SDK's default for local servers. Offer it later as a small client of the server if needed.
- Version 2 is new: `FastMCP` became `MCPServer`, and `httpx` became `httpx2`. Most examples online are version 1.

| Alternative | Why not |
|-------------|---------|
| fastapi-mcp 0.4.0 | Generates tools from HTTP routes, the opposite of the requirement. Depends on `httpx` and `requests`. No release since July 2025. |
| fastmcp 4.2.11 | A second framework over the official SDK, released very often. Nothing here needs it. |

## Git LFS alongside prek

## Alternatives Considered

| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| aiohttp | httpx2 | Only if the owner lifts the direction and HTTP/2 or a requests-like API matters. |
| msgspec | orjson | If plain-dict encoding ever dominates a profile. |
| `asyncio.to_thread` per batch | `anyio.open_file` | If the project adopts AnyIO throughout (still open in the runtime record). |
| asyncio loop | APScheduler 3.11 | Cron expressions. |
| click | cyclopts | Native async commands and type-hint parsing. |
| git CLI | pygit2 | Profiling shows process startup dominates on very many small repositories. |
| JSON Lines flat files | SQLite, DuckDB | A later backend behind the same ports; milestone 2's source-time index is the likely first use. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| `httpx`, `httpx2`, `respx`, githubkit, fastapi-mcp | Owner's direction | aiohttp and a fake server |
| `requests`, `jira`, `atlassian-python-api`, PyGithub | Synchronous in an async code base | Thin aiohttp clients |
| `aiofiles` | A thread hop per call, and no added safety | One `to_thread` per batch |
| GitPython | Maintenance mode; leaks in daemons | git CLI |
| `aiohttp-retry`, `backoff` | No release since 2024 and 2022; a second retry layer | tenacity |
| `zstandard`, `backports.zstd` | Standard library on 3.14 | `compression.zstd` |
| `uuid6`, `uuid-utils` | Standard library on 3.14 | `uuid.uuid7` |
| Celery, Redis, any broker | One local process, one writer | asyncio tasks |
| `vcrpy` recordings of real upstreams | Risks committing organization data and tokens | Synthetic fake server |
| Several Uvicorn workers | Breaks the single writer | One worker |

## Stack Patterns by Variant

- Treat it as a spike before promising support.
- aiohttp's support there is limited or absent.
- Keep segments immutable once sealed, written whole.
- `obstore` 0.12.1 and `aiobotocore` 3.10.0 are candidates; neither was evaluated.
- Use `--filter=blob:none` and record that content is not held locally.

## Version Compatibility

| Package | Compatible With | Notes |
|---------|-----------------|-------|
| fastapi 0.168.3 | starlette >=1.6.0, pydantic >=2.9 | Also requires `opentelemetry-api>=1.44.0`. |
| mcp 2.4.0 | pydantic >=2.12, starlette >=0.48 on 3.14 | Brings `httpx2`, `jsonschema`, `pyjwt`, `sse-starlette`, `uvicorn`. |
| msgspec, orjson, uvloop, httptools, pydantic-core | cp314, manylinux amd64 and arm64 | Wheels present on PyPI for the latest versions; no compiler needed in the image. |
| aiohttp 3.14.5, multidict, yarl, whenever 0.11.1 | cp314, manylinux amd64 and arm64 | Compiled wheels present for both platforms; each also ships a pure wheel. |

## Sources

- Context7 `/websites/aiohttp_en_stable`, `/aio-libs/aiohttp`: proxies, middleware, timeouts, pooling, streaming, exceptions, testing, zstd
- Context7 `/websites/jcristharif_msgspec`, `/ijl/orjson`: Raw, lines, format, unknown fields, options
- Context7 `/tinche/aiofiles`, `/websites/anyio_readthedocs_io_en_stable`: file I/O through threads
- Context7 `/modelcontextprotocol/python-sdk`, `/websites/py_sdk_modelcontextprotocol_io`: v2, mounting, transports
- Context7 `/websites/apscheduler_readthedocs_io_en_3_x`, `/agronholm/apscheduler`: 3.x jobs, 4.0 warning
- Context7 `/websites/git-scm`: mirror, prune, cat-file, gc, askpass, partial clone
- Context7 `/libgit2/pygit2`, `/yanyongyu/githubkit`, `/gidgethub/gidgethub`, `/atlassian-api/atlassian-python-api`
- Context7 `/websites/github_en_rest`, `/websites/github_en_graphql`: `since` lists, `userContentEdits`
- Context7 `/websites/fastapi_tiangolo`, `/pydantic/pydantic-settings`, `/websites/prek_j178_dev`, `/websites/tenacity_readthedocs_io_en`, `/brianpugh/cyclopts`, `/fastapi/typer`, `/pallets/click`
- <https://pypi.org/pypi/{package}/json>: versions, dates, wheels, dependencies
- <https://pydantic.dev/docs/httpx2/get-started/migration/>, <https://raw.githubusercontent.com/encode/httpx/master/CHANGELOG.md>
- <https://docs.python.org/3.14/library/compression.zstd.html>
- <https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json>, <https://dac-static.atlassian.com/cloud/confluence/openapi-v2.v3.json>
- <https://developer.atlassian.com/cloud/jira/platform/rate-limiting/>, <https://developer.atlassian.com/cloud/confluence/rate-limiting/>
- <https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api>, <https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api>, <https://docs.github.com/en/rest/repos/repos#list-repository-activities>
- <https://raw.githubusercontent.com/gitpython-developers/GitPython/main/README.md>, <https://raw.githubusercontent.com/Kludex/starlette/main/starlette/testclient.py>
- `rg --help` (ripgrep 15.1.0), `git lfs install --help`

<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->

## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->

## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->

## Project Skills

| Skill | Description | Path |
|-------|-------------|------|
| agentic-eval | Load when adding self-critique, an evaluator-optimizer loop, test-driven refinement, a rubric, or an LLM judge to generated output. Covers choosing the loop, scoring, and stopping rules. Not for building agents with LangChain or LangGraph (python-langchain). | `.claude/skills/agentic-eval/SKILL.md` |
| arc42-documentation | Load when writing, extending, or auditing arc42 architecture chapters in knowledge/architecture/. Covers scaffolding from the template, PlantUML and C4 diagrams, cross-chapter traceability rules, quality scenarios, and Chapter 11 risk IDs. Not for deciding whether a decision needs a record (documentation-and-adrs) or the file format (okf-generate). | `.claude/skills/arc42-documentation/SKILL.md` |
| documentation-and-adrs | Load when deciding whether a choice needs a decision record (ADR), writing a README, changelog, comments, or API docs, or checking whether a doc is stale against its code. Covers what to record, README and changelog shape, prose review, and the drift check. Not for the decision file format (okf-generate) or arc42 chapters (arc42-documentation). | `.claude/skills/documentation-and-adrs/SKILL.md` |
| git-commit | Load when asked to commit, to split changes into several commits, or for a conventional commit. Covers staging one logical change, the message, committing during a merge or conflict, and safety rules. Not for pushing, pull requests, rebasing, or writing a message without committing. | `.claude/skills/git-commit/SKILL.md` |
| okf-consume | Answer questions from an Open Knowledge Format (OKF) bundle, a directory of Markdown files with YAML frontmatter, and report the provenance, trust tier, freshness, and attestation status of every concept used. Use this skill when the user points at an OKF bundle or at a directory of Markdown files with index.md files and frontmatter type fields; asks what a metric, table, policy, or procedure means according to that bundle; asks for a number that the bundle defines with an Attested Computation; or asks which concepts are stale, deprecated, or unverified. | `.claude/skills/okf-consume/SKILL.md` |
| okf-generate | Create, update, migrate, repair, or validate an Open Knowledge Format (OKF) v0.3 bundle, including recording a verification. An OKF bundle is a directory of Markdown files with YAML frontmatter that documents data assets, metrics, policies, and procedures for people and agents. Use this skill when the user asks to write, generate, bootstrap, enrich, or migrate OKF documents or a knowledge bundle; to document tables, datasets, metrics, APIs, or playbooks in OKF; to add provenance, trust, lifecycle, or attested-computation fields; or to check a bundle for OKF conformance. Use this skill, not okf-consume, to repair a bundle or to record a verification. | `.claude/skills/okf-generate/SKILL.md` |
| opentelemetry-collector | Load when writing or reviewing OpenTelemetry Collector configuration: pipelines, processor order, queues and batching, OTTL transform or filter rules, sampling, connectors, TLS, authentication, redaction, or running the Collector in Docker Compose. Covers Collector YAML and its validation. Not for instrumenting Python code (python-opentelemetry). | `.claude/skills/opentelemetry-collector/SKILL.md` |
| python-anti-patterns | Load when reviewing Python code before a merge, finalizing an implementation, or tracing a bug to a known bad practice. Covers a one-line-per-item checklist that names the skill owning each fix. Not for designing new code (python-design-patterns) or for lint and formatting rules (python-code-style). | `.claude/skills/python-anti-patterns/SKILL.md` |
| python-architecture-patterns | Load when structuring code as Hexagonal or Clean Architecture: a use case, port, adapter, repository, unit of work, or connector factory, an aggregate, value object, or domain event, or a broken import contract. Covers layer rules and persistence. Not for whether to abstract (python-design-patterns) or the directory tree (python-project-structure). | `.claude/skills/python-architecture-patterns/SKILL.md` |
| python-async | Load when writing or reviewing asyncio code: running coroutines concurrently, task groups, cancellation, asyncio.timeout, semaphores and queues, or calling blocking code from async code and the reverse. Covers structured concurrency on Python 3.14. Not for retries and backoff (python-resilience) or async tests (python-testing). | `.claude/skills/python-async/SKILL.md` |
| python-background-jobs | Load when moving work out of a request into a job queue or worker: returning a job ID, job state and status polling, idempotent handlers, duplicate delivery, dead letters, job timeouts, or chained jobs. Covers broker-agnostic patterns. Not for retry policy (python-resilience) or asyncio concurrency (python-async). | `.claude/skills/python-background-jobs/SKILL.md` |
| python-code-style | Load when configuring Ruff, fixing a lint or format failure, naming a module, class, function, or constant, ordering imports, writing a docstring or comment, or changing commit hooks or the CI gate. Covers the Ruff rule set, naming, docstrings, prek hooks, CI. Not for type checker settings (python-type-safety) or READMEs (documentation-and-adrs). | `.claude/skills/python-code-style/SKILL.md` |
| python-configuration | Load when adding or changing application settings: reading environment variables, a pydantic-settings class, .env files, secrets, per-environment values, or startup failure on bad configuration. Covers typed settings that fail fast and keep secrets out of output. Not for validating request or user input (python-error-handling). | `.claude/skills/python-configuration/SKILL.md` |
| python-design-patterns | Load when deciding whether to add an abstraction, splitting a class or function that does too much, choosing inheritance or composition, or wiring dependencies so code can be tested. Covers those judgment calls and their failure cases. Not for Clean, Hexagonal, or DDD structure (python-architecture-patterns). | `.claude/skills/python-design-patterns/SKILL.md` |
| python-error-handling | Load when validating input at a boundary, parsing external data into domain types, designing an exception hierarchy, re-raising with a cause, or reporting partial failures from a batch. Covers what to raise and where to catch it. Not for retries and timeouts (python-resilience) or settings validation (python-configuration). | `.claude/skills/python-error-handling/SKILL.md` |
| python-fastapi | Load when building or changing a FastAPI application: the app factory, lifespan, typed state, routers, Annotated providers, the error handler, the SQLAlchemy unit of work, CORS, JWT and password auth, or tests through the HTTP client. Not for connector factories (python-architecture-patterns) or settings classes (python-configuration). | `.claude/skills/python-fastapi/SKILL.md` |
| python-langchain | Load when building an LLM agent or workflow with LangChain or LangGraph: create_agent, tools, state, checkpointers and memory, streaming, retrieval graphs, multi-agent routing, or testing an agent with a fake model. Covers construction and wiring. Not for evaluation loops, rubrics, or LLM judges (agentic-eval). | `.claude/skills/python-langchain/SKILL.md` |
| python-opentelemetry | Load when adding or reviewing OpenTelemetry in Python code: SDK setup, zero-code instrumentation, spans, metrics, log correlation, attribute names and cardinality, context propagation, GenAI spans and token metrics, or Claude Code telemetry settings. Covers application-side instrumentation. Not for Collector configuration (opentelemetry-collector). | `.claude/skills/python-opentelemetry/SKILL.md` |
| python-packaging | Load when writing `[build-system]` or `[project]` metadata, adding a CLI or plugin entry point, shipping data files, setting the version, building a wheel and sdist, or publishing a package. Covers Hatchling with hatch-vcs, `uv build`, and `uv publish`. Not for dependencies and lockfiles (python-uv) or directory layout (python-project-structure). | `.claude/skills/python-packaging/SKILL.md` |
| python-performance | Load when Python code is slow or uses too much memory: finding the bottleneck, profiling CPU or allocations, inspecting a running or hung process, benchmarking a change, or tracking a leak. Covers the profiling procedure and which tool answers which question. Not for asyncio concurrency design (python-async). | `.claude/skills/python-performance/SKILL.md` |
| python-project-structure | Load when laying out a Python project, deciding where a module, package, or test file goes, splitting a file that grew too large, or defining a public API with `__all__`. Covers the `src/` layout, module boundaries, file naming, and `tests/`. Not for build metadata (python-packaging) or Clean and Hexagonal layering (python-architecture-patterns). | `.claude/skills/python-project-structure/SKILL.md` |
| python-resilience | Load when adding retries, exponential backoff, a timeout on a network call, a circuit breaker, or a fallback for a failing dependency, or when deciding which errors are transient. Covers tenacity and httpx policy. Not for asyncio.timeout and cancellation (python-async) or testing retries (python-testing). | `.claude/skills/python-resilience/SKILL.md` |
| python-testing | Load when writing, fixing, or configuring Python tests: fixtures, parametrization, mocks and fakes, async tests, tests of retries and timeouts, time control, markers, coverage, or pytest settings. Covers pytest practice for this repository. Not for the retry code itself (python-resilience) or FastAPI test clients (python-fastapi). | `.claude/skills/python-testing/SKILL.md` |
| python-timestamps | Load when creating, parsing, storing, comparing, or formatting a timestamp, date-time, or time zone, or when code reaches for the standard-library datetime module. Covers Whenever ZonedDateTime values, the RFC 9557 text format, and an injected clock. Not for Ruff's datetime rules (python-code-style) or test fixtures (python-testing). | `.claude/skills/python-timestamps/SKILL.md` |
| python-type-safety | Load when adding or fixing type annotations, writing a generic class or function, defining a Protocol, narrowing a union, silencing a type error, or configuring the type checker. Covers Python 3.14 typing syntax and ty configuration and suppressions. Not for lint and format settings (python-code-style) or exception design (python-error-handling). | `.claude/skills/python-type-safety/SKILL.md` |
| python-uv | Load when creating or syncing a Python environment, adding, removing, or upgrading a dependency, locking, installing a Python version, running `uv run`, or writing the Python container image. Covers uv commands, version ranges, the release cooldown, workspaces, CI setup, and the Dockerfile. Not for build metadata or publishing (python-packaging). | `.claude/skills/python-uv/SKILL.md` |
| skill-sync-plan | Plan a reference-skill sync: inventory .reference/* skills against .claude/skills, resolve conflicts, and get a consolidation plan approved. Phase 1 of 3. Run only when the user invokes /skill-sync-plan or explicitly asks to plan a reference-skill sync. Not for ordinary coding work. | `.claude/skills/skill-sync-plan/SKILL.md` |
| skill-sync-review | Finish a reference-skill sync: validate the active skills, compare token cost to the plan's baseline, log the run, and propose commits. Phase 3 of 3. Run only when the user invokes /skill-sync-review or explicitly asks to review or finish a reference-skill sync. Not for code review. | `.claude/skills/skill-sync-review/SKILL.md` |
| skill-sync-write | Write the consolidated skills into .claude/skills from the approved sync plan, every remaining batch, with verified, secure, condensed content. Phase 2 of 3. Run only when the user invokes /skill-sync-write or explicitly asks to write skills from the approved sync plan. Not for ordinary coding work. | `.claude/skills/skill-sync-write/SKILL.md` |
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->

## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-fast` for a trivial task inline, with no subagents and no PLAN.md
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->

<!-- GSD:profile-start -->

## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->

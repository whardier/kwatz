# Stack Research

**Domain:** Local, time-ordered mirror of Jira Cloud, Confluence Cloud, and GitHub (Python 3.14, async, flat-file journal, always-on FastAPI server in Docker)
**Researched:** 2026-12-22
**Confidence:** HIGH for the libraries and the storage-side mechanics; MEDIUM for upstream API behavior (read from documentation, not exercised against a real tenant)

Context7 was available and used for library facts. Versions come from the PyPI JSON API on 2026-12-22. Endpoint facts
come from Atlassian's OpenAPI files and the GitHub and Atlassian documentation by URL. Items marked **measured** or
**tested** were run locally in a scratch directory on Python 3.14.4 and git 2.56.1, with synthetic data.

## Short answer

Decided after this research, on 2026-12-22. These override the text below where they differ:

- **Decided after this research, on 2026-12-22.** The next five items override anything below that differs.
- **MCP:** the MCP door is a thin implementation written in the project. No official `mcp` SDK, no FastAPI-MCP, no
  other MCP framework (`knowledge/decisions/2026-12-22-mcp-server.md`). Ignore the `mcp` rows and the "MCP" section
  below, and no `httpx2` enters the lockfile through it.
- **GitHub:** REST only, no GraphQL. Both a personal access token and a GitHub App are supported.
- **Git:** a working copy of every branch is kept, and commit records are written per branch with the code change.
- **Timestamps:** stored in UTC, with no original offset kept in normalized records.
- **Scope:** attachment bytes are ingested for Jira and Confluence.

The research's own short answer:

- HTTP: `aiohttp`. Thin hand-written clients for all three upstreams. No upstream SDK.
- JSON: `msgspec` only. Do not add `orjson`.
- Files: blocking I/O in a plain function, called once per batch with `asyncio.to_thread`. No file library.
- Git: the `git` CLI through `asyncio.create_subprocess_exec`. No Git library.
- Compression: the standard library's `compression.zstd`. No package.
- Scheduling and locking: standard library. No scheduler package.
- CLI: `click`. MCP (milestone 2): the research recommended the official `mcp` SDK; superseded by the MCP item above.

## Conflicts with recorded decisions

No recorded decision on this list needs reversing for the stack: Python 3.14, uv, Ruff, ty, Hatchling, pytest, FastAPI,
hexagonal architecture, and Whenever all fit. Points that need action:

| Point | Detail |
|-------|--------|
| Timestamps record versus the owner's UTC direction | `PROJECT.md` wants UTC and no named zone. The adopted record requires `ZonedDateTime` and RFC 9557. This needs a new record. It does not change the library: **tested**, `whenever.Instant.parse_iso` and `OffsetDateTime.parse_iso` accept `+0000`, `-0800`, `-08:00`, and `Z`, including Jira's colon-less form. |
| "httpx out of consideration" versus `mcp` 2.x | `mcp` 2.4.0 has a hard dependency on `httpx2`, and Starlette's `TestClient` asks for `httpx2`. Milestone 2 cannot use the official MCP SDK and also keep `httpx2` out of the lockfile. Recommended reading of the direction: no project code imports `httpx` or `httpx2`; a transitive dependency is accepted. The owner has to confirm. |
| Skills teach httpx | Already listed in `TODO.md`. The `python-resilience` retry predicate is wrong for aiohttp; do not copy it. |
| Version targets | No library has a row. The project needs rows before a skill may pin any of these. |
| prek version | The target is 0.6. The installed `prek` here is 0.5.3. |

## Recommended Stack

### Core Technologies

Specifiers follow the dependencies record (compatible release). `uv.lock` holds exact versions. The three-day cooldown
excludes anything published after 2026-12-19, so `fastapi` resolves to 0.168.3, not 0.168.4.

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

Dependencies belong to the package that uses them: `msgspec` in the storage and ingest packages, `fastapi` and
`uvicorn` in the server package, `click` in the CLI package. `kwatz-core` should depend on `whenever` and nothing that
does I/O. Package names are not decided, so this shows the set:

```bash
uv add --package <member> "aiohttp~=3.14" "tenacity~=9.2" "msgspec~=0.23.0" "whenever~=0.11.1"
uv add --package <server> "fastapi~=0.168.3" "uvicorn~=0.58.0" "uvloop~=0.24.0" "httptools~=0.9.0" \
  "pydantic~=2.14" "pydantic-settings~=2.16"
uv add --package <cli> "click~=8.5"
```

Container image: `python:3.14-slim` pinned by digest, plus `git`, `ripgrep`, and `zstd` from apt. `git-lfs` is not
needed at run time.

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

Retry predicate for aiohttp: `ClientConnectionError` (includes `ServerTimeoutError`, `ServerDisconnectedError`),
`ClientPayloadError`, `TimeoutError`, and HTTP 429, 502, 503, 504. All aiohttp errors derive from
`aiohttp.ClientError`. GitHub can also signal rate limiting with 403, so the GitHub adapter has to read the headers
before treating a 403 as an authorization failure.

### What "httpx2" is

It is a real package: a fork of `httpx` 0.28.1 maintained by Pydantic Services Inc., installed and imported as
`httpx2`, with `httpcore2` as its transport. Latest is 2.18.1 (2026-12-07), Python 3.11 or newer. It verifies TLS
against the operating system's trust store instead of `certifi`. `mcp` 2.x moved to it.

Original `httpx` is not archived: 0.29.0 was released on 2026-11-26, after nearly two years without a stable release,
with 1.0 development pre-releases in between. Community threads cite that gap and closed contribution channels as the
reason for the fork. Those accounts are web search results and were not verified (LOW). The owner's choice of aiohttp
does not depend on them.

## Async file I/O: what it really is

Python's asyncio has no asynchronous file API. `aiofiles` runs each call through `loop.run_in_executor`, and AnyIO's
`open_file` and `Path` run each call in a worker thread. Both are thread pools with a file-like interface. The one
exception looked at, `aiofile`, offers Linux AIO or io_uring back ends; it adds a native dependency and platform
differences for no benefit at this write rate.

The cost is one thread hop per call. **Measured**, appending 2,000 records of about 5 KB:

| Approach | Time |
|----------|------|
| `aiofiles`, one `write` per record | 74 ms |
| `asyncio.to_thread` per record | 72 ms |
| One `asyncio.to_thread` for the whole batch, with flush and fsync | 2.5 ms |

The scratch directory is tmpfs, so fsync cost is not represented. The ratio between per-call and per-batch dispatch is
what carries over.

**Recommendation (HIGH):** write the journal adapter as ordinary blocking code (`open`, `writelines`, `flush`,
`os.fsync`, `os.replace`) and call it once per batch with `await asyncio.to_thread(...)`. It is standard library, has no
churn, is easy to test synchronously, and keeps "one batch, one fsync, one checkpoint" in one place. Run all writes
through one writer task so appends cannot interleave. Do not add `aiofiles` or `aiofile`.

For crash safety: fsync the file, `os.replace` for atomic publication, then fsync the directory.

For the single writer: `fcntl.flock` on a lock file in the store, taken at server start, plus one Uvicorn worker.
Prefer a Docker named volume or a Linux bind mount; lock and fsync behavior across Docker Desktop's file sharing was
not checked. `fcntl` is POSIX only; if native Windows binaries ever matter, `filelock` is the replacement.

## JSON and JSON Lines

**Measured** on a 548 KB page of 100 synthetic issues, one machine:

| Operation | stdlib `json` | `orjson` 3.13.0 | `msgspec` 0.23.0 |
|-----------|---------------|-----------------|------------------|
| Decode, untyped | 1.17 ms | 0.52 ms | 0.54 ms |
| Split into per-item raw bytes, decoding `id` and `key` | n/a | n/a | 0.44 ms |
| Encode from dicts | 1.21 ms | 0.15 ms | 0.26 ms |

**Use `msgspec` alone (HIGH).**

- `orjson` encodes plain dicts faster. msgspec's own benchmarks show its `Struct` encode and decode as fastest, which
  is the case the journal is in.
- `msgspec.Raw` keeps each item byte for byte (**tested**).
- **Tested:** `orjson.loads` turned a 30-digit integer into a float. msgspec kept it exact.
- `msgspec.json.format(buf, indent=-1)` removes newlines from a raw payload without altering numbers such as `1.50` or
  `1e3` (**tested**), so a payload can sit on one JSON Lines line. Store a hash of the bytes as received with it.
- `Encoder.encode_lines`, `Encoder.encode_into`, and `Decoder.decode_lines` cover JSON Lines.
- Unknown fields are skipped by default, so upstream additions do not break decoding.

Rules: decode only the fields that are needed into `Struct` types inside the adapter; never rebuild a raw payload from
a decoded object. Read large journal files line by line, not with one `decode_lines` call. On recovery, treat an
unterminated last line as not written. Domain objects stay frozen dataclasses, per the recorded decisions.

`pysimdjson`, `ujson`, and `jiter` add nothing over this.

## Compression

Use `compression.zstd` (standard library), level 3. Do not install `zstandard`, `backports.zstd`, `lz4`, or `brotli`.

**Measured** on 3,000 unique synthetic records (14.6 MB):

| Method | Ratio | Compress | Decompress |
|--------|-------|----------|------------|
| Level 1, one stream | 4.0 | 482 MB/s | 1004 MB/s |
| Level 3, one stream | 4.4 | 277 MB/s | 1050 MB/s |
| Level 9, one stream | 4.7 | 75 MB/s | 1001 MB/s |
| Level 19, one stream | 5.3 | 4 MB/s | 907 MB/s |
| Level 3, one frame per record | 2.6 | | |
| Level 3, per record with a trained dictionary | 4.0 | | |

Real ratios will differ. The shape should hold: compress many records together, and do not go above level 3 by default.

The ripgrep requirement constrains this. `rg -z` searches zstd files but needs the `zstd` binary on `PATH`, and by
default it says nothing when the binary is missing. Recommended (MEDIUM, an architecture choice):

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
  checked had 54 branches and 11,858 pull refs, so size the initial clone for that.
- Record branch movement by diffing `git for-each-ref` output before and after each fetch.
- Read commits with `git log` or `git rev-list` using `-z` and a custom `--format`, and objects through one
  `git cat-file --batch-command --buffer` process.
- Wikis are Git repositories at `<repo>.wiki.git`. Use the same adapter.
- Credentials: `GIT_ASKPASS` or a credential helper that reads the environment, with `GIT_TERMINAL_PROMPT=0`. Never put a
  token in the remote URL; it is saved in the repository's config.
- `--filter=blob:none` cuts size a great deal, but file content is then fetched on demand. Decide in the GitHub phase
  whether "every branch at the commit level" includes content.

### Two traps that lose history (HIGH)

1. **Garbage collection.** After a force push, old commits become unreachable, and `git gc` prunes them after two weeks
   by default. Set `gc.pruneExpire=never` (or `gc.auto=0`) in every mirror.
2. **Pin refs are pruned.** **Tested:** a local ref such as `refs/kwatz/pin/x` in a mirror is deleted by
   `git fetch --prune`, because the refspec is `+refs/*:refs/*`. Adding the negative refspec `^refs/kwatz/*` keeps it.
   Pin every old tip this way.

## GitHub API

**Write a thin client on aiohttp (HIGH).**

| Client | Why not |
|--------|---------|
| githubkit 0.18.0 | Depends on `httpx` and `hishel[httpx]`. Ruled out by the owner's direction. |
| PyGithub 2.11.0 | Built on `requests`, so synchronous. Not evaluated beyond its metadata. |
| gidgethub 6.0.1 | The closest fit: async, works with aiohttp, follows `Link` pagination, has GraphQL. It returns decoded objects, and the journal needs the response bytes and headers, so the useful part is small. |

- **REST first.** Repository-wide lists with `since` exist for issues, issue comments, and review comments, which makes
  incremental sync cheap. Keep the `Link` header URL as the checkpoint. Reviews are per pull request.
- **Serialize requests** per token; GitHub's guidance is one at a time, to avoid secondary limits. Read
  `retry-after`, `x-ratelimit-remaining`, `x-ratelimit-reset`. Authorized `304` replies to `If-None-Match` do not count
  against the primary limit.
- **GraphQL only where REST cannot answer.** `userContentEdits` on issues, pull requests, reviews, and comments exposes
  body edit history, which matters for a time series. What its `diff` field returns needs a spike. GraphQL limits:
  points per hour, 100 per connection page, 500,000 nodes, 10-second timeout, partial results on resource limits.
- **Repository activity** (`GET /repos/{owner}/{repo}/activity`) returns pushes, force pushes, branch creation and
  deletion, and merges, each with `before`, `after`, and `timestamp`. This recovers some branch history that
  `PROJECT.md` treats as unrecoverable. On the one public repository checked, the oldest entry was from March 2023;
  retention is not documented (MEDIUM).
- Authentication: a token for milestone 1. GitHub App authentication would add JWT signing.

## Atlassian Cloud API

**Write thin clients on aiohttp (HIGH).** `atlassian-python-api` 5.0.9 and `jira` 3.10.5 are both synchronous and built
on `requests`. The Atlassian surface needed is a handful of GET and POST calls with cursor pagination.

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
  (MEDIUM; re-check in the phase). Honor `Retry-After` and `RateLimit-Reason`.
- API tokens expire within a year. Scoped tokens must call `https://api.atlassian.com/ex/{jira|confluence}/{cloudId}`,
  so make the base URL and cloud ID configuration (web search, MEDIUM).
- Deletions and permission changes do not appear in "updated since" queries. Plan a reconciliation pass.

## Scheduling inside the server

**Use a plain asyncio loop (HIGH).** The lifespan starts one supervisor task holding a `TaskGroup`, one loop per source:
run, record the checkpoint, sleep until the next due time or until a "run now" event. Cancel and await it in `finally`,
as the lifecycle record requires.

- A sequential loop cannot overlap itself, which is what `max_instances` and `coalesce` exist to handle.
- Checkpoints in the journal are already the durable schedule state. A second job store would be a second writer.
- Catch and record failures inside each loop, so one source cannot cancel the others through the `TaskGroup`.

APScheduler 4 is a pre-release whose README says not to use it in production. APScheduler 3.11 is sound, but it works in
standard-library `datetime`, which the timestamps decision keeps out of project code. Choose it only if cron expressions
become a requirement. No task queue or broker.

## CLI

**click (MEDIUM).** Already installed through Uvicorn, and the calmest of the three. Commands are synchronous
functions; wrap each in `asyncio.run` with one small decorator.

While the server runs, the CLI changes the store only by calling the server over HTTP. It never opens the journal for
writing.

- **cyclopts 5.8.1:** choose it if type-hint-driven commands and native `async def` matter more. It is younger, and its
  major version has moved five times since December 2023.
- **Typer 0.29.5:** not recommended. Below 1.0, six minor versions in 2026, and 0.26 replaced its Click dependency with a
  vendored copy.

## Configuration

`pydantic-settings`, one class in `infrastructure/`, as recorded. `KWATZ_` environment variables, `SecretStr` for tokens,
`env_nested_delimiter` for nested values.

Lists of projects, spaces, and repositories with per-source options do not fit environment variables well. Add
`TomlConfigSettingsSource` through `settings_customise_sources`, ordered **below** the environment, for scopes only.
TOML is read by the standard library; YAML would add PyYAML. Secrets stay out of the file. This extends the lifecycle
record's "values are passed in as environment variables", so it needs a record.

## MCP (milestone 2)

**Official `mcp` SDK, `MCPServer`, hand-written tools (MEDIUM).**

- `@tool(name=..., description=...)` on functions written for MCP gives the narrow surface and separate limits the owner
  wants. Tools call the same use cases as the HTTP routes.
- Mount `streamable_http_app()` in the FastAPI application. A mounted sub-application's lifespan does not run, so the
  host lifespan must enter `mcp.session_manager.run()`. This agrees with the lifecycle record's own check.
- `stdio` is the SDK's default for local servers. Offer it later as a small client of the server if needed.
- Version 2 is new: `FastMCP` became `MCPServer`, and `httpx` became `httpx2`. Most examples online are version 1.

| Alternative | Why not |
|-------------|---------|
| fastapi-mcp 0.4.0 | Generates tools from HTTP routes, the opposite of the requirement. Depends on `httpx` and `requests`. No release since July 2025. |
| fastmcp 4.2.11 | A second framework over the official SDK, released very often. Nothing here needs it. |

Nothing in milestone 1 should depend on `mcp`.

## Git LFS alongside prek

**Tested** with prek 0.5.3 and git-lfs 3.8.1 in a throwaway repository:

1. `git lfs install --local`. It adds `pre-push`, `post-checkout`, `post-commit`, and `post-merge` hooks. This repository
   has only `pre-commit`, so nothing collides.
2. `git lfs track "docs/assets/**"` and commit `.gitattributes` **before** adding the image.
3. Add the image. `check-added-large-files` passed a 2 MB LFS-tracked file and rejected the same size untracked.
4. Keep prek installing `pre-commit` (and later `commit-msg`) only.

If prek ever installs `pre-push`, it moves the LFS hook to `pre-push.legacy` and runs both. `prek install --force` would
then remove the LFS hook, and pushes would send pointer files without their content. Whether legacy mode forwards the
push's standard input to git-lfs was not tested.

Each clone needs `git-lfs` installed before the image appears. GitHub's LFS storage and bandwidth quotas were not
checked. The image is a JPEG named `.png`; renaming it is the owner's call.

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

**If a proxy must be reached over `https://` or SOCKS:**
- Treat it as a spike before promising support.
- aiohttp's support there is limited or absent.

**If the store moves to object storage:**
- Keep segments immutable once sealed, written whole.
- `obstore` 0.12.1 and `aiobotocore` 3.10.0 are candidates; neither was evaluated.

**If a mirror repository is too large:**
- Use `--filter=blob:none` and record that content is not held locally.

## Version Compatibility

| Package | Compatible With | Notes |
|---------|-----------------|-------|
| fastapi 0.168.3 | starlette >=1.6.0, pydantic >=2.9 | Also requires `opentelemetry-api>=1.44.0`. |
| mcp 2.4.0 | pydantic >=2.12, starlette >=0.48 on 3.14 | Brings `httpx2`, `jsonschema`, `pyjwt`, `sse-starlette`, `uvicorn`. |
| msgspec, orjson, uvloop, httptools, pydantic-core | cp314, manylinux amd64 and arm64 | Wheels present on PyPI for the latest versions; no compiler needed in the image. |
| aiohttp 3.14.5, multidict, yarl, whenever 0.11.1 | cp314, manylinux amd64 and arm64 | Compiled wheels present for both platforms; each also ships a pure wheel. |

## Sources

Confidence tiers from `gsd-tools classify-confidence`: Context7 MEDIUM, direct page fetch LOW (MEDIUM when a search
agrees), web search LOW. Ratings in the tables also count PyPI metadata and local tests.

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

---
*Stack research for: local time-ordered mirror of Jira, Confluence, and GitHub*
*Researched: 2026-12-22*

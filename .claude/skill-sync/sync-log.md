# Reference skill sync log

Durable cross-run log of syncing reference skills (`.reference/*`) into active skills (`.claude/skills`). Read it before
a sync to see prior resolutions; each run adds or refreshes its own dated section and preserves earlier entries.

Newest run first. Each run records the reference roots it read, routing collisions, prescriptive contradictions, and how
each was resolved. On a re-run of the same date, refresh that date's section in place. New resolution rows take the
next free R (routing) or C (contradiction) ID.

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

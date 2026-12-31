# Knowledge log

## 2026-12-30

* **Update**: Added the open points of each decision under its entry in the
  [decisions index](decisions/index.md).

## 2026-12-29

* **Creation**: At the project owner's direction, drafted
  [No socket guards in tests](decisions/2026-12-29-no-socket-guards.md), so that a skill sync leaves the guard out. The project owner then marked it adopted.
* **Update**: At the project owner's direction, removed the network guard from the adopted
  [Python testing](decisions/2026-12-22-python-testing.md) record, rewritten in place, and removed the draft on the
  guard's reach.
* **Update**: In Python testing in the workspace (since removed), recorded the owner's answer
  on each limit of the test network guard. The record stays a draft.

## 2026-12-23

* **Update**: At the project owner's direction, merged the two timestamp records into one,
  [Timestamps](decisions/2026-12-22-timestamps.md), rewritten in place: every timestamp is UTC inside Kwatz, text uses
  RFC 9557, and a range query may name a time zone to get its results back in that zone. The planning files follow.
* **Update**: At the project owner's direction, rewrote the adopted
  [service runtime](decisions/2026-12-22-python-service-runtime.md) record in place. It now states what the project
  adopts, async first on FastAPI and Uvicorn as a long-running local service, and lists function platforms among the
  alternatives that are out of scope.
* **Update**: At the project owner's direction, removed three more records that `DEVELOPMENT.md` and the
  `python-testing` skill already cover: the check command, commit hooks on merges, and async testing.
* **Update**: At the project owner's direction, removed ten records that held tool settings and workflow rules, not
  decisions about the system: failing-test commits, ranges between Kwatz packages, CLI dependencies, undeclared
  imports, package versions, import contracts, guardrail self-checks, Context7 for GSD agents, the first commit hooks
  record, and the deprecated five-valued status record. What they said is in `DEVELOPMENT.md` and in comments beside
  the settings. Three adopted records that linked to them had those links reworded.
* **Update**: At the project owner's direction, every decision record now opens its Context with a Derivation paragraph:
  where the decision came from, how it was reached, and its sources. The paragraphs were written from the Claude Code
  session transcripts and the planning files. The decisions themselves are unchanged.
* **Update**: At the project owner's direction, renamed the HTTP client record to
  [preferred HTTP client](decisions/2026-12-22-preferred-http-client.md). Its text is unchanged.
* **Update**: At the project owner's direction, deleted the draft record on Ruff not formatting Markdown. The setting
  and its reason are a comment in the root `pyproject.toml`.
* **Update**: At the project owner's direction, a decision not to use, build, or do something is now named `no-<thing>`.
  Renamed three records: [no arm64 testing](decisions/2026-12-22-no-arm64-testing.md),
  [no authentication](decisions/2026-12-22-no-authentication.md), and [no MCP SDK](decisions/2026-12-22-no-mcp-sdk.md).
  Their text is unchanged.
* **Update**: At the project owner's direction, the `httpx` ban is no longer enforced by tools. The Ruff rule, the
  import contract, and their tests were removed, the draft record on enforcing the ban was deleted, and the adopted
  [HTTP client](decisions/2026-12-22-preferred-http-client.md) record was rewritten in place as a preference: aiohttp
  for Kwatz's own code, and a direct dependency that needs httpx or httpx2 is weighed before it is taken.
* **Update**: The project owner gave ADR statuses. Adopted:
  [container testing](decisions/2026-12-22-no-arm64-testing.md), check command (since removed),
  [project layout](decisions/2026-12-22-project-layout.md),
  timestamps in storage (since merged into the timestamps record), [workspace](decisions/2026-12-22-uv-workspace.md),
  Context7 for every GSD agent (since removed),
  commit hooks on merges (since removed). Provisional:
  [security posture](decisions/2026-12-22-no-authentication.md). The other drafts stay drafts for now.
* **Update**: The project owner accepted the risk in the draft
  Commit hooks on merges (since removed) that Ruff's leftovers from an aborted merge go into a
  later commit. The record stays a draft, and its other risks are unchanged.
* **Update**: Extended the draft Commit hooks on merges (since removed): what Ruff rewrites
  outside a refused merge stays after the abort, as a residual risk, and a Ruff that only reports on merges as an
  alternative. The project owner has not been asked and has not accepted the risk.
* **Update**: Extended the draft keeping the checks complete (since removed): the
  parity test now compares the checks of `uv run poe check` and the commit hooks both ways, so a check dropped from the
  command fails a test, and a check taken out of both lists still goes unnoticed. The project owner has not been asked.
* **Update**: Extended the draft Commit hooks on merges (since removed): how to abort a merge
  after Ruff rewrote a file, the packages that an aborted merge leaves installed, as a residual risk, and `git am` among
  the commands that run no check. The project owner has not been asked and has not accepted the risk.
* **Update**: Extended the draft keeping the checks complete (since removed): a commit
  hook now counts only when it holds no setting but those the parity test lists, and setup has to run `prek install`.
  The project owner has not been asked.
* **Creation**: Drafted Context7 for every GSD agent (since removed): the GSD
  config now grants the Context7 tools to all agents. The project owner agreed to the change and has not reviewed the
  record.
* **Update**: Rewrote two drafts after the gap fixes of roadmap Phase 1:
  Python testing in the workspace (since removed) now describes guards for the whole run and
  what they still do not stop, and keeping the checks complete (since removed) follows.
  The project owner has not been asked and has accepted none of the limits.
* **Update**: Rewrote one sentence of the draft
  keeping the checks complete (since removed): the parity test requires each check on
  commits and on merges, and compares whole commands.
* **Creation**: Drafted Commit hooks on merges (since removed): every check of
  `uv run poe check` now runs before a merge commit as well. The project owner has not been asked.
* **Creation**: Drafted Python testing in the workspace (since removed): the test paths, and a
  network guard that stops `socket.connect` only, which is less than the
  [testing](decisions/2026-12-22-python-testing.md) record says. The project owner has not been asked.
* **Update**: At the end of roadmap Phase 1, rewrote three drafts to match the finished code:
  package rules (since removed),
  package versions (since removed), and
  keeping the checks complete (since removed).
* **Update**: Added poethepoet, setuptools-scm, and deptry to the [version targets](standards/version-targets.md). The
  project owner approved them among the fifteen direct packages at the Phase 1 dependency checkpoint.
* **Open**: Not yet accepted by the project owner: the commit hooks check, and Ruff can rewrite, Python files that Git
  does not track; the network guard stops `socket.connect` only; and a dynamic import through `importlib` escapes the
  package and core contracts, where it was accepted for the `httpx` ban alone.
* **Open**: Phase 1 enforces the `httpx` ban. The other half of requirement WORK-05, outbound HTTP through aiohttp,
  waits for Phase 4.
* **Update**: A plain `uv sync` reaches every member of the virtual root with uv 0.14.0, which the
  [workspace](decisions/2026-12-22-uv-workspace.md) record left open.
* **Creation**: While roadmap Phase 1 was planned, recorded the project owner's answers as provisional:
  Undeclared imports. deptry runs once per package (since removed),
  CLI dependencies. kwatz-cli may depend on kwatz-core (since removed),
  Dependencies between Kwatz packages use ~= ranges (since removed),
  Failing-test commits skip the test and type hooks (since removed).
* **Creation**: Drafted the choices the owner has not been asked about: Enforcing the httpx ban with Ruff and an import
  contract (since deleted),
  Package rules as import-linter layers and narrow contracts (since removed),
  Package versions from per-package Git tags (since removed), Ruff does not format Markdown
  (since deleted), Tests that keep the checks complete (since removed).

## 2026-12-22

* **Update**: While discussing roadmap Phase 1, the project owner settled the open points and moved
  [workspace](decisions/2026-12-22-uv-workspace.md) and [project layout](decisions/2026-12-22-project-layout.md) to
  provisional, both rewritten first, and commit hooks (since removed),
  [HTTP client](decisions/2026-12-22-preferred-http-client.md), and
  [binary assets](decisions/2026-12-22-binary-assets.md) to adopted. Nine Python skills still assume httpx (`TODO.md`),
  and the Python hooks are not yet in `prek.toml`.
* **Creation**: Recorded the provisional check command (since removed) decision: poethepoet,
  with the type check and tests on every commit.
* **Creation**: Drafted nine decisions from the Key Decisions in `.planning/PROJECT.md` and the scoping of
  `.planning/REQUIREMENTS.md`, each stated by the project owner while the project was defined:
  [project scope](decisions/2026-12-22-project-scope-and-milestones.md), [journal](decisions/2026-12-22-journal.md),
  [server and ingest](decisions/2026-12-22-server-and-ingest.md),
  [http client](decisions/2026-12-22-preferred-http-client.md),
  timestamps in storage (since merged into the timestamps record),
  [security posture](decisions/2026-12-22-no-authentication.md),
  [container testing](decisions/2026-12-22-no-arm64-testing.md),
  [git and github ingest](decisions/2026-12-22-git-and-github-ingest.md),
  [binary assets](decisions/2026-12-22-binary-assets.md). None is agreed as written yet.
* **Update**: The project owner moved the [MCP server](decisions/2026-12-22-no-mcp-sdk.md) decision to provisional.
* **Creation**: Drafted the [MCP server](decisions/2026-12-22-no-mcp-sdk.md) decision at the project owner's direction:
  a thin MCP door written in the project, without FastAPI-MCP or the official MCP SDK, which bring in more than it
  needs.
* **Update**: Replaced the five-valued `status` with an `x-adr-status` attribute, at the project owner's direction: the
  [ADR status](decisions/2026-12-22-adr-status.md) record supersedes the
  five-valued status (since removed) record. Every decision now states `x-adr-status`,
  `status` keeps to OKF's own values, and the OKF skill copies match their reference again with the patch removed. The
  new [frontmatter attributes](standards/frontmatter-attributes.md) standard reserves the `x-adr-*` and `x-arc42-*`
  namespaces and lists what is registered.
* **Update**: Reworked [Record knowledge in OKF](decisions/2026-12-21-record-knowledge-in-okf.md) and
  [Vendor skills as references](decisions/2026-12-21-consolidate-skills-from-references.md) at the project owner's
  direction: the OKF skills are adapted to the project's local requirements and are no longer kept byte for byte. Their
  validator and scan script now accept the five decision statuses.
* **Update**: The [version targets](standards/version-targets.md) gain Keep a Changelog 2.0.0 as the format of
  `CHANGELOG.md`, moved from 1.1.0 by the project owner during the third skill sync plan.
* **Update**: Every decision record now states its `status` in the frontmatter as one of five values (draft,
  provisional, adopted, divesting, deprecated), at the project owner's direction. The fifteen agreed records were marked
  adopted, and the decision status (since removed) record explains the rule. The OKF
  validator warns about the added values until it is adjusted through a skill sync.
* **Creation**: Drafted two decisions stated by the project owner: Kwatz is
  [one uv workspace](decisions/2026-12-22-uv-workspace.md) of several packages, and the
  [project layout](decisions/2026-12-22-project-layout.md) is `kwatz-core` with one package per capability, named for
  ingest, retrieval, and synthesis. The project owner chose the schema after a survey of twenty multi-package
  repositories, decided against an API and SDK split, and noted the schema is not yet validated. The details each record
  marks as proposed are not confirmed.
* **Creation**: Drafted the commit hooks (since removed) decision at the project owner's request
  and added `prek.toml`: prek's built-in file checks, and sorted keys in project-owned JSON.
* **Open**: The `python-fastapi` skill and the
  [application lifecycle](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md) record disagree on
  where settings load. The skill loads them in `create_app()`, because CORS middleware needs the allowed origins before
  the lifespan runs; the record says the lifespan builds them. The project owner wants this resolved soon. The answer is
  either a new record that builds on the lifecycle one, or a change to the skill in a sync run.
* **Update**: The project owner adopted
  [persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md) as written. Every decision
  record is now adopted.
* **Creation**: Recorded the async testing (since removed) decision (pytest-asyncio in
  strict mode), which builds on the testing record, and added pytest-asyncio to the
  [version targets](standards/version-targets.md).
* **Update**: The project owner adopted seven records:
  [hexagonal architecture](decisions/2026-12-22-hexagonal-architecture.md),
  [domain models and errors](decisions/2026-12-22-domain-models-and-errors.md),
  [application lifecycle and dependency injection](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md),
  [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md),
  [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md),
  [testing](decisions/2026-12-22-python-testing.md), and
  [integration control registrations](decisions/2026-12-22-integration-control-registrations.md).
  [Persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md) stays a draft.
* **Update**: Added prek, import-linter, pytest-socket, typeguard, Hypothesis, and pytest-cov to the
  [version targets](standards/version-targets.md).
* **Creation**: Started [integrations](integrations/index.md) for integration control registrations, and recorded the
  draft [decision](decisions/2026-12-22-integration-control-registrations.md) that defines them.
* **Update**: Rewrote the [container platforms](decisions/2026-12-21-container-platforms.md) decision at the project
  owner's direction and renamed its file. Docker is the primary target, not a first step; the reason is recorded; images
  are published to the GitHub container registry.
* **Update**: Cleaned the adopted records before they are frozen: removed transient state and links to drafts, and
  brought the skills and knowledge-base records up to date.
* **Update**: Consolidated the Python records before any was committed. Fourteen became nine, each named for its area of
  work. The merged-away drafts were deleted, and their content is in the records below.
* **Creation**: Recorded the [service runtime](decisions/2026-12-22-python-service-runtime.md) decision (async first on
  FastAPI, no AWS Lambda) and the [timestamp](decisions/2026-12-22-timestamps.md) decision, both stated by the user.
* **Creation**: Recorded seven drafts, not yet agreed in full:
  [hexagonal architecture](decisions/2026-12-22-hexagonal-architecture.md),
  [domain models and errors](decisions/2026-12-22-domain-models-and-errors.md),
  [application lifecycle and dependency injection](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md),
  [persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md),
  [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md),
  [testing](decisions/2026-12-22-python-testing.md), and
  [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md).
* **Update**: The user settled three points inside those drafts. The layers follow the `python-architecture-patterns`
  skill with ports in `domain/`, settings follow the `python-configuration` skill, and Ruff builds on the
  `python-code-style` skill with an adjustable rule set.

## 2026-12-21

* **Creation**: Drafted Python code conventions and a rule to pin images and actions. Both were folded into the
  2026-12-22 records on [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md) and
  [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md).
* **Creation**: Recorded the [toolchain decision](decisions/2026-12-21-python-toolchain-targets.md) and the
  [version targets](standards/version-targets.md).
* **Creation**: Recorded the
  [decision to consolidate skills from references](decisions/2026-12-21-consolidate-skills-from-references.md).
* **Creation**: Recorded the [container platforms decision](decisions/2026-12-21-container-platforms.md).
* **Creation**: Started the bundle and recorded the
  [decision to use OKF](decisions/2026-12-21-record-knowledge-in-okf.md).

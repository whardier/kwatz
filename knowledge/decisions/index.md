# Decisions

* [Record durable knowledge in an OKF bundle](2026-12-21-record-knowledge-in-okf.md) - Decisions, ADRs, and arc42
  documentation live in knowledge/ as Open Knowledge Format concepts. **ADR status: adopted.**
* [Container platforms. Docker as the primary target, on amd64 and arm64, from the GitHub registry](2026-12-21-container-platforms.md) -
  Docker is the primary supported way to run and distribute Kwatz, images target amd64 and arm64, and they are published
  to the GitHub container registry. **ADR status: adopted.**
* [Target Python 3.14 with uv, Ruff, ty, Hatchling, and pytest](2026-12-21-python-toolchain-targets.md) - Python 3.14 is
  the runtime and floor, the toolchain is uv, Ruff, ty, Hatchling with hatch-vcs, and pytest, and no library has a
  version target yet. **ADR status: adopted.**
* [Python service runtime. Async first on FastAPI, no AWS Lambda](2026-12-22-python-service-runtime.md) - The project is
  written async first, relies on FastAPI and async I/O, and does not run on AWS Lambda or use Powertools for AWS Lambda.
  **ADR status: adopted.**
* [Hexagonal architecture. Layers, ports, and import contracts](2026-12-22-hexagonal-architecture.md) - The code follows
  ports and adapters in four layers with one allowed import direction, ports are Protocols in the domain, and
  import-linter enforces the rule. **ADR status: adopted.**
* [Domain models and errors](2026-12-22-domain-models-and-errors.md) - Domain values are frozen dataclasses that
  validate when built, every deliberate error descends from one base class, and each driving adapter maps errors to
  responses in one place. **ADR status: adopted.**
* [Application lifecycle. Settings, connectors, scopes, and dependency injection](2026-12-22-application-lifecycle-and-dependency-injection.md) -
  Settings load at startup, each entry point opens its connectors as async context managers on one exit stack, objects
  live for the process or one request, and controllers get them by injection. **ADR status: adopted.**
* [Persistence. Separate models, repositories, and a unit of work](2026-12-22-persistence-and-unit-of-work.md) - Domain
  objects carry no storage annotations, storage models and mappers live in the persistence adapter, and a unit of work
  owns the transaction and exposes the repositories. **ADR status: adopted.**
* [Integration control registrations. A registry of interfaces others depend on](2026-12-22-integration-control-registrations.md) -
  Every interface that something outside its owner depends on is registered in knowledge/integrations/, with its
  custodian, subscribers, usage class, and status. **ADR status: adopted.**
* [Timestamps. Zoned values in RFC 9557 format, using Whenever](2026-12-22-timestamps.md) - Timestamps are Whenever
  ZonedDateTime values, written as RFC 9557 strings with a bracketed time zone, and every parser in the project must
  read that format. **ADR status: adopted.**
* [Python code style and checks. Ruff, hooks, and CI](2026-12-22-python-code-style-and-checks.md) - How Python code is
  written and checked. Ruff builds on the python-code-style skill with an adjustable rule set, prek runs the hooks from
  the locked environment, and CI runs those same hooks. **ADR status: adopted.**
* [Python testing. Layout, fakes, guards, and doctests](2026-12-22-python-testing.md) - Tests mirror the layers, use
  in-memory fakes for use cases and real adapters against emulated services, run doctests, and can never reach the
  network. **ADR status: adopted.**
* [Async tests. pytest-asyncio in strict mode](2026-12-22-python-async-testing.md) - Async tests run under
  pytest-asyncio in strict mode, which settles the plugin the testing record left open. **ADR status: adopted.**
* [Commit hooks. prek built-ins and sorted JSON](2026-12-22-commit-hooks.md) - prek.toml runs prek's built-in file
  checks on every commit and rewrites project-owned JSON with sorted keys, so a diff shows only what changed. **ADR
  status: adopted.**
* [Decision status. One status with five values](2026-12-22-decision-status.md) - Replaced by the ADR status record.
  Every decision record stated one of five values in the OKF status field. **ADR status: deprecated.**
* [ADR status. An x-adr-status attribute beside the OKF status](2026-12-22-adr-status.md) - Every decision record states
  its ADR status in x-adr-status as draft, provisional, adopted, divesting, or deprecated, and its status keeps to the
  values OKF defines. **ADR status: adopted.**
* [Workspace. One uv workspace holding several packages](2026-12-22-uv-workspace.md) - Kwatz is developed as several
  Python packages in one repository, managed as a single uv workspace with one lockfile. **ADR status: adopted.**
* [Project layout. kwatz-core and one package per capability](2026-12-22-project-layout.md) - Kwatz is kwatz-core,
  capability packages named by area and implementation, and server and CLI packages, in one repository. The schema is a
  starting point and is not yet validated. **ADR status: adopted.**
* [Dependencies and pinning. Ranges, lockfile, cooldown, images, and actions](2026-12-22-dependencies-and-pinning.md) -
  Python dependencies use compatible-release ranges, a locked install, and a three-day release cooldown, and container
  images and CI actions are pinned by digest and commit. **ADR status: adopted.**
* [Vendor skills as references and consolidate them](2026-12-21-consolidate-skills-from-references.md) - Upstream skills
  are vendored under .reference/ and reach agents only after a planned, verified consolidation into .claude/skills/.
  **ADR status: adopted.**
* [MCP server. A thin internal implementation, without FastAPI-MCP or the MCP SDK](2026-12-22-no-mcp-sdk.md) - Kwatz
  writes its own thin MCP door with hand-written tools and does not use FastAPI-MCP or the official MCP Python SDK.
  Stated as a direction; the door is built in a later milestone and is not yet validated. **ADR status: provisional.**
* [Project scope. One project, a Mirror milestone and then an Access milestone](2026-12-22-project-scope-and-milestones.md) -
  Kwatz is one project with ingest from GitHub, Jira Cloud, and Confluence Cloud built first as a Mirror milestone,
  followed by an Access milestone for reading. Analysis and Ummon are outside it. **ADR status: draft.**
* [Journal. Ordered by observation, raw and normalized, with redaction as the only removal](2026-12-22-journal.md) - The
  store is a flat-file journal ordered by when Kwatz observed each change, holding raw payloads and rebuildable
  normalized records with two times each, where content is removed only by redaction. Not yet built. **ADR status:
  draft.**
* [Server and ingest. An always-on server is the single writer](2026-12-22-server-and-ingest.md) - One server process
  runs at all times in Docker and is the only writer to the store. Ingest is coordinated in the core with one library
  per upstream, by scheduled polling, and the CLI works through the server. **ADR status: draft.**
* [HTTP client. aiohttp is preferred for Kwatz's own code](2026-12-22-preferred-http-client.md) - Kwatz's own outbound
  HTTP uses aiohttp. A direct dependency that needs httpx or httpx2 is weighed before it is taken, and no tool enforces
  any of this. **ADR status: adopted.**
* [Timestamps in storage. UTC, with no original offset kept](2026-12-22-timestamps-utc.md) - Stored timestamps are in
  UTC and normalized records do not keep the original offset. A configured zone is used only for a value with no offset,
  and an API may convert to a named zone on output. **ADR status: adopted.**
* [Security posture. No authentication, local use only](2026-12-22-no-authentication.md) - Kwatz has no authentication
  and is meant to run locally in Docker for specific individuals. This is an accepted risk. **ADR status: provisional.**
* [Container testing. arm64 is not tested in the first milestone](2026-12-22-no-arm64-testing.md) - arm64 images are
  assumed to work and are not tested until CI/CD exists. This is an accepted gap against the container platforms record.
  **ADR status: adopted.**
* [Git and GitHub ingest. Every branch checked out, REST only](2026-12-22-git-and-github-ingest.md) - Every branch of
  each repository is mirrored and kept as a working copy, commit records are written per branch with the code change,
  and GitHub is read through REST only with either a token or a GitHub App. **ADR status: draft.**
* [Binary assets. Images are stored through Git LFS](2026-12-22-binary-assets.md) - Images in this repository are stored
  through Git LFS under docs/assets, so Git history holds pointers and not the files. **ADR status: adopted.**
* [Check command. poethepoet tasks, with types and tests on every commit](2026-12-22-check-command.md) - poethepoet
  provides `uv run poe check` and `uv run poe setup`, and every commit runs lint, format, import contracts, the type
  check, and the tests. **ADR status: adopted.**
* [Undeclared imports. deptry runs once per package](2026-12-23-undeclared-imports.md) - deptry, run from a test once
  for each package, catches a package importing a Kwatz package it does not declare. **ADR status: provisional.**
* [CLI dependencies. kwatz-cli may depend on kwatz-core](2026-12-23-cli-dependencies.md) - kwatz-cli may depend on
  kwatz-core, and declares it when it imports it. **ADR status: provisional.**
* [Dependencies between Kwatz packages use ~= ranges](2026-12-23-workspace-dependency-ranges.md) - A dependency of one
  Kwatz package on another is written with a compatible-release range, although uv does not check it in the workspace.
  **ADR status: provisional.**
* [Failing-test commits skip the test and type hooks](2026-12-23-failing-test-commits.md) - A commit that adds a failing
  test uses SKIP=pytest,ty, and every other hook still runs. **ADR status: provisional.**
* [Package rules as import-linter layers and narrow contracts](2026-12-23-import-contracts.md) - One layers contract
  across the packages, plus contracts for the CLI, the core layers, and the core's libraries. **ADR status: draft.**
* [Package versions from per-package Git tags](2026-12-23-package-versions.md) - Each package reads its version from
  <package>/v tags through tag-pattern and a matching git describe command. **ADR status: draft.**
* [Commit hooks on merges. Every check runs before a merge commit](2026-12-23-commit-hooks.md) - prek installs a
  pre-merge-commit hook beside the pre-commit hook, so a merge without conflicts runs every check of `uv run poe check`
  before the merge commit is made. **ADR status: adopted.**
* [Keeping the checks complete](2026-12-23-guardrail-self-checks.md) - Tests require every check to have a commit hook
  and every package to be listed, and the commit hooks check the whole tree. **ADR status: draft.**
* [Python testing in the workspace. Test paths and the reach of the network guard](2026-12-23-python-testing.md) -
  pytest collects packages/ and tests/, and guards for the whole run remove KWATZ_ variables and refuse outside hosts,
  which is still less than the testing record says. **ADR status: draft.**
* [Context7 for every GSD agent, granted through agent_tools](2026-12-23-agent-documentation-access.md) - The GSD config
  grants the Context7 tools to every GSD agent, so the installer writes them into the agent files and no file is edited
  by hand. **ADR status: adopted.**

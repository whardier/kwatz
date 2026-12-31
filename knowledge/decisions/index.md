# Decisions

Outliers sit under each entry and are kept current here, because an adopted record is not edited. **Decide** needs a
choice from the owner, **Stale** is record text that later work has overtaken, and **Note** needs no action. Add a point
when one is found, and remove it when it is settled.

* [Record durable knowledge in an OKF bundle](2026-12-21-record-knowledge-in-okf.md) - Decisions, ADRs, and arc42
  documentation live in knowledge/ as Open Knowledge Format concepts.

  **Outliers:**

  - **Stale:** Says decisions that outlive a phase are copied into the bundle. `CLAUDE.md` now limits that to
    architecture, with the owner's agreement.

  **ADR status: adopted.**
* [Container platforms. Docker as the primary target, on amd64 and arm64, from the GitHub registry](2026-12-21-container-platforms.md) -
  Docker is the primary supported way to run and distribute Kwatz, images target amd64 and arm64, and they are published
  to the GitHub container registry.

  **Outliers:**

  - **Decide:** Base image, image name, visibility, tags, and native or emulated ARM testing.
  - **Note:** No Dockerfile exists yet, so the Docker testing rule is not exercised.

  **ADR status: adopted.**
* [Target Python 3.14 with uv, Ruff, ty, Hatchling, and pytest](2026-12-21-python-toolchain-targets.md) - Python 3.14 is
  the runtime and floor, the toolchain is uv, Ruff, ty, Hatchling with hatch-vcs, and pytest, and no library has a
  version target yet.

  **Outliers:**

  - **Decide:** No library has a target. The timestamps record says Whenever needs one before it is pinned.

  **ADR status: adopted.**
* [Python service runtime. Async first on FastAPI and Uvicorn](2026-12-22-python-service-runtime.md) - The project
  is written async first and runs as a long-running service on FastAPI and async I/O, served by Uvicorn, on a local
  machine.

  **Outliers:**

  - **Decide:** asyncio or AnyIO, how Uvicorn is run, and the logging, tracing, and validation libraries.

  **ADR status: adopted.**
* [Hexagonal architecture. Layers, ports, and import contracts](2026-12-22-hexagonal-architecture.md) - The code follows
  ports and adapters in four layers with one allowed import direction, ports are Protocols in the domain, and
  import-linter enforces the rule.

  **Outliers:**

  - **Decide:** Controllers and wiring share `kwatz-server`, so no contract stops a controller importing a capability
    package.
  - **Stale:** Describes one package under `src/`. The layout record moved adapters into separate packages.
  - **Note:** Dynamic imports get past the contracts (`TODO.md`).

  **ADR status: adopted.**
* [Domain models and errors](2026-12-22-domain-models-and-errors.md) - Domain values are frozen dataclasses that
  validate when built, every deliberate error descends from one base class, and each driving adapter maps errors to
  responses in one place.

  **Outliers:**

  - **Decide:** Whether errors that only an adapter raises stay in the domain.
  - **Note:** Adopted with six others in one message.

  **ADR status: adopted.**
* [Application lifecycle. Settings, connectors, scopes, and dependency injection](2026-12-22-application-lifecycle-and-dependency-injection.md) -
  Settings load at startup, each entry point opens its connectors as async context managers on one exit stack, objects
  live for the process or one request, and controllers get them by injection.

  **Outliers:**

  - **Decide:** Has the CLI open connectors itself, while the layout and server records make it a client of the server.
  - **Decide:** Settings are built by the lifespan here and by `create_app()` in the `python-fastapi` skill (`TODO.md`).
  - **Stale:** Puts settings and factories in `infrastructure/`, which is now `kwatz-server`.

  **ADR status: adopted.**
* [Persistence. Separate models, repositories, and a unit of work](2026-12-22-persistence-and-unit-of-work.md) - Domain
  objects carry no storage annotations, storage models and mappers live in the persistence adapter, and a unit of work
  owns the transaction and exposes the repositories.

  **Outliers:**

  - **Decide:** Before Phase 2: the journal strains never overwriting, one repository per aggregate, and reads outside a
    unit of work.
  - **Decide:** Retention of old run outputs, and domain events.

  **ADR status: adopted.**
* [Integration control registrations. A registry of interfaces others depend on](2026-12-22-integration-control-registrations.md) -
  Every interface that something outside its owner depends on is registered in knowledge/integrations/, with its
  custodian, subscribers, usage class, and status.

  **Outliers:**

  - **Note:** Nothing is registered yet.
  - **Note:** Some field values were recalled from the VA process and not confirmed.

  **ADR status: adopted.**
* [Timestamps. UTC throughout, RFC 9557 text, and a time zone offered on queries](2026-12-22-timestamps.md) -
  Every timestamp Kwatz holds, stores, and indexes is in UTC, text uses the RFC 9557 format, and a range query may
  name a time zone to get its results back in that zone.

  **Outliers:**

  - **Decide:** How a source time with no offset is read when daylight saving skips or repeats it.
  - **Decide:** Query bounds with no offset, and how schemas describe the format.

  **ADR status: adopted.**
* [Python code style and checks. Ruff, hooks, and CI](2026-12-22-python-code-style-and-checks.md) - How Python code is
  written and checked. Ruff builds on the python-code-style skill with an adjustable rule set, prek runs the hooks from
  the locked environment, and CI runs those same hooks.

  **Outliers:**

  - **Stale:** Lists where `ty` runs as undecided. It runs on every commit.
  - **Stale:** `ty check` over `src` and `scripts` does not fit a workspace with no root `src/`.
  - **Stale:** Hooks followed by tests runs the tests twice. No CI exists yet.

  **ADR status: adopted.**
* [Python testing. Layout, fakes, guards, and doctests](2026-12-22-python-testing.md) - Tests mirror the layers, use
  in-memory fakes for use cases and real adapters against emulated services, and run doctests.

  **Outliers:**

  - **Stale:** Shows `testpaths = ["src", "tests"]`. The repository uses `["packages", "tests"]`.
  - **Stale:** Lists the async plugin as undecided. pytest-asyncio in strict mode is configured.
  - **Note:** The project registers no `dev` or `ci` Hypothesis profile of its own.
  - **Note:** Fake credentials are set only once a provider is adopted.

  **ADR status: adopted.**
* [ADR status. An x-adr-status attribute beside the OKF status](2026-12-22-adr-status.md) - Every decision record states
  its ADR status in x-adr-status as draft, provisional, adopted, divesting, or deprecated, and its status keeps to the
  values OKF defines.

  **Outliers:** none.

  **ADR status: adopted.**
* [Workspace. One uv workspace holding several packages](2026-12-22-uv-workspace.md) - Kwatz is developed as several
  Python packages in one repository, managed as a single uv workspace with one lockfile.

  **Outliers:**

  - **Decide:** Which version a container image carries.
  - **Stale:** Says the packaging skills describe a single package. They have been updated.

  **ADR status: adopted.**
* [Project layout. kwatz-core and one package per capability](2026-12-22-project-layout.md) - Kwatz is kwatz-core,
  capability packages named by area and implementation, and server and CLI packages, in one repository. The schema is a
  starting point and is not yet validated.

  **Outliers:**

  - **Decide:** Where the MCP door goes.
  - **Decide:** How capabilities are discovered, and where code shared by Jira and Confluence lives.

  **ADR status: adopted.**
* [Dependencies and pinning. Ranges, lockfile, cooldown, images, and actions](2026-12-22-dependencies-and-pinning.md) -
  Python dependencies use compatible-release ranges, a locked install, and a three-day release cooldown, and container
  images and CI actions are pinned by digest and commit.

  **Outliers:**

  - **Decide:** Nothing refreshes pins, and no security advisory source is checked.
  - **Note:** Adopted with six others in one message.

  **ADR status: adopted.**
* [Vendor skills as references and consolidate them](2026-12-21-consolidate-skills-from-references.md) - Upstream skills
  are vendored under .reference/ and reach agents only after a planned, verified consolidation into .claude/skills/.

  **Outliers:**

  - **Note:** Several skills are near the 12,000-character ceiling, and each re-sync adds another source hash to them.

  **ADR status: adopted.**
* [MCP server. A thin internal implementation, without FastAPI-MCP or the MCP SDK](2026-12-22-no-mcp-sdk.md) - Kwatz
  writes its own thin MCP door with hand-written tools and does not use FastAPI-MCP or the official MCP Python SDK.
  Stated as a direction; the door is built in a later milestone and is not yet validated.

  **Outliers:**

  - **Decide:** Which package holds the MCP door. This record says its own, and the layout record lists none.
  - **Note:** The effort of tracking the MCP specification is unmeasured.

  **ADR status: provisional.**
* [Project scope. One project, a Mirror milestone and then an Access milestone](2026-12-22-project-scope-and-milestones.md) -
  Kwatz is one project with ingest from GitHub, Jira Cloud, and Confluence Cloud built first as a Mirror milestone,
  followed by an Access milestone for reading. Analysis and Ummon are outside it.

  **Outliers:**

  - **Decide:** Still a draft, though the roadmap is built on it.
  - **Note:** Mirror gives nothing to query but files on disk, and Data Center support will be untested.

  **ADR status: draft.**
* [Journal. Ordered by observation, raw and normalized, with redaction as the only removal](2026-12-22-journal.md) - The
  store is a flat-file journal ordered by when Kwatz observed each change, holding raw payloads and rebuildable
  normalized records with two times each, where content is removed only by redaction. Not yet built.

  **Outliers:**

  - **Decide:** Before Phase 2: adopt it, and write the record it calls for that builds on the persistence record.
  - **Decide:** How redacted content stays out on a later ingest, and how far redaction reaches into mirrored
    repositories.

  **ADR status: draft.**
* [Server and ingest. An always-on server is the single writer](2026-12-22-server-and-ingest.md) - One server process
  runs at all times in Docker and is the only writer to the store. Ingest is coordinated in the core with one library
  per upstream, by scheduled polling, and the CLI works through the server.

  **Outliers:**

  - **Decide:** Before Phase 2: how a second writer is prevented.
  - **Decide:** Confirm it. The owner's wording was tentative.
  - **Stale:** Says the layout record names no server or storage packages. It does now.

  **ADR status: draft.**
* [HTTP client. aiohttp is preferred for Kwatz's own code](2026-12-22-preferred-http-client.md) - Kwatz's own outbound
  HTTP uses aiohttp. A direct dependency that needs httpx or httpx2 is weighed before it is taken, and no tool enforces
  any of this.

  **Outliers:**

  - **Note:** Whether SOCKS proxies are needed is unknown.

  **ADR status: adopted.**
* [Security posture. No authentication, local use only](2026-12-22-no-authentication.md) - Kwatz has no authentication
  and is meant to run locally in Docker for specific individuals. This is an accepted risk.

  **Outliers:**

  - **Note:** Anyone who can reach the port can read everything mirrored. The loopback-only requirement (`SRV-02`) is
    not built yet.

  **ADR status: provisional.**
* [Container testing. arm64 is not tested in the first milestone](2026-12-22-no-arm64-testing.md) - arm64 images are
  assumed to work and are not tested until CI/CD exists. This is an accepted gap against the container platforms record.

  **Outliers:**

  - **Note:** Accepted until CI/CD exists, which has no date.

  **ADR status: adopted.**
* [Git and GitHub ingest. Every branch checked out, REST only](2026-12-22-git-and-github-ingest.md) - Every branch of
  each repository is mirrored and kept as a working copy, commit records are written per branch with the code change,
  and GitHub is read through REST only with either a token or a GitHub App.

  **Outliers:**

  - **Decide:** Disk growth is unmeasured, and REST may not expose whether a review thread is resolved.
  - **Decide:** How redaction reaches into mirrored repositories.

  **ADR status: draft.**
* [Binary assets. Images are stored through Git LFS](2026-12-22-binary-assets.md) - Images in this repository are stored
  through Git LFS under docs/assets, so Git history holds pointers and not the files.

  **Outliers:**

  - **Note:** `prek install --force` could remove the LFS `pre-push` hook. Only `.jpg` and `.png` are covered.

  **ADR status: adopted.**
* [No socket guards in tests](2026-12-29-no-socket-guards.md) - Tests do not block socket access; the python-testing
  skill leaves out network guards.

  **Outliers:**

  - **Note:** A forgotten mock can reach a real service. The owner accepts that.

  **ADR status: adopted.**

# Knowledge log

## 2026-12-22

* **Creation**: Drafted the [commit hooks](decisions/2026-12-22-commit-hooks.md) decision at the project owner's request and added `prek.toml`: prek's built-in file checks, and sorted keys in project-owned JSON.
* **Open**: The `python-fastapi` skill and the [application lifecycle](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md) record disagree on where settings load. The skill loads them in `create_app()`, because CORS middleware needs the allowed origins before the lifespan runs; the record says the lifespan builds them. The project owner wants this resolved soon. The answer is either a new record that builds on the lifecycle one, or a change to the skill in a sync run.
* **Update**: The project owner adopted [persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md) as written. Every decision record is now adopted.
* **Creation**: Recorded the [async testing](decisions/2026-12-22-python-async-testing.md) decision (pytest-asyncio in strict mode), which builds on the testing record, and added pytest-asyncio to the [version targets](standards/version-targets.md).
* **Update**: The project owner adopted seven records: [hexagonal architecture](decisions/2026-12-22-hexagonal-architecture.md), [domain models and errors](decisions/2026-12-22-domain-models-and-errors.md), [application lifecycle and dependency injection](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md), [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md), [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md), [testing](decisions/2026-12-22-python-testing.md), and [integration control registrations](decisions/2026-12-22-integration-control-registrations.md). [Persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md) stays a draft.
* **Update**: Added prek, import-linter, pytest-socket, typeguard, Hypothesis, and pytest-cov to the [version targets](standards/version-targets.md).
* **Creation**: Started [integrations](integrations/index.md) for integration control registrations, and recorded the draft [decision](decisions/2026-12-22-integration-control-registrations.md) that defines them.
* **Update**: Rewrote the [container platforms](decisions/2026-12-21-container-platforms.md) decision at the project owner's direction and renamed its file. Docker is the primary target, not a first step; the reason is recorded; images are published to the GitHub container registry.
* **Update**: Cleaned the adopted records before they are frozen: removed transient state and links to drafts, and brought the skills and knowledge-base records up to date.
* **Update**: Consolidated the Python records before any was committed. Fourteen became nine, each named for its area of work. The merged-away drafts were deleted, and their content is in the records below.
* **Creation**: Recorded the [service runtime](decisions/2026-12-22-python-service-runtime.md) decision (async first on FastAPI, no AWS Lambda) and the [timestamp](decisions/2026-12-22-timestamps.md) decision, both stated by the user.
* **Creation**: Recorded seven drafts, not yet agreed in full: [hexagonal architecture](decisions/2026-12-22-hexagonal-architecture.md), [domain models and errors](decisions/2026-12-22-domain-models-and-errors.md), [application lifecycle and dependency injection](decisions/2026-12-22-application-lifecycle-and-dependency-injection.md), [persistence and the unit of work](decisions/2026-12-22-persistence-and-unit-of-work.md), [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md), [testing](decisions/2026-12-22-python-testing.md), and [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md).
* **Update**: The user settled three points inside those drafts. The layers follow the `python-architecture-patterns` skill with ports in `domain/`, settings follow the `python-configuration` skill, and Ruff builds on the `python-code-style` skill with an adjustable rule set.

## 2026-12-21

* **Creation**: Drafted Python code conventions and a rule to pin images and actions. Both were folded into the 2026-12-22 records on [code style and checks](decisions/2026-12-22-python-code-style-and-checks.md) and [dependencies and pinning](decisions/2026-12-22-dependencies-and-pinning.md).
* **Creation**: Recorded the [toolchain decision](decisions/2026-12-21-python-toolchain-targets.md) and the [version targets](standards/version-targets.md).
* **Creation**: Recorded the [decision to consolidate skills from references](decisions/2026-12-21-consolidate-skills-from-references.md).
* **Creation**: Recorded the [container platforms decision](decisions/2026-12-21-container-platforms.md).
* **Creation**: Started the bundle and recorded the [decision to use OKF](decisions/2026-12-21-record-knowledge-in-okf.md).

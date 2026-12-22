#!/usr/bin/env bash
# ---
# name: sync-reference-skills
# description: >
#   Vendors reference skills into .reference/skills.sh/. These are raw sources, not active skills: the skill-sync-plan,
#   skill-sync-write, and skill-sync-review skills consolidate them into .claude/skills/.
#   Run during project onboarding, after adding a skill entry below, or to pick up upstream changes.
#   Afterward it prints which reference skills changed and which active skills were built from them.
# usage: ./scripts/sync-reference-skills.sh
# requires:
#   - git
#   - jq
#   - node
#   - npx
#   - python3
# ---

set -exu -o pipefail

REPO_DIR="$(git rev-parse --show-toplevel)"
REFERENCE_DIR="${REPO_DIR}/.reference/skills.sh"

mkdir -p "${REFERENCE_DIR}"
cd "${REFERENCE_DIR}"

# Keep the lock file as it was before this run, so the report at the end can say what moved.
LOCK_BEFORE="$(mktemp)"
trap 'rm -f "${LOCK_BEFORE}"' EXIT
if [[ -f skills-lock.json ]]; then
    cp skills-lock.json "${LOCK_BEFORE}"
else
    echo '{"skills": {}}' > "${LOCK_BEFORE}"
fi

# Vendors one or more skills from a single repo with one `npx skills add` call, so each repo is fetched once.
# Usage: add_skills <repo> <skill> [<skill> ...]
#
# Skills are copied into .reference/skills.sh/.agents/skills/ and recorded in .reference/skills.sh/skills-lock.json.
#
# --agent universal is deliberate: it installs to .agents/skills. Installing for claude-code would create a nested
# .claude/skills directory, which Claude Code loads as active skills once it reads a file under .reference/.
#
# --json is deliberate: without it, the CLI silently skips a misspelled or removed skill and exits 0 as long as
# at least one other skill matched. With it, any skill that isn't found makes the command, and this script, fail.
#
# Conventions for the blocks below:
#   - One block per repo. Add new skills to the repo's existing block.
#   - Describe each skill in the comment, then list its standalone npx command, both in the order passed to add_skills.
add_skills() {
    local repo="$1"
    shift
    npx --yes skills add "$repo" --agent universal --skill "$@" --copy --yes --json
}

# github/awesome-copilot: commit workflows and agent evaluation
#
# git-commit
#   Makes the commit end to end: reads the repo's own commit rules, inspects the diff, stages one logical change at a
#   time, derives type/scope/summary, commits, and verifies the result. Covers in-progress merges and conflicts, and
#   includes safety rules (no secrets, no --no-verify, no history rewrites, no unrequested pushes).
#
# agentic-eval
#   Patterns for having an agent evaluate and improve its own output: reflection loops, evaluator-optimizer pipelines,
#   and test-driven code refinement. Covers outcome-based, LLM-as-judge, and weighted-rubric scoring, plus iteration
#   limits and convergence checks.
#
# npx skills add https://github.com/github/awesome-copilot --skill git-commit
# npx skills add https://github.com/github/awesome-copilot --skill agentic-eval
add_skills github/awesome-copilot \
    git-commit \
    agentic-eval

# open-knowledge-format/open-knowledge-format: official Open Knowledge Format skills, published by Google
#
# okf-generate
#   Creating, updating, migrating, and validating OKF v0.3 bundles: directories of Markdown concepts with YAML
#   frontmatter. Covers provenance, honest authorship and verification, lifecycle, links, and index.md and log.md
#   files. Includes scripts/validate.py, the conformance check this project runs on knowledge/ (needs PyYAML).
#   Copied unchanged into .claude/skills/, where CLAUDE.md and the validation hook expect it.
#
# okf-consume
#   Answering questions from an OKF bundle without changing it, reporting the trust tier, status, and freshness of each
#   concept used. Includes scripts/scan.py, which lists and filters concepts by type, tag, text, or status.
#
# npx skills add https://github.com/open-knowledge-format/open-knowledge-format --skill okf-generate
# npx skills add https://github.com/open-knowledge-format/open-knowledge-format --skill okf-consume
add_skills open-knowledge-format/open-knowledge-format \
    okf-generate \
    okf-consume

# wshobson/agents: backend architecture, LLM applications, and Python development
#
# Architecture and frameworks
#
# architecture-patterns
#   Clean Architecture, Hexagonal Architecture (ports and adapters), and Domain-Driven Design for backend services.
#   Covers layering and dependency rules, aggregates, bounded contexts, domain events, anti-corruption layers, and
#   breaking dependency cycles.
#
# fastapi-templates
#   Production-oriented FastAPI project layout with async patterns, dependency injection, repository and service
#   layers, authentication and authorization, and async test fixtures.
#
# langchain-architecture
#   LLM application design with LangChain 1.x and LangGraph: ReAct agents, state and memory, RAG, structured tools,
#   multi-step and multi-agent workflows, streaming, and LangSmith tracing.
#
# Concurrency and background work
#
# async-python-patterns
#   asyncio in practice: choosing sync or async, tasks and gather(), timeouts, cancellation, semaphores,
#   producer-consumer queues, async iterators, and pitfalls such as blocking the event loop.
#
# python-background-jobs
#   Moving slow work out of the request cycle with task queues and workers: Celery configuration, idempotent tasks,
#   job state and status polling, dead letter queues, and task chaining.
#
# Code quality and design
#
# python-anti-patterns
#   Review checklist of common mistakes: scattered or doubled retries, hard-coded config, leaked internal types, mixed
#   I/O and business logic, swallowed exceptions, unclosed resources, missing types, and over-mocked tests.
#
# python-code-style
#   Formatting, linting, and type-checker setup in pyproject.toml, plus naming, import ordering, line length,
#   Google-style docstrings, and project documentation.
#
# python-design-patterns
#   Design principles for structuring and refactoring code: KISS, single responsibility, separation of concerns,
#   composition over inheritance, the rule of three, and dependency injection.
#
# Reliability
#
# python-configuration
#   Typed settings from environment variables with pydantic-settings: failing fast on missing values, local defaults,
#   namespaced and nested settings, per-environment behavior, and secrets read from files.
#
# python-error-handling
#   Early input validation, conversion to domain types, custom exceptions and exception chaining, and batch processing
#   that reports partial failures instead of stopping at the first error.
#
# python-resilience
#   Handling transient failures with Tenacity retries, exponential backoff and jitter, bounded attempts, timeouts,
#   retry logging, and fail-safe defaults.
#
# Packaging and project layout
#
# python-packaging
#   Building and publishing distributable packages: pyproject.toml, src and flat layouts, CLI entry points, versioning,
#   wheels, and publishing to PyPI or a private index, including from GitHub Actions.
#
# python-project-structure
#   Organizing modules and directories: cohesive files, explicit public APIs with __all__, flat hierarchies, layered or
#   domain-driven layouts, test placement, and import style.
#
# uv-package-manager
#   Using uv for dependencies, lockfiles, virtual environments, and Python versions. Covers workspaces, CI, Docker,
#   pre-commit, and migrating from pip or Poetry.
#
# Testing, typing, and performance
#
# python-testing-patterns
#   pytest fixtures, parameterization, mocking, monkeypatching, async and database tests, property-based testing,
#   markers, coverage, and CI integration.
#
# python-type-safety
#   Type hints, generics, bounded TypeVars, protocols, type narrowing, type aliases, callable types, and strict
#   mypy/pyright configuration.
#
# python-performance-optimization
#   Finding and fixing bottlenecks: profiling with cProfile, line_profiler, memory_profiler, and py-spy, then caching,
#   generators, NumPy, multiprocessing, query batching, memory-leak detection, and benchmarking.
#
# npx skills add https://github.com/wshobson/agents --skill architecture-patterns
# npx skills add https://github.com/wshobson/agents --skill fastapi-templates
# npx skills add https://github.com/wshobson/agents --skill langchain-architecture
# npx skills add https://github.com/wshobson/agents --skill async-python-patterns
# npx skills add https://github.com/wshobson/agents --skill python-background-jobs
# npx skills add https://github.com/wshobson/agents --skill python-anti-patterns
# npx skills add https://github.com/wshobson/agents --skill python-code-style
# npx skills add https://github.com/wshobson/agents --skill python-design-patterns
# npx skills add https://github.com/wshobson/agents --skill python-configuration
# npx skills add https://github.com/wshobson/agents --skill python-error-handling
# npx skills add https://github.com/wshobson/agents --skill python-resilience
# npx skills add https://github.com/wshobson/agents --skill python-packaging
# npx skills add https://github.com/wshobson/agents --skill python-project-structure
# npx skills add https://github.com/wshobson/agents --skill uv-package-manager
# npx skills add https://github.com/wshobson/agents --skill python-testing-patterns
# npx skills add https://github.com/wshobson/agents --skill python-type-safety
# npx skills add https://github.com/wshobson/agents --skill python-performance-optimization
add_skills wshobson/agents \
    architecture-patterns \
    fastapi-templates \
    langchain-architecture \
    async-python-patterns \
    python-background-jobs \
    python-anti-patterns \
    python-code-style \
    python-design-patterns \
    python-configuration \
    python-error-handling \
    python-resilience \
    python-packaging \
    python-project-structure \
    uv-package-manager \
    python-testing-patterns \
    python-type-safety \
    python-performance-optimization

# addyosmani/agent-skills: decision records and documentation upkeep
#
# documentation-and-adrs
#   Recording why decisions were made, using Architecture Decision Records (ADRs), alongside guidance for inline, API,
#   README, changelog, and agent-facing docs. Also uses git history to detect docs that are out of date with the code
#   they describe.
#
# npx skills add https://github.com/addyosmani/agent-skills --skill documentation-and-adrs
add_skills addyosmani/agent-skills \
    documentation-and-adrs

# llm-coding/semantic-anchors: arc42 architecture documentation
#
# arc42-documentation
#   Procedure for writing or auditing an arc42 architecture document: scaffolding the template with docToolchain,
#   C4 diagrams in PlantUML, Nygard ADRs with Pugh matrices, measurable quality scenarios, separate risk and technical
#   debt sections, and five rules for keeping chapters traceable to each other.
#
# npx skills add https://github.com/llm-coding/semantic-anchors --skill arc42-documentation
add_skills llm-coding/semantic-anchors \
    arc42-documentation

# o11y-dev/opentelemetry-skill: OpenTelemetry observability
#
# opentelemetry-skill
#   Building and reviewing OpenTelemetry Collector configs, instrumenting services with the SDKs, transforming
#   telemetry with OTTL, and debugging missing traces, metrics, or logs. Covers sampling, metric cardinality, TLS and
#   PII controls, Kubernetes, ECS, Docker, and VM deployments, and telemetry from AI coding agents such as Claude Code.
#
# npx skills add https://github.com/o11y-dev/opentelemetry-skill --skill opentelemetry-skill
add_skills o11y-dev/opentelemetry-skill \
    opentelemetry-skill

# Report what this run changed.
#
# The lock file records each skill's upstream commit and a content hash. Comparing it with the copy taken at the start
# names the reference skills that were added, removed, or changed. skill-drift.py then names the active skills in
# .claude/skills/ that were built from a changed reference: those are stale until /skill-sync-plan runs.
# Commit .reference/ on its own after a run that changed something, so git log shows when each reference moved.
set +x
echo
echo "Reference skills changed by this run:"
jq -r --slurpfile before "${LOCK_BEFORE}" '
    .skills as $after | $before[0].skills as $old
    | [($after | keys[]), ($old | keys[])] | unique | .[]
    | . as $name
    | if ($old[$name] == null) then "  added    \($name)"
      elif ($after[$name] == null) then "  removed  \($name)"
      elif ($old[$name].computedHash != $after[$name].computedHash) then
        "  changed  \($name)  \($old[$name].commit[0:12]) -> \($after[$name].commit[0:12])"
      else empty end' skills-lock.json | grep . || echo "  none"
echo
"${REPO_DIR}/scripts/skill-drift.py" || true

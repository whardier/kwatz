# TODO

Work that is planned and not yet done, open questions, and risks nobody has accepted yet. Remove an item when it is
finished or settled; `DEVELOPMENT.md` or the commit is the lasting account. A decision record is written only for an
architectural decision, as `CLAUDE.md` describes.

## Soon

- **Where settings load.** The `python-fastapi` skill loads them in `create_app()`, because CORS middleware needs
  the allowed origins before the lifespan runs. The
  [lifecycle record](knowledge/decisions/2026-12-22-application-lifecycle-and-dependency-injection.md) says the
  lifespan builds them. Settle which is right: either a new record that builds on the lifecycle one, or a change to
  the skill in a sync run.
- **Review the decision records that restate a refined skill.** Nine adopted records cover ground that a skill in
  `.claude/skills/` also teaches: hexagonal architecture, domain models and errors, application lifecycle,
  persistence and unit of work, code style and checks, testing, timestamps, dependencies and pinning, and the
  toolchain targets. The project owner decides which stay as enforced decisions and which are left to the
  skill alone. Six of them were adopted in one message.
- **Risks nobody has accepted.** A commit checks Python files that Git does not track yet, and Ruff can rewrite such a
  file. An aborted merge leaves the environment as the merge set it, so later checks can pass wrongly. Merging a
  branch runs that branch's code, its tests included, with the developer's rights before the merge commit exists
  (T-01-22 in the Phase 1 security report); every branch is the project's own today. A dynamic import through
  `importlib` gets past the package and core import contracts.
- **Network lockdown for tests, when a reason appears.** Run those tests with no network, for example in Docker with
  networking off ([record](knowledge/decisions/2026-12-29-no-socket-guards.md)).

## At the next skill sync

- **Drop the network guard from `python-testing`.** The skill and its guard reference still teach pytest-socket, and
  `python-anti-patterns` points at it. The [record](knowledge/decisions/2026-12-29-no-socket-guards.md) drops it.
- **Teach the UTC rule in `python-timestamps`.** The skill teaches zoned values. The
  [timestamps record](knowledge/decisions/2026-12-22-timestamps.md) now holds every timestamp in UTC and converts to a
  named zone only in query results.
- **Bring the sync rules in line with `CLAUDE.md`.** `.claude/skill-sync/consolidation-rules.md` still sends a
  convention that a sync settles into a decision record, and treats the decision records as the source of every
  convention. Conventions now live in the skills, and a decision record is written only when the project owner asks.

- **Use aiohttp in the Python skills.** Kwatz's own code uses aiohttp for outbound HTTP. Nine skills assume httpx in
  their text or examples, among them `python-resilience`,
  `python-testing`, `python-async`, and `python-fastapi`. The
  [HTTP client record](knowledge/decisions/2026-12-22-preferred-http-client.md) is adopted, so this needs a sync run.

## Tooling

The Python project and its lockfile now exist, so these can be done.

- **commitizen.** Conventional Commits are checked today only by a GSD hook in a gitignored settings file, so only
  an agent's commits in one clone are checked. Add commitizen to the `dev` dependency group and run it as a local
  `commit-msg` hook through `uv run --no-sync`, so its version comes from `uv.lock`. Configure it to read the
  version from Git, because hatch-vcs takes the version from the tag. Decide then whether it also creates the tag
  and the changelog, and whether to check branch names on push.
- **A staleness check for each generated file,** as a local hook in `prek.toml`. The
  [code style record](knowledge/decisions/2026-12-22-python-code-style-and-checks.md) lists it. No generated file
  exists yet.
- **CI.** Run `prek run --all-files` and then the tests. The hooks already run the checks of `uv run poe check`. Until
  then, only a clone with the hook installed is checked.

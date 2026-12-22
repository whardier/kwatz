# TODO

Work that is planned and not yet done. Remove an item when it is finished; the decision record or the commit is the
lasting account. An item that is a tool choice gets a decision record when it is done.

## Soon

- **Where settings load.** The `python-fastapi` skill loads them in `create_app()`, because CORS middleware needs
  the allowed origins before the lifespan runs. The
  [lifecycle record](knowledge/decisions/2026-12-22-application-lifecycle-and-dependency-injection.md) says the
  lifespan builds them. Settle which is right: either a new record that builds on the lifecycle one, or a change to
  the skill in a sync run.
- **Confirm the commit hooks record.** [It](knowledge/decisions/2026-12-22-commit-hooks.md) is a draft: the hook
  list, the exclusions, and the choice of formatter have not been confirmed.

## At the next skill sync

- **Replace httpx with aiohttp in the Python skills.** The project owner wants aiohttp as the HTTP client and httpx
  out of consideration. Nine skills assume httpx in their text or examples, among them `python-resilience`,
  `python-testing`, `python-async`, and `python-fastapi`. This needs a decision record first, then a sync run.

## Once the Python project exists

These wait for a `pyproject.toml` and a lockfile.

- **commitizen.** Conventional Commits are checked today only by a GSD hook in a gitignored settings file, so only
  an agent's commits in one clone are checked. Add commitizen to the `dev` dependency group and run it as a local
  `commit-msg` hook through `uv run --no-sync`, so its version comes from `uv.lock`. Configure it to read the
  version from Git, because hatch-vcs takes the version from the tag. Decide then whether it also creates the tag
  and the changelog, and whether to check branch names on push.
- **The Python hooks.** `uv-lock`, Ruff, the import contracts, and a staleness check for each generated file, as
  local hooks in `prek.toml`. The
  [code style record](knowledge/decisions/2026-12-22-python-code-style-and-checks.md) lists them.
- **CI.** Run `prek run --all-files` and then the tests. Until then, only a clone with the hook installed is
  checked.
- **A setup script** that creates the environment and runs `prek install`.

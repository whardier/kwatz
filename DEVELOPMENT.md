# Developing Kwatz

This page explains how to work on the code, and two things that shape how work is done in this repository: how agent
skills are brought in and refined, and how the project's knowledge base is kept. `CLAUDE.md` holds the rules agents
follow. This page is the explanation for people. Work that is planned and not yet done is in [TODO.md](TODO.md).

## Claude Code setup

`.claude/settings.json` enables the Context7 plugin for this repository, so agents look up current library
documentation here whether or not the plugin is turned on in your own settings. Enabling does not install it. Run
this once in each clone:

```bash
claude plugin install context7@claude-plugins-official --scope project
```

Until then the plugin does not load, and `/plugin` lists it under Errors as not installed here.

GSD agents can call only the tools their `tools` lists name, so `agent_tools."*"` in `.planning/config.json` grants the
Context7 tools to all of them. The GSD installer writes the grant into the agent files, and a change to `agent_tools`
takes effect only when it runs again:

```bash
npx -y @opengsd/gsd-core@1.26.0 --claude --local --relative-includes
```

Keep `--relative-includes`. Without it the installer writes absolute paths from your home directory into the installed
files. Do not edit the agent files by hand: GSD owns them.

If you already have Context7 from Anthropic's directory, the install is refused, because one plugin cannot come
from two sources. Add `--replace` to switch the source:

```bash
claude plugin install context7@claude-plugins-official --replace --scope project
```

With `--scope project` this removes your global copy, so Context7 then loads only in repositories that enable it.
Use `--scope user` to keep it everywhere.

## Working on the code

Set up a clone as the [README](README.md#contributing) describes.

### Checks

`uv run poe check` runs five checks in this order and stops at the first that fails. Each can be run alone:

| Command | What it runs |
| --- | --- |
| `uv run poe lint` | `ruff check .` |
| `uv run poe format` | `ruff format --check .`, which reports and changes nothing |
| `uv run poe types` | `ty check` |
| `uv run poe imports` | `lint-imports`, the import contracts |
| `uv run poe test` | `pytest` |

To let Ruff fix what it can, run `uv run ruff check --fix .` and `uv run ruff format .`.

poethepoet runs these tasks, from `[tool.poe]` in the root `pyproject.toml`. The project owner chose a task runner over
a shell script, and chose to run the type check and the tests on every commit. Commits get slower as the tests grow,
which may need revisiting.

Tests keep the checks complete. `tests/functional/test_hooks.py` compares the checks of `uv run poe check` with the
commit hooks, both ways, so a check dropped from either side fails. A hook counts only when it holds no setting but
those the test lists, so a harmless new setting, such as a `description`, has to be added to that list.
`tests/functional/test_workspace.py` requires every package in the root settings' lists. Neither test can see `SKIP`
or `PYTEST_ADDOPTS` set in the shell, `--no-verify`, a clone without hooks, or a check taken out of both lists.

### Line length

Lines break at 120 columns in every file the project works on directly: code, comments, docstrings, configuration, and
Markdown prose.

- **Python is enforced.** Ruff formats to 120 columns and reports a longer line, a comment included, so the commit hook
  catches it.
- **Everywhere else is best effort.** No check or verifier looks at TOML, YAML, or Markdown. Wrap comments and prose at
  120 when writing or editing them.
- **The knowledge base is wrapped as well,** index and log entries included, with continuation lines indented under
  the entry. A long frontmatter value is written as a folded scalar, `description: >-`.
- **Some lines cannot break** and are left long: a table row, a URL or a link that is longer than the line, and a TOML
  inline table.
- **Files the project does not own are left alone:** `.reference/`, the GSD files under `.claude/` and `.planning/`,
  and `uv.lock`.

### Commit hooks

`git commit` runs the same checks, with Ruff fixing and reformatting as it goes. When Ruff changes a tracked file, the
commit stops: add the change and commit again.

It also runs prek's built-in file checks: large files, merge conflict markers, private keys, JSON, TOML, and YAML
syntax, the executable bit, the final newline, and trailing whitespace. Project-owned JSON is rewritten with sorted
keys and two-space indentation, so a diff shows only what changed. Every hook is a built-in, a script in this
repository, or a tool from `uv.lock`, so nothing is fetched. The hooks that rewrite files skip what the repository does
not own; `prek.toml` lists those paths and says why.

The checks read the whole tree, not only the files in the commit, because a change to `pyproject.toml` alone can break
a rule in a file the commit does not touch. So a commit also checks Python files that Git does not track yet, and Ruff
can rewrite such a file or refuse the commit over it. `uv lock --check` is the exception: it runs when the commit holds
a `pyproject.toml` or `uv.lock`.

A merge without conflicts runs the same checks before the merge commit is made, through Git's `pre-merge-commit`
hook. It leaves out five of the file checks, which name their own stages: file size, executable bit, final newline,
trailing space, and JSON format. When a check fails, Git stops with the merge in progress. Fix the problem, add the
change, and run `git commit`, or run `git merge --abort`.

When Ruff has rewritten a file of the merge, the abort fails with `not uptodate`. `git status --short` marks every such
file in both columns: `MM` for a changed file, `AM` for an added one, `RM` for a renamed one. Run `git restore <file>`
for each of them by name, then abort again. Git does not start a merge that would touch a file with unstaged changes, so
these files hold no work of yours from before the merge. `git restore` does discard what you edited in them since the
merge stopped. Do not run `git restore .`, which also discards your own unstaged changes in every other file. A renamed
file has two names, `RM old -> new`: restore the one after the arrow.

A merge that changes Ruff's settings, or its version in `uv.lock`, can make Ruff rewrite files outside the merge too.
The tracked ones show as ` M`, just like your own edits, and they stay after the abort. Look at each with
`git diff <file>`. When it holds only Ruff's changes, run `git restore <file>`. When it holds your own as well,
`git restore -p <file>` asks for each part of the file whether to discard it. One part can hold both: `s` splits it
where an unchanged line lies between them, and otherwise answer `n` and take Ruff's change out by hand.
`git status --short` shows what is left. A passing `uv run poe check` does not: it can pass with some of these changes
in place. Nothing enforces this cleanup, and the project owner has accepted that risk.

So before a merge that changes Ruff's settings or version, commit your own work or stash it with `git stash -u`, which
takes untracked files along. Ruff's changes and yours can end up in the same file, and Git cannot restore a file that it
does not track. Everything left after the abort is then Ruff's. Restore it first, and run `git stash pop` after that.

After you abort a merge that changed a `pyproject.toml` or `uv.lock`, run `uv sync --locked`. The abort restores the
files and not the environment, which stays as the merge set it. Until you sync, the commit checks can pass where they
should fail, and neither a commit nor `uv run poe check` removes a package that the refused branch added.

The checks use the environment as it is. Run `uv sync` in a new worktree, and after a change to dependencies. Without it
a hook fails, or runs a tool of the same name from your `PATH`. The one exception is a merge without conflicts that
changes a `pyproject.toml` or `uv.lock`: it first runs `uv sync --locked --offline`, which installs what the merged
`uv.lock` names from uv's cache. When a package is not in the cache, the merge is refused: run `uv sync --locked`, which
may download it, and then `git commit`. A merge with conflicts is finished by `git commit`, which does not update the
environment, so run `uv sync --locked` first when that merge changes dependencies.

These add commits and run no check, and there is no CI yet:

- `git cherry-pick`, `git revert`, and `git rebase`, for the commits that they make without stopping. After a conflict,
  `git cherry-pick --continue` and `git revert --continue` do run the commit hooks, and `git rebase --continue` does
  not.
- `git am`, also with `--continue`. It runs hooks of its own, not `pre-commit`.
- A merge made on GitHub.
- Anything with `--no-verify`.

A fast-forward merge makes no commit and runs no check either. The next ordinary commit or `uv run poe check` finds what
slipped through, because the checks read the whole tree.

A clone that was set up before the merge hook existed needs `uv run poe setup` again, and so does every clone after a
change to `default_install_hook_types` in `prek.toml`. Run it in the main checkout: from a linked worktree it installs
the hooks for that worktree only. `git hook list pre-merge-commit`, in Git 2.54 or later, shows whether the merge hook
is installed.

### Import rules

The import contracts are in `[tool.importlinter]` in the root `pyproject.toml`:

- `kwatz-server` and `kwatz-cli` are on top, the ingest and storage packages below them, and `kwatz-core` at the
  bottom. A package imports only from below it, so packages on one level do not import each other.
- `kwatz-cli` imports no ingest or storage package. It may import `kwatz-core`.
- Inside `kwatz-core`, `use_cases` may import `domain`, never the reverse.
- `kwatz-core` imports none of the outside libraries the contract lists, such as `aiohttp`, FastAPI, or Pydantic.

An import inside a function or under `TYPE_CHECKING` counts. The contracts do not see a dynamic import, such as
`importlib.import_module("kwatz_server")`.

Outbound HTTP in Kwatz's own code uses aiohttp. This is a preference and no tool checks it. The
[HTTP client record](knowledge/decisions/2026-12-22-preferred-http-client.md) says how it applies when a dependency is
chosen.

### Dependencies between packages

A package declares every Kwatz package that it imports, with a range such as `kwatz-core~=0.1` in `dependencies`, and
with `workspace = true` in `[tool.uv.sources]`. Outside libraries are declared in `dependencies` too.
`tests/functional/test_dependencies.py` runs deptry over each package's `src/` and fails on an import that is not
declared.

uv does not check the range between workspace packages: `uv sync` and `uv lock --check` pass when the version does not
match it. The built package does carry the range.

### Adding a package

1. Copy a neighbor, such as `packages/kwatz-ingest-github`, to `packages/<name>`. Rename the directory under `src/`,
   and fix its docstring and the smoke test.
2. Change the name in all places in the new `pyproject.toml`: `name`, `description`, `tag-pattern`, `--match`, and the
   comments.
3. Add the import name to four lists in the root `pyproject.toml`: `root_packages`, the layers of the `packages`
   contract, `typeguard-packages`, and the coverage `source`. An ingest or storage
   package also goes into `forbidden_modules` of `cli-is-a-client`.
4. Add it to the package table in the README.
5. Run `uv lock`, then `uv sync`, then `uv run poe check`. `tests/functional/test_workspace.py` fails when a list misses
   the package, or when a tag setting names another package.

### Tests

A test goes into `unit/`, `integration/`, or `functional/` under its package's `tests/`. A test that crosses packages
goes into the root `tests/`. The first test in an empty directory replaces its `.gitkeep`. No directory under `tests/`
has an `__init__.py`.

The `KWATZ_` variables of your shell, in either case, are removed for the whole test run. A connection or a datagram to
any host but `127.0.0.1` and `::1` is refused, also while tests are collected and in the teardown of a fixture. The host
has to be given as an address, not as a name. The guards do not cover a DNS lookup, a subprocess, a library that opens
connections without Python's `socket` module, a test that passes because a library swallowed the refusal, a
`conftest.py` that pytest imports before the guards are set (such as `tests/conftest.py`), or every use of a Unix
socket; see the [draft record](knowledge/decisions/2026-12-23-python-testing.md).

Async tests run under pytest-asyncio in strict mode, as the `python-testing` skill describes. The project owner chose
it over AnyIO's plugin: "we will be testing more than just fastapi async."

### Versions

Each package takes its version from its own Git tags, such as `kwatz-core/v0.1.0`. An environment built before the tag
does not show it until you run `uv sync --reinstall-package kwatz-core`, because uv 0.14 cannot read this repository's
SHA-256 commit IDs.

A package with no tag yet is versioned `0.1.devN`, which is outside `~=0.1`. The workspace does not mind, but a built
package installs outside it only when the Kwatz packages it needs have version tags.

Each package's `pyproject.toml` sets `tag-pattern` and a `git describe` command that match only its own tags, and needs
`setuptools-scm~=10.0` to build. `tag-pattern` gives a deprecation warning and may go in a later setuptools-scm major.
There is no `fallback-version`, because it would hide a broken checkout.

### A failing test first

A commit that holds only a failing test is made with:

```bash
SKIP=pytest,ty git commit
```

This skips the tests and the type check, and every other hook still runs. Use it for nothing else. Until the code that
makes the test pass is committed, any other commit on top is refused, so commit the code next.

## Agent skills

### Why skills are refined instead of installed

Skills published upstream are written for everyone. Installed as they come, an agent loads them as written: with
whatever versions, tools, and defaults their authors chose, overlapping each other, and at full size. This project
treats them as raw material and rewrites each one for itself. Four things drive that.

- **Less context.** Every skill's name and description is loaded in every session, its `SKILL.md` when it activates,
  and its reference files on demand. Upstream skills restate what a model already knows and repeat each other. A
  refined skill keeps what the model would get wrong or cannot know: our decisions, version differences, gotchas, and
  procedure.
- **Better security.** Upstream examples carry insecure defaults that an agent will copy. Every security-sensitive
  claim is checked against current documentation before it is written, and what cannot be confirmed is left out.
- **Staying current.** Upstream skills target whatever was current when they were written. Each run re-verifies the
  project's version targets first, then rewrites every skill to those targets.
- **One answer per question.** Two upstream skills often disagree, or both answer the same prompt. Conflicts are
  resolved once, in a plan, before anything is written.

### How it works

```text
scripts/sync-reference-skills.sh      upstream skills  ->  .reference/skills.sh/   (never loaded, never edited)
/skill-sync-plan                      references + knowledge base  ->  an approved plan
/skill-sync-write                     plan  ->  .claude/skills/   (what agents actually load)
/skill-sync-review                    final checks, measurements, proposed commits
```

- **`.reference/skills.sh/`** holds exactly what the script downloaded. Nothing edits it, and a hook blocks agents
  from writing there. To change it, change the script and run it again.
- **`.reference/local/`** is for preference skills the project writes itself. It holds one today, `python-timestamps`.
- **`.claude/skills/`** holds the active skills. Each one names its source and that source's content hash in its
  frontmatter.
- **Every vendored skill becomes an active skill.** Skills are merged only where they are redundant or contradict
  each other. A skill that is not wanted is removed from the ingest script, not left behind.
- **The knowledge base wins.** Adopted decisions and version targets override whatever a reference recommends.
- **The Open Knowledge Format skills** are the exception. They are copied through with the source block added and
  can be adapted to local requirements by one recorded patch. No patch is on file today: they match upstream.

The rules are in `.claude/skill-sync/consolidation-rules.md`. Each run is logged in `.claude/skill-sync/sync-log.md`:
a summary of what was factored out, updated, refreshed, and filled in, then every decision, correction, and open item.

### Knowing when a skill is out of date

```bash
scripts/skill-drift.py
```

It compares the hash each active skill recorded with the vendored lock file, and fails when a reference changed
upstream after its skill was built, or when a reference has no active skill at all. The ingest script runs it at the
end and prints which references moved.

A skill can also go out of date from the other side: a decision or version target changes. The plan phase checks for
that by reading what moved in `knowledge/` since the last run.

### What the first run showed

The first run, on 2026-12-21 and 2026-12-22, turned 24 reference skills into 25 active ones. The details are in the
sync log. What stood out:

- **Size moved to where it is cheapest.** Reference files, loaded only on demand, went from about 634,000 characters
  to about 116,000. Descriptions, paid in every session, went from 10,682 to 10,033. `SKILL.md` bodies grew, from
  about 174,000 to about 190,000, because many skills folded short reference files into the body. 19 of the 23
  refined skills are over the 6,000-character target; none is over the 12,000 ceiling.
- **Upstream guidance was often stale.** The run recorded 87 corrections. Examples: a LangChain agent constructor and
  memory classes that no longer exist, an OpenTelemetry Collector processor and component names that are deprecated,
  a packaging metadata form that is deprecated, an unmaintained profiler, and Python floors from 3.7 to 3.12.
- **Insecure defaults were common.** Eighteen of the corrections were security fixes. Among them: API keys and
  passwords written into examples, a stored publishing token where trusted publishing is available, JWT decoding with
  no required claims or fixed algorithm list, a login that revealed which users exist through timing, receivers bound
  to every interface, `:latest` images, a privileged container where a read-only mount does the job, and validation
  errors that echo the input into logs.
- **The references disagreed on basics.** pip or uv, Black or Ruff, mypy or pyright, setuptools or Hatchling. None of
  it could be consolidated until the project had [version targets](knowledge/standards/version-targets.md).
- **Some contradictions were really project decisions.** Where two skills disagreed about how code should be written,
  the answer belonged in the knowledge base, not in a skill. Those became decision records.
- **Examples are worth running.** Where it was practical, examples were executed against the targeted versions
  instead of trusted. That is how a wrong claim about FastAPI sub-application lifespans was caught later.
- **Completeness has to be enforced.** The first attempt activated only the skills that looked relevant that day. The
  drift check now fails until every reference has an active skill.

Still open from that run: no security advisory source is checked. Context7 was not available during the first
run, so it verified against canonical documentation by URL; later runs use Context7 first when the session has it.
Decisions adopted after the skills were written left several skills behind them; the sync log lists each one under
"Standards delta for the next run", and a second run picks them up.

## Knowledge base

`knowledge/` is the project's durable memory. It is an
[Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle: Markdown files
with YAML frontmatter, tracked in Git, read and written directly with no server.

| Directory | Holds | Changes how |
| --------- | ----- | ----------- |
| `knowledge/decisions/` | Decision records. These are the project's ADRs | New dated records. Adopted ones stay as is |
| `knowledge/standards/` | Version targets for the runtime and tools | Edited in place when a target moves |
| `knowledge/architecture/` | arc42 chapters, one file per chapter. None is written yet | Edited in place |
| `knowledge/integrations/` | Integration control registrations (ICRs). None is registered yet | Edited in place |
| `knowledge/log.md` | What changed in the bundle, newest first | Appended |

### Decisions

- **Records are few.** A decision record is for an architectural decision the project owner made or confirmed:
  structure, a public interface, a storage or data format, scope, or an accepted risk to security or data. Tool
  settings, workflow rules, and how a check is built belong in this guide and in comments beside the settings. Planned
  work and open risks belong in [TODO.md](TODO.md). What a refined skill teaches stays in the skill.
- **Context is refined in place.** This guide, `CLAUDE.md`, and `TODO.md` are edited where they already cover a
  subject. Nothing is appended as a dated note.
- **Agents ask before recording.** An agent proposes a decision record and writes it when the project owner agrees.
- **Check before deciding.** Start at `knowledge/decisions/index.md`. Every line ends with the record's ADR status.
- **A decision file is named by date and area of work,** such as `2026-12-22-python-testing.md`. The name does not
  state the answer, so it still fits when the answer grows. A decision not to use, build, or do something is the
  exception: it is named `no-<thing>`, such as `2026-12-22-no-authentication.md`.
- **Context opens with a Derivation paragraph.** It says who or what the decision came from, how it was reached,
  whether the owner took an agent's recommendation, and which sources support it. It separates what the owner decided
  from what an agent filled in.
- **A record is a draft until the project owner agrees to it.** A draft may be rewritten freely.
- **An adopted record is not edited again.** An adjustment is a new dated record that links back to the one it builds
  on and says what changed, so the trajectory can be followed. A replacement marks the old record deprecated and
  leaves its reasoning as written.
- **Nothing is invented.** If the reason for a decision was not given, the record says so.
- **Adopted records do not link to drafts,** and do not describe passing state. That belongs in the log.

### Integration control registrations

An ICR registers one interface that something outside its owner depends on: who owns it, who subscribes to it, how
open it is, and its status. The idea comes from the VA's VistA ICR process. Kwatz is the custodian of what it
publishes (an MCP tool, an HTTP route group, a command with stable output, a data format) and a subscriber to what it
consumes. Unlike a decision, a registration is kept current in place.

### Validating

```bash
uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict
uv run --no-project --with pyyaml .claude/skills/okf-consume/scripts/scan.py knowledge --grep <word>
```

The first checks the whole bundle. A hook runs it whenever an agent writes a file under `knowledge/`, and every error
and warning is fixed before the work is finished. The second searches the bundle and shows each record's type and
status.

Do not run mdformat on `knowledge/`. It breaks footnote citations.

### How the two fit together

A refined skill is the project's guidance for its area, and it does not need a decision record behind it. A skill
never states a version that the version targets do not hold.

A decision record on a subject a skill covers exists only where the project owner wanted that rule fixed and enforced.
Such a record is an input to skill refinement: once it is adopted, the next sync run rewrites the skills that touch it.
A draft decision changes no skill.

---
name: python-code-style
description: >
  Load when configuring Ruff, fixing a lint or format failure, naming a module, class, function, or constant, ordering
  imports, writing a docstring or comment, or changing commit hooks or the CI gate. Covers the Ruff rule set, naming,
  docstrings, prek hooks, CI. Not for type checker settings (python-type-safety) or READMEs
  (documentation-and-adrs).
sources:
  - path: .reference/skills.sh/.agents/skills/python-code-style
    date: 2026-12-22
    hash: ac7538b1ccb0e4b1cbcccfe883ff3d5e004e138af1b6830359a81a0400abc71c
  - path: .reference/skills.sh/.agents/skills/python-code-style
    date: 2026-12-30
    hash: ac7538b1ccb0e4b1cbcccfe883ff3d5e004e138af1b6830359a81a0400abc71c
---

# Python code style

Targets Ruff 0.17, prek 0.6, and Python 3.14. Ruff is the only linter and formatter: Ruff, not the stale Black,
isort, or flake8. The formatter decides layout; do not argue with it or hand-format around it. The decision is
`knowledge/decisions/2026-12-22-python-code-style-and-checks.md`.

## Ruff configuration

```toml
[tool.ruff]
line-length = 120
target-version = "py314"
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "D", "UP", "B", "C4", "SIM", "TID", "DTZ", "ANN", "ASYNC", "RUF"]
ignore = ["E501"]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.lint.isort]
known-first-party = ["demo"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["D"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
docstring-code-format = true
```

| Selector | Checks |
| -------- | ------ |
| `E`, `W`, `F` | pycodestyle and Pyflakes: syntax-level errors, unused imports and names |
| `I` | import order and grouping |
| `N` | PEP 8 naming |
| `D` | docstrings, in the Google convention |
| `UP` | syntax older than the target: `List[int]`, `Optional[X]`, `TypeVar` generics, `timezone.utc` |
| `B`, `C4`, `SIM` | likely bugs, comprehensions, simplifications |
| `TID` | `TID252`: relative imports |
| `DTZ` | naive standard-library datetimes. A hit usually means the code should use Whenever: `python-timestamps` |
| `ANN` | missing annotations, and `Any` in a signature (`ANN401`) |
| `ASYNC` | blocking calls in `async def` (`time.sleep`, `open`, subprocesses), and a `timeout` parameter on one |
| `RUF` | Ruff's own rules, including unused `# noqa` (`RUF100`) |

- `target-version` repeats the floor in `requires-python`. Change both together.
- `E501` is ignored because the formatter owns line length. It leaves a line long only when it cannot split it.
- Ruff rejects an unknown setting or selector, so a successful run confirms the configuration.
  `uv run ruff rule <code>` explains a rule; `uv run ruff linter` lists the selectors.
- `ASYNC109` rejects `async def f(timeout=...)`: the caller wraps the call in `asyncio.timeout()` instead.

This block is the baseline, not a fixed list. Once the project has a `pyproject.toml`, that file is the truth.

- To add, drop, or ignore a rule family, change `pyproject.toml` and put the reason in a comment beside it. That
  needs no decision record.
- A second linter or formatter, a different line length, or dropping a whole area the conventions rely on (typing
  syntax, import form, docstrings) does need one.
- Vendored or verbatim code is excluded from lint and format (`extend-exclude`), with a comment that says why.

## Commands

```bash
uv add --dev "ruff~=0.17.0"
uv run ruff check --fix .
uv run ruff format .
```

- Run `check --fix` before `format`, because a fix can leave code the formatter then reflows.
- `--unsafe-fixes` can change behavior. Read the diff (`--diff`) before applying them.
- Fix a finding instead of silencing it. When a rule is wrong for one line, write `# noqa: <code>` with the code and
  a reason after it. Never write a bare `# noqa`. A rule that is wrong for a directory goes in `per-file-ignores`.

## Naming

- Modules and packages: `snake_case`, spelled out. `user_repository.py`, not `usr_repo.py`.
- Classes and type aliases: `PascalCase`. An acronym stays uppercase: `HTTPClientFactory`.
- Functions, methods, variables, parameters: `snake_case`. A function name starts with a verb: `get_user_by_email`.
- Module-level constants: `SCREAMING_SNAKE_CASE`, with the unit in the name: `DEFAULT_TIMEOUT_SECONDS`.
- Internal names start with one underscore.
- Prefer a clear long name to an abbreviation.

## Imports

- Absolute only, including inside `__init__.py`: `from demo.utils import retry`, never `from ..utils import retry`.
- Three groups separated by a blank line: standard library, third party, first party. Ruff sorts them; do not order
  by hand. `known-first-party` tells it which names are ours.
- Import at module top. Import abstract types from `collections.abc`, not `typing`.

## Docstrings

Every public module, class, function, and method has a Google-style docstring. Tests are exempt.

```python
def process_batch(
    items: Sequence[str],
    max_workers: int = 4,
    on_progress: Callable[[int, int], None] | None = None,
) -> list[str]:
    """Process items with a worker pool.

    Args:
        items: The items to process. Must not be empty.
        max_workers: Upper bound on concurrent workers.
        on_progress: Called with ``(completed, total)`` after each item.

    Returns:
        The processed items, in input order.

    Raises:
        ValueError: If ``items`` is empty.

    Example:
        >>> process_batch(["a"], max_workers=1)
        ['A']
    """
```

- The first line is one sentence in the imperative mood that fits on the line, ending with a period.
- A one-line docstring is enough when the signature says the rest: `"""Return the user with this ID."""`.
- Do not repeat types in `Args`; the annotations hold them. Say what a value means, its units, and its constraints.
- List every exception the caller is expected to handle under `Raises`.
- A class docstring describes the class and lists public attributes under `Attributes`. `__init__` gets its own
  docstring with `Args`.
- `docstring-code-format` formats the code in `Example` sections, so write it as real code.
- Update the docstring in the same change as the behavior it describes.

## Comments

- A comment says why, not what: the constraint, the trade-off, or the mistake it prevents.
- A decision that lives in one module is explained in that module's docstring.
- A pure function carries a doctest example, as above. `python-testing` runs them.

## Layout

The formatter produces these; write them this way to begin with.

- One parameter per line with a trailing comma once a signature does not fit on one line.
- Wrap a long chain or expression in parentheses and break before each `.method()` call or operator.
- Build a long message from adjacent f-string literals inside parentheses, not with backslashes or `+`.

## Hooks

prek is the hook runner, configured in `prek.toml` at the repository root. It reads the pre-commit hook format, and
the stale choice is `pre-commit` itself.

```toml
[[repos]]
repo = "builtin"
hooks = [
  { id = "check-merge-conflict" },
  { id = "check-added-large-files" },
  { id = "detect-private-key" },
  { id = "check-toml" },
  { id = "check-yaml" },
  { id = "check-json" },
  { id = "trailing-whitespace" },
  { id = "end-of-file-fixer" },
]

[[repos]]
repo = "local"

[[repos.hooks]]
id = "uv-lock"
name = "uv lock --check"
language = "system"
entry = "uv lock --check"
files = '^(pyproject\.toml|uv\.lock)$'
pass_filenames = false

[[repos.hooks]]
id = "ruff-check"
name = "ruff check"
language = "system"
entry = "uv run --no-sync ruff check --fix"
types = ["python"]

[[repos.hooks]]
id = "ruff-format"
name = "ruff format"
language = "system"
entry = "uv run --no-sync ruff format"
types = ["python"]

[[repos.hooks]]
id = "import-contracts"
name = "import contracts"
language = "system"
entry = "uv run --no-sync lint-imports"
types = ["python"]
pass_filenames = false

[[repos.hooks]]
id = "ty"
name = "ty check"
language = "system"
entry = "uv run --no-sync ty check"
always_run = true
pass_filenames = false

[[repos.hooks]]
id = "pytest"
name = "pytest"
language = "system"
entry = "uv run --no-sync pytest"
always_run = true
pass_filenames = false
```

- Project tools run as **local** hooks through `uv run --no-sync`, so the version comes from `uv.lock` alone. Do not
  add a published hook repository for Ruff or uv: its pinned `rev` is a second version that nothing keeps in step.
- `repo = "builtin"` hooks ship inside prek and need no network. A built-in hook takes no `entry`.
- `--no-sync` needs the environment to exist. The setup script runs `uv sync --locked`, then
  `uv run --no-sync prek install`.
- prek appends the staged file names to `entry`. Set `pass_filenames = false` for a tool that checks the whole
  project.
- The import contracts belong to `python-architecture-patterns`. Add a local hook of the same shape for each
  generated file that has a staleness check.
- Every commit also runs `ty check` and the tests. A commit that holds only a failing test uses
  `SKIP=pytest,ty git commit`; no other commit skips them.

## CI gate

CI runs the same hooks, so the gate and a developer's machine cannot drift apart. It does not call Ruff on its own.

```bash
uv sync --locked
uv run --no-sync prek run --all-files
uv run --no-sync pytest --hypothesis-profile=ci
```

The hooks already run `ty check`. The tests run again for the `ci` Hypothesis profile.

`prek run --all-files` exits non-zero when a hook fails or rewrites a file. The checkout needs full history, because
the version comes from Git tags; `python-uv` has the workflow steps around these commands.

## Elsewhere

- Type checker configuration and annotation rules: `python-type-safety`.
- README and changelog shapes: `documentation-and-adrs`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-type-safety` (`.claude/skills/python-type-safety/`): load when configuring ty or fixing a type error.
- `python-uv` (`.claude/skills/python-uv/`): load when adding a tool to the project or writing the CI workflow.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when a `DTZ` rule fires.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing or changing the
  import contracts the hook runs.
- `python-testing` (`.claude/skills/python-testing/`): load when configuring doctests or the test run.
- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when writing a README, a changelog, or
  comments.

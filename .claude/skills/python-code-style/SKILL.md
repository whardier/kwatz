---
name: python-code-style
description: >
  Load when configuring Ruff, fixing a lint or format failure, naming a module, class, function, or constant, ordering
  imports, or writing a docstring. Covers the Ruff rule set, formatter settings, naming, import order, and
  Google-style docstrings. Not for type checker settings (python-type-safety) or READMEs and changelogs
  (documentation-and-adrs).
sources:
  - path: .reference/skills.sh/.agents/skills/python-code-style
    date: 2026-12-22
    hash: ac7538b1ccb0e4b1cbcccfe883ff3d5e004e138af1b6830359a81a0400abc71c
---

# Python code style

Targets Ruff 0.17 and Python 3.14. Ruff is the only linter and formatter: Ruff, not the stale Black, isort, or
flake8. The formatter decides layout; do not argue with it or hand-format around it.

## Ruff configuration

```toml
[tool.ruff]
line-length = 120
target-version = "py314"
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "D", "UP", "B", "C4", "SIM", "TID", "DTZ", "ANN", "RUF"]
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
| `DTZ` | naive datetimes, including `datetime.utcnow()` |
| `ANN` | missing annotations, and `Any` in a signature (`ANN401`) |
| `RUF` | Ruff's own rules, including unused `# noqa` (`RUF100`) |

- `target-version` repeats the floor in `requires-python`. Change both together.
- `E501` is ignored because the formatter owns line length. It leaves a line long only when it cannot split it.
- Ruff rejects an unknown setting or selector, so a successful run confirms the configuration.
  `uv run ruff rule <code>` explains a rule; `uv run ruff linter` lists the selectors.

## Commands

```bash
uv add --dev "ruff>=0.17,<0.18"
uv run ruff check --fix .
uv run ruff format .
uv run ruff check . && uv run ruff format --check .
```

- The last line is the CI form: it changes nothing and fails on any finding.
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

## Layout

The formatter produces these; write them this way to begin with.

- One parameter per line with a trailing comma once a signature does not fit on one line.
- Wrap a long chain or expression in parentheses and break before each `.method()` call or operator.
- Build a long message from adjacent f-string literals inside parentheses, not with backslashes or `+`.

## Elsewhere

- Type checker configuration and annotation rules: `python-type-safety`.
- README and changelog shapes: `documentation-and-adrs`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-type-safety` (`.claude/skills/python-type-safety/`): load when configuring ty or fixing a type error.
- `python-uv` (`.claude/skills/python-uv/`): load when adding Ruff to the project or running it in CI.
- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when writing a README, a changelog, or
  comments.

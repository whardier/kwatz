# Phase 1: Workspace and Guardrails - Pattern Map

**Mapped:** 2026-12-22
**Files analyzed:** 22 file groups (new and modified)
**Analogs found:** 18 / 22 (most Python config analogs are tracked skill templates, not running code)

No Python package, `pyproject.toml`, lockfile, or test exists in this repository. There are three kinds of analog:

- **Code:** `scripts/*.py`, `prek.toml`, the knowledge records, and the top-level documents.
- **Template:** examples in tracked `.claude/skills/` files. Read them only; they change through a skill sync.
- **Research:** `01-RESEARCH.md` "Patterns 1-6", which the researcher ran in a throwaway clone. Where a template and
  the research differ, follow the research (and locked decisions above both). Differences are listed below.

All analog paths were listed by `git ls-files`.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `pyproject.toml` (root, virtual) | config | batch | `.claude/skills/python-code-style/SKILL.md`, `python-testing/references/guards.md`, `python-architecture-patterns/references/import-contracts.md` | template |
| `packages/*/pyproject.toml` (7) | config | batch | `.claude/skills/python-packaging/SKILL.md` | template (partial) |
| `packages/*/src/*/__init__.py` (7), `kwatz_core/{domain,use_cases}/__init__.py` | model (skeleton) | n/a | `scripts/skill-drift.py` (module docstring only) | partial |
| `packages/*/src/*/py.typed` (7) | config | n/a | none | none |
| `packages/*/tests/unit/test_package.py` (7) | test | request-response | `python-testing/SKILL.md` (markers) | template (partial) |
| `conftest.py` (root) | test config | transform | `python-testing/references/guards.md` | template, exact |
| `tests/functional/test_contracts.py` | test | batch (subprocess) | research Pattern 6; `scripts/skill-drift.py` for subprocess style | research |
| `tests/functional/test_guards.py` | test | request-response | `guards.md` canary; research Pattern 6 | template |
| `tests/functional/test_workspace.py` | test | file-I/O | `scripts/check-knowledge-attributes.py` | role-match |
| `tests/functional/test_dependencies.py` (deptry, D-13) | test | batch | `scripts/skill-drift.py` | partial |
| `uv.lock` | config | batch | none (generated) | none |
| `.python-version` | config | n/a | none | none |
| `prek.toml` (modify) | config | event-driven | itself; `python-code-style/SKILL.md` hooks | exact |
| `.gitignore` (modify) | config | n/a | itself | exact |
| `scripts/check-knowledge-attributes.py` (modify) | utility | file-I/O | itself | exact |
| `scripts/skill-drift.py` (modify) | utility | file-I/O | itself | exact |
| `README.md` (modify) | docs | n/a | itself | exact |
| `TODO.md` (modify) | docs | n/a | itself | exact |
| `knowledge/standards/version-targets.md` (modify) | docs | n/a | itself | exact |
| `knowledge/decisions/<date>-<area>.md` (new) | docs | n/a | `knowledge/decisions/2026-12-22-check-command.md` | exact |
| `knowledge/decisions/index.md`, `knowledge/log.md` (modify) | docs | n/a | themselves | exact |
| `.gitattributes`, `docs/assets/kwatz.jpg` | config | file-I/O | already in place | verify only, do not redo |

## Pattern Assignments

### `pyproject.toml` (root)

**Source of truth:** research Patterns 2, 3, 4 (`01-RESEARCH.md`, sections "Root `pyproject.toml`", "Import
contracts", "Tasks"). Copy those blocks. The templates below show the house style they came from.

**Ruff** (`.claude/skills/python-code-style/SKILL.md` lines 22-42):
```toml
[tool.ruff]
line-length = 120
target-version = "py314"
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "D", "UP", "B", "C4", "SIM", "TID", "DTZ", "ANN", "ASYNC", "RUF"]
ignore = ["E501"]
```

**uv** (`.claude/skills/python-uv/SKILL.md` lines 68-73, 96-100):
```toml
[dependency-groups]
dev = ["prek~=0.6.0", "pytest~=9.0", "ruff~=0.17.0", "ty~=1.0"]

[tool.uv]
required-version = "~=0.14.0"
exclude-newer = "3 days"

[tool.uv.workspace]
members = ["packages/*"]
```

**Contracts** (`python-architecture-patterns/references/import-contracts.md` lines 10-29): same table shape, but
seven `root_packages` instead of one `root_package`.

**Where the templates are wrong for this repository:**

| Template says | Do instead | Why |
|---|---|---|
| `src = ["src", "tests"]`, `testpaths = ["src", "tests"]` | `packages/*/...` and `tests`; `testpaths = ["packages", "tests"]` | workspace layout |
| `per-file-ignores` `"tests/**"` | `"**/tests/**"` | member tests are nested |
| `known-first-party = ["demo"]`, `pythonpath = ["tests/support"]` | omit (not in research config) | no support directory |
| Ruff table has no `extend-exclude` | `[".reference", ".claude", "*.md"]` | Ruff 0.17 rewrites Markdown code blocks |
| `forbidden_modules` includes `"httpx"` in the core contract | separate `no-httpx` contract plus Ruff `banned-api` | D-11 covers tests |
| `python-uv` line 103: `uv sync` acts on the root, use `--all-packages` | plain `uv sync` | research Q1: virtual root syncs all members |
| `dependencies = ["httpx~=..."]` | no runtime dependencies | D-11 |

### `packages/*/pyproject.toml` (7)

**Analog:** `.claude/skills/python-packaging/SKILL.md` lines 23-32
```toml
[build-system]
requires = ["hatchling~=1.0", "hatch-vcs~=0.5.0"]
build-backend = "hatchling.build"

[project]
name = "demo"
dynamic = ["version"]
description = "One sentence that says what the package does."
readme = "README.md"
requires-python = ">=3.14"
```

**Copy research Pattern 1 instead.** It adds `setuptools-scm~=10.0`, `tag-pattern`, `raw-options` with
`root = "../.."` and a per-package `--match`, `[tool.uv.sources]`, and per-member `cache-keys`. It has no `readme`
key; do not add one without adding the file. The `python-uv` template puts `cache-keys` in the root (line 74), which
has no effect on members.

Member dependencies carry a `~=0.1` range (D-15): the four capability packages declare `kwatz-core~=0.1`;
`kwatz-server` declares core and the four; `kwatz-core` declares none. `kwatz-cli` declares none until it first
imports the core (D-14). A package that needs no `[tool.uv.sources]` omits the table.

### Source skeletons and `py.typed`

**Analog for the module docstring:** `scripts/skill-drift.py` line 17 (one-line summary form):
```python
"""Compare recorded source hashes of active skills with the reference lock file."""
```
Ruff's `D` rules apply to `src/`, so every `__init__.py` needs a docstring. `py.typed` is an empty file; check that
the `end-of-file-fixer` hook leaves it alone (expected for an empty file, not run here).

### `packages/*/tests/unit/test_package.py`

**Analog:** `.claude/skills/python-testing/SKILL.md` line 66
```python
pytestmark = pytest.mark.unit
```
A smoke test that imports the package is enough. No `__init__.py` in `tests/`. `--import-mode=importlib` lets the
seven same-named files coexist.

### `conftest.py` (root)

**Analog:** `.claude/skills/python-testing/references/guards.md` lines 66-79
```python
AMBIENT_PREFIXES = ("SHOP_", "AWS_")  # the settings prefix, plus each provider's variables as it is adopted
FAKE_ENVIRONMENT = {"SHOP_ENVIRONMENT": "test"}  # placeholder values, never real ones


@pytest.fixture(autouse=True)
def no_ambient_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in os.environ:
        if name.startswith(AMBIENT_PREFIXES):
            monkeypatch.delenv(name)
    for name, value in FAKE_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)
```
Adapt: prefix `KWATZ_` (research: no provider is chosen), add docstrings, and place it at the repository root so it
covers `packages/` and `tests/`. It must import no `kwatz_*` module (`guards.md` lines 93-100): typeguard then
stops the run with `INTERNALERROR`.

### `tests/functional/test_contracts.py`

Copy research Pattern 6 as written. It copies the tree to `tmp_path`, plants a violation, and runs `lint-imports`
and `ruff` from the running environment's `bin`.

**Subprocess style in the repository** (`scripts/skill-drift.py` lines 62-70):
```python
result = subprocess.run(
    ["patch", "--strip=1", "--silent", "--no-backup-if-mismatch", f"--input={patch}"],
    cwd=base, capture_output=True, text=True, check=False,
)
if result.returncode != 0:
```
Argument list, no shell, `check=False`, assert on `returncode` and output.

### `tests/functional/test_guards.py`

**Analog:** `guards.md` lines 105-108
```python
def test_typeguard_is_active() -> None:
    with pytest.raises(typeguard.TypeCheckError):
        slugify(42)  # type: ignore[arg-type]
```
Skeletons have no annotated function, so use the research variant that inspects `sys.meta_path` for
`TypeguardFinder`, plus the network-block test (research Pattern 6). Mark `functional`.

### `tests/functional/test_workspace.py`

**Analog:** `scripts/check-knowledge-attributes.py`, which checks that several places agree and names each mismatch.

Registry plus comment naming the other place to change (lines 30-36):
```python
# Concept type -> its registered attributes. Add a row here and in knowledge/standards/frontmatter-attributes.md.
ATTRIBUTES: dict[str, dict[str, Attribute]] = {
```
Collect problems, each prefixed with the path (lines 106-117):
```python
for path in sorted(KNOWLEDGE.rglob("*.md")):
    ...
    problems += check_attributes(path, meta)
```
In the test, read the root and member TOML with `tomllib`, collect mismatches, and `assert problems == []`. The list
of places to check is in research Pattern 6. Resolve the root as `Path(__file__).resolve().parents[2]`.

### `tests/functional/test_dependencies.py`

Command in research Q3, one `subprocess.run` per member, same style as above. Keep the comment explaining
`--ignore DEP002`. It was run from a shell only, not from pytest.

### `prek.toml` (modify)

**Existing local block** (lines 39-44), the house style (inline tables, `language = "system"`, a comment):
```toml
[[repos]]
repo = "local"
hooks = [
  # Registered x-adr-* and x-arc42-* attributes only; a decision's x-adr-status, OKF status, and index line agree.
  { id = "knowledge-attributes", name = "check knowledge attributes", language = "system", entry = "python3 scripts/check-knowledge-attributes.py", files = '^(knowledge/|scripts/check-knowledge-attributes\.py$)', pass_filenames = false },
]
```
Add the research Pattern 5 hooks in this inline form, not the skill's `[[repos.hooks]]` form. Differences from
`python-code-style/SKILL.md` lines 181-206: `uv-lock` `files` must match member `pyproject.toml` files; both Ruff
hooks need `--force-exclude`; `import-contracts`, `ty`, and `pytest` use `always_run = true`. The skill says not to
add a `ty` hook without asking; D-09 has asked.

Rewrite the header comment, lines 5-7, which says these hooks will join later. Add the hooks last, after
`uv run poe check` passes, because this clone already has the prek hook installed.

### `.gitignore` (modify)

The file is gibo-generated blocks followed by a hand-written section at the end (lines 397-398):
```
# Local
tmp/
```
Add `.import_linter_cache/` under its own comment near the end. The file is excluded from the whitespace fixers.

### `scripts/check-knowledge-attributes.py` (modify)

Ruff `D101`/`D103` and two `ty` errors. Lines 22, 63, 83, 103 lack docstrings. Existing form (line 53):
```python
    """Return the top-level keys of a file's frontmatter, or None when it has none."""
```
Lines 75-76, where the `ty` errors are:
```python
elif registered[key].values is not None and value not in registered[key].values:
    problems.append(f"{path}: {key} is {value!r}; expected one of {', '.join(registered[key].values)}")
```
Bind to a local: `elif (allowed := registered[key].values) is not None and value not in allowed:`.

### `scripts/skill-drift.py` (modify)

`main()` at line 86 lacks a docstring; `ruff format` also rewrites the file (two blank lines are missing before the
`__main__` guard at line 141). Keep the comment frontmatter (lines 2-16) and the executable bit (mode 100755, checked
by a hook). The research counts five Ruff findings across both scripts; confirm with `ruff check scripts`.

### `README.md` (modify)

- Line 3 already shows the image: `![Kwatz](docs/assets/kwatz.jpg)`. Keep it.
- Lines 9-10: status note says there is no application code. Update it.
- Lines 52-59: layout table, two columns `| Path | What it holds |`. Add `packages/` and `tests/`; the `scripts/` row
  still applies.
- Lines 61-67 "Contributing": replace the manual `git lfs install` instruction with prerequisites (Git, Git LFS,
  uv 0.14), `uv run poe setup`, `uv run poe check`, and the new-worktree note. Prose wraps near 116 columns.

### `TODO.md` (modify)

Under "Once the Python project exists" (from line 21), remove "The Python hooks" (lines 30-32) and "A setup script"
(line 35). Keep commitizen and CI. The "Python hooks" item also lists a staleness check for each generated file;
none exists in this phase, so say so if the item is dropped. Rule from lines 3-4: "Remove an item when it is
finished".

### `knowledge/standards/version-targets.md` (modify)

Row shape (lines 33-34, 47); add after line 47:
```markdown
| Thing | Target | Latest on the verified date | Notes |
| pytest-asyncio | 1 | 1.5.0 | Runs async tests, in strict mode. |
```
For poethepoet: `0.49 (pre-1.0)`. Also extend the approval prose (lines 13-17) and the "Last verified" note
(lines 21-23). setuptools-scm is a new build requirement; decide whether it needs a row.

### Decision records, index, and log

**Analog:** `knowledge/decisions/2026-12-22-check-command.md` lines 1-19
```markdown
---
type: Decision
title: Check command. poethepoet tasks, with types and tests on every commit
description: ...
x-adr-status: provisional
tags: [python, tooling, hooks]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-22T23:29:47Z" }
---

# ...

## Builds on
## Context      (names the .planning/ file it came from)
```
New records start at `x-adr-status: draft` and `status: draft` (the analog has none because it is provisional). Do
not edit records that have left draft. Candidates are in research "Decisions this research raises" and D-13 to D-17;
the record on member ranges builds on `2026-12-22-dependencies-and-pinning.md`.

**Index line** (`knowledge/decisions/index.md`):
```markdown
* [Title](file.md) - One-sentence description. **ADR status: draft.**
```
**Log entry** (`knowledge/log.md`, newest first under `## 2026-12-22`):
```markdown
* **Creation**: Recorded the ... [check command](decisions/2026-12-22-check-command.md) decision: ...
```

## Shared Patterns

### Docstrings and typing
**Source:** `scripts/check-knowledge-attributes.py` lines 2-20, 52-53, 63
**Apply to:** all new Python. Module docstring stating what and why, Google convention, full annotations, built-in
generics and `X | None`. Lines up to 120 columns. Absolute imports only.

### Exit status and error reporting
**Source:** `scripts/check-knowledge-attributes.py` lines 115-121
```python
for problem in problems:
    print(problem, file=sys.stderr)
return 1 if problems else 0
```

### Local hooks and tool invocation
**Source:** research Pattern 5 and `python-code-style/SKILL.md` lines 208-214
**Apply to:** `prek.toml` and tasks. Hooks use `uv run --no-sync <tool>`; no published hook repositories.

### Excluding files the repository does not own
**Source:** `prek.toml` lines 11-19
**Apply to:** Ruff `extend-exclude`, ty `exclude`, hook `--force-exclude`. Cover `.reference` and `.claude`.

### Validation of knowledge changes
```bash
uv run --no-project --with pyyaml .claude/skills/okf-generate/scripts/validate.py knowledge --strict
```
Do not run mdformat on `knowledge/`.

### Worktrees
An executor in a new worktree runs `uv sync` (or `uv run poe setup`) before committing (research Pitfall 4).

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `uv.lock` | config | batch | Generated by `uv lock`, after the owner's package checkpoint |
| `.python-version` | config | n/a | None exists; content `3.14` |
| `packages/*/src/*/py.typed` | config | n/a | Empty marker |
| Poe `[tool.poe.tasks]` table | config | batch | No task runner in the repository; use research Pattern 4 |

## Metadata

**Analog search scope:** `scripts/`, `prek.toml`, root documents, `knowledge/`, `.claude/skills/python-*`
**Not checked:** library behavior. Context7 was not used by this mapping; tool configuration comes from the research
runs and the skill templates.
**Pattern extraction date:** 2026-12-22

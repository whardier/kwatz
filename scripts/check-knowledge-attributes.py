#!/usr/bin/env python3
"""Check the project's own frontmatter attributes in knowledge/.

The project adds attributes to OKF frontmatter in two namespaces: x-adr-* on decision records and x-arc42-* on
architecture chapters. This script checks that:

- every attribute in those namespaces is registered below, sits on the right concept type, and holds an allowed value;
- every required attribute is present;
- a decision's OKF status agrees with its x-adr-status, and so does its line in the decisions index.

The rules are in knowledge/decisions/2026-12-22-adr-status.md, and the attributes are listed for readers in
knowledge/standards/frontmatter-attributes.md. Change that file and ATTRIBUTES together. Run from the repository
root.
"""

import pathlib
import re
import sys
from typing import NamedTuple


class Attribute(NamedTuple):
    """One registered frontmatter attribute: whether it is required, and the values it may hold."""

    required: bool
    values: tuple[str, ...] | None  # None accepts any value.


# Namespace prefix -> the concept type that owns it.
NAMESPACES = {"x-adr-": "Decision", "x-arc42-": "Architecture Chapter"}

# Concept type -> its registered attributes. Add a row here and in knowledge/standards/frontmatter-attributes.md.
ATTRIBUTES: dict[str, dict[str, Attribute]] = {
    "Decision": {
        "x-adr-status": Attribute(True, ("draft", "provisional", "adopted", "divesting", "deprecated")),
    },
    "Architecture Chapter": {},
}

# Each x-adr-status and the OKF status values a record at it may carry. None means the line is left out.
OKF_STATUS: dict[str, tuple[str | None, ...]] = {
    "draft": ("draft",),
    "provisional": (None, "stable"),
    "adopted": (None, "stable"),
    "divesting": (None, "stable"),
    "deprecated": ("deprecated",),
}

KNOWLEDGE = pathlib.Path("knowledge")
DECISIONS = KNOWLEDGE / "decisions"
KEY_RE = re.compile(r"^([A-Za-z][\w-]*):[ \t]*(.*?)[ \t]*$", re.MULTILINE)


def frontmatter(path: pathlib.Path) -> dict[str, str] | None:
    """Return the top-level keys of a file's frontmatter, or None when it has none."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    return {key: value.strip("\"'") for key, value in KEY_RE.findall(parts[1])}


def check_attributes(path: pathlib.Path, meta: dict[str, str]) -> list[str]:
    """Return the problems with a file's x-adr-* and x-arc42-* attributes."""
    problems: list[str] = []
    concept_type = meta.get("type", "")
    registered = ATTRIBUTES.get(concept_type, {})
    for key, value in meta.items():
        owner = next((kind for prefix, kind in NAMESPACES.items() if key.startswith(prefix)), None)
        if owner is None:
            continue
        if owner != concept_type:
            problems.append(f"{path}: {key} belongs on type {owner!r}, found on {concept_type!r}")
        elif key not in registered:
            problems.append(f"{path}: {key} is not a registered attribute; add it to ATTRIBUTES and the standards file")
        elif (allowed := registered[key].values) is not None and value not in allowed:
            problems.append(f"{path}: {key} is {value!r}; expected one of {', '.join(allowed)}")
    for key, attribute in registered.items():
        if attribute.required and not meta.get(key):
            problems.append(f"{path}: {key} is required on type {concept_type!r}")
    return problems


def check_decision(path: pathlib.Path, meta: dict[str, str], index: str) -> list[str]:
    """Return the problems with a decision's OKF status, superseded_by, and index line."""
    adr_status = meta.get("x-adr-status")
    if adr_status not in OKF_STATUS:
        return []  # check_attributes has reported it.
    problems: list[str] = []
    status = meta.get("status") or None
    if status not in OKF_STATUS[adr_status]:
        allowed = OKF_STATUS[adr_status]
        wanted = " or ".join("no status line" if value is None else f"status {value}" for value in allowed)
        problems.append(f"{path}: x-adr-status {adr_status} needs {wanted}, found status {status!r}")
    if meta.get("superseded_by") and adr_status != "deprecated":
        problems.append(f"{path}: superseded_by needs x-adr-status deprecated, found {adr_status}")
    # An index entry is one list item, which may be wrapped over several lines.
    entries = [" ".join(entry.split()) for entry in re.split(r"\n(?=[*-] )", index)]
    line = next((entry for entry in entries if f"]({path.name})" in entry), None)
    if line is None:
        problems.append(f"{path}: not listed in {DECISIONS / 'index.md'}")
    elif not line.rstrip().endswith(f"**ADR status: {adr_status}.**"):
        problems.append(f"{path}: its index line must end with **ADR status: {adr_status}.**")
    return problems


def main() -> int:
    """Check every file under knowledge/, print each problem, and return 1 if there is any."""
    index = (DECISIONS / "index.md").read_text(encoding="utf-8")
    problems: list[str] = []
    for path in sorted(KNOWLEDGE.rglob("*.md")):
        meta = frontmatter(path)
        if meta is None:
            if path.parent == DECISIONS and path.name[0].isdigit():
                problems.append(f"{path}: no frontmatter")
            continue
        problems += check_attributes(path, meta)
        if meta.get("type") == "Decision":
            problems += check_decision(path, meta, index)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check that every decision record states one of the project's five statuses and that the index agrees.

The rule is in knowledge/decisions/2026-12-22-decision-status.md. Run from the repository root.
"""

import pathlib
import re
import sys

STATUSES = ("draft", "provisional", "adopted", "divesting", "deprecated")
DECISIONS = pathlib.Path("knowledge/decisions")


def field(frontmatter: str, name: str) -> str | None:
    match = re.search(rf"^{re.escape(name)}:[ \t]*(\S.*?)[ \t]*$", frontmatter, re.MULTILINE)
    return match.group(1) if match else None


def main() -> int:
    index = (DECISIONS / "index.md").read_text(encoding="utf-8")
    problems: list[str] = []
    for path in sorted(DECISIONS.glob("[0-9]*.md")):
        parts = path.read_text(encoding="utf-8").split("---", 2)
        if len(parts) < 3:
            problems.append(f"{path}: no frontmatter")
            continue
        status = field(parts[1], "status")
        if status not in STATUSES:
            problems.append(f"{path}: status is {status!r}; expected one of {', '.join(STATUSES)}")
            continue
        if field(parts[1], "superseded_by") and status != "deprecated":
            problems.append(f"{path}: superseded_by needs status deprecated, found {status}")
        line = next((entry for entry in index.splitlines() if f"]({path.name})" in entry), None)
        if line is None:
            problems.append(f"{path}: not listed in {DECISIONS / 'index.md'}")
        elif not line.rstrip().endswith(f"**Status: {status}.**"):
            problems.append(f"{path}: its index line must end with **Status: {status}.**")
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

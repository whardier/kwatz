#!/usr/bin/env python3
# ---
# name: skill-drift
# description: >
#   Checks that every reference skill has an up-to-date active skill in .claude/skills/. Compares the hash each active
#   skill recorded in its `sources` frontmatter with the hash in .reference/skills.sh/skills-lock.json, and fails when
#   a reference changed upstream since then or when a reference skill has no active skill built from it. For the
#   copied-through skills (okf-*), it also fails when the active copy differs from its reference in any way but the
#   `sources` block and the recorded patch in .claude/skill-sync/patches/.
#   Run after scripts/sync-reference-skills.sh, and at the start and end of a skill sync.
# usage: ./scripts/skill-drift.py
# exit: 0 when every reference skill has a current active skill, 1 otherwise, 2 when the lock file is missing
# requires:
#   - python3
#   - patch
# ---
"""Compare recorded source hashes of active skills with the reference lock file."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REFERENCE_PREFIX = ".reference/skills.sh/.agents/skills/"
COPIED_THROUGH = ("okf-",)
COPIED_THROUGH_PATCH = ".claude/skill-sync/patches/okf-local.patch"
NOT_FROM_REFERENCES = ("skill-sync-",)


def sources_of(skill_md: Path) -> list[dict[str, str]]:
    """Return the `sources` entries from a SKILL.md frontmatter, without needing a YAML parser."""
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return []
    entries: list[dict[str, str]] = []
    in_sources = False
    for line in match[1].splitlines():
        if re.match(r"sources:\s*$", line):
            in_sources = True
        elif in_sources and (item := re.match(r"\s+-\s+(\w+):\s*(\S+)", line)):
            entries.append({item[1]: item[2]})
        elif in_sources and entries and (field := re.match(r"\s+(\w+):\s*(\S+)", line)):
            entries[-1][field[1]] = field[2]
        elif in_sources and not line.startswith(" "):
            in_sources = False
    return entries


def patched_references(root: Path, workdir: Path) -> Path:
    """Copy the copied-through reference skills into workdir and apply the recorded patch to the copies."""
    base = workdir / "b"
    base.mkdir()
    for reference in sorted((root / REFERENCE_PREFIX).iterdir()):
        if reference.name.startswith(COPIED_THROUGH):
            shutil.copytree(reference, base / reference.name)
    patch = root / COPIED_THROUGH_PATCH
    if patch.is_file():
        result = subprocess.run(
            ["patch", "--strip=1", "--silent", "--no-backup-if-mismatch", f"--input={patch}"],
            cwd=base,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            print(
                f"skill-drift: {COPIED_THROUGH_PATCH} does not apply to the reference:\n{result.stdout}{result.stderr}",
                file=sys.stderr,
            )
            sys.exit(1)
    return base


def edits_to_copy(reference: Path, active: Path) -> list[str]:
    """Name the files of a copied-through skill that differ from its patched reference, apart from `sources`."""

    def files(base: Path) -> dict[str, bytes]:
        found = (p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        return {p.relative_to(base).as_posix(): p.read_bytes() for p in found}

    ours, theirs = files(active), files(reference)
    if "SKILL.md" in ours:
        ours["SKILL.md"] = re.sub(rb"^sources:\n(?:[ ]+.*\n)+", b"", ours["SKILL.md"], count=1, flags=re.MULTILINE)
    return sorted(name for name in ours.keys() | theirs.keys() if ours.get(name) != theirs.get(name))


def main() -> int:
    """Report each active skill's sources against the lock file, and return the exit status."""
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    lock_path = root / ".reference/skills.sh/skills-lock.json"
    if not lock_path.is_file():
        print(f"skill-drift: {lock_path} not found; run scripts/sync-reference-skills.sh", file=sys.stderr)
        return 2
    lock = json.loads(lock_path.read_text(encoding="utf-8"))["skills"]

    workdir = tempfile.TemporaryDirectory()
    patched = patched_references(root, Path(workdir.name))

    used: set[str] = set()
    stale: list[str] = []
    rows: list[str] = []
    for skill_md in sorted((root / ".claude/skills").glob("*/SKILL.md")):
        name = skill_md.parent.name
        if name.startswith(NOT_FROM_REFERENCES):
            continue
        if name.startswith(COPIED_THROUGH) and (edited := edits_to_copy(patched / name, skill_md.parent)):
            rows.append(f"{'EDITED':8} {name}: differs from its patched reference in {', '.join(edited)}")
            stale.append(name)
        # Earlier entries for a source stay as history, so only the last one says what the skill was built from.
        latest = {entry.get("path", ""): entry for entry in sources_of(skill_md)}
        for path, entry in latest.items():
            if not path.startswith(REFERENCE_PREFIX):
                rows.append(f"{'untracked':8} {name} <- {path} (not in the lock file; check git log for that path)")
                continue
            source = path.removeprefix(REFERENCE_PREFIX).strip("/")
            used.add(source)
            recorded, locked = entry.get("hash"), lock.get(source, {}).get("computedHash")
            if locked is None:
                status = "MISSING"
            elif recorded is None:
                status = "NO-HASH"
            elif recorded == locked:
                status = "current"
            else:
                status = "CHANGED"
            detail = f"used {entry.get('date', '?')}"
            if status == "CHANGED":
                detail += f", upstream now at commit {lock[source].get('commit', '?')[:12]}"
            rows.append(f"{status:8} {name} <- {source} ({detail})")
            if status != "current":
                stale.append(name)

    unused = sorted(set(lock) - used)
    print("\n".join(rows) if rows else "No active skill records a source.")
    if stale:
        print(f"\nStale ({len(set(stale))}): {', '.join(sorted(set(stale)))}", file=sys.stderr)
    if unused:
        print(f"\nNo active skill ({len(unused)}): {', '.join(unused)}", file=sys.stderr)
    if stale or unused:
        print("\nRun /skill-sync-plan, then /skill-sync-write.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

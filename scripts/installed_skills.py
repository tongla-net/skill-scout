#!/usr/bin/env python3
"""Inventory installed agent skills.

Scans skill directories, parses each SKILL.md frontmatter, and prints a
compact, deterministic list (name + one-line description). Useful for a
pre-flight skill check when the host session does not inject a skill catalog,
or when you want the full picture instead of a possibly-truncated one.

Usage:
  python installed_skills.py                 # auto-detect default skill dirs
  python installed_skills.py <dir> [dir...]  # scan explicit directories
  python installed_skills.py --md            # markdown table output

No third-party dependencies; Python 3.8+.
"""
import re
import sys
from pathlib import Path

HOME = Path.home()
DEFAULT_DIRS = [
    HOME / ".dsh" / "skills",
    HOME / ".claude" / "skills",
    HOME / ".codex" / "skills",
]
DESC_LIMIT = 160
FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def parse_frontmatter(text):
    """Extract name/description from SKILL.md frontmatter (handles folded
    scalars like `description: >-`). No YAML dependency."""
    m = FRONT.match(text)
    if not m:
        return {}
    fm, key, folding = {}, None, False
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z_-]+)\s*:\s*(.*)$", line)
        if mm:
            key = mm.group(1)
            val = mm.group(2).strip()
            if val in (">", ">-", "|", "|-"):
                fm[key], folding = "", True
            else:
                fm[key] = val.strip("\"'")
                folding = False
        elif key and folding and line[:1] in (" ", "\t"):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def collect(dirs):
    rows = []
    for d in dirs:
        if not d.is_dir():
            continue
        for child in sorted(d.iterdir()):
            if not child.is_dir():
                continue
            sm = child / "SKILL.md"
            if sm.is_file():
                fm = parse_frontmatter(sm.read_text(encoding="utf-8", errors="replace"))
                rows.append((child.name, fm.get("name") or child.name,
                             re.sub(r"\s+", " ", fm.get("description", "")).strip()))
            else:
                rows.append((child.name, child.name, "(no SKILL.md)"))
    return rows


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    argv = sys.argv[1:]
    as_md = "--md" in argv
    dirs = [Path(a) for a in argv if not a.startswith("--")] or \
           [p for p in DEFAULT_DIRS if p.is_dir()]
    rows = collect(dirs)
    if not rows:
        print("No skills found under: " + ", ".join(str(d) for d in dirs))
        return
    if as_md:
        print("| directory | name | description |")
        print("| --- | --- | --- |")
        for folder, name, desc in rows:
            print(f"| {folder} | {name} | {desc[:DESC_LIMIT]} |")
    else:
        width = max(len(r[0]) for r in rows)
        for folder, _name, desc in rows:
            print(f"{folder:<{width}}  {desc[:DESC_LIMIT] or '(no description)'}")
    print(f"\n[{len(rows)} skills scanned]")


if __name__ == "__main__":
    main()

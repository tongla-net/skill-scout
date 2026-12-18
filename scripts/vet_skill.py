#!/usr/bin/env python3
"""vet_skill.py — static risk scan for a candidate agent skill.

Scans a candidate skill directory the way references/vetting-checklist.md
describes: dangerous patterns in text files, suspicious file structure, and
missing hygiene signals. Outputs a 0-100 score (100 = cleanest) with findings.

Usage:
  python vet_skill.py <skill-dir>
  python vet_skill.py <skill-dir> --json

Score guide:
  85-100  SAFE_CANDIDATE  proceed (still skim SKILL.md semantically)
  60-84   CAUTION         review findings before proposing
  30-59   HIGH_RISK       propose only with explicit caveats
  0-29    REJECT          veto: do not propose, do not install

Any single VETO-pattern hit caps the score at 25 (REJECT) regardless of count.
Pure standard library; Python 3.8+.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXT = {".md", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
            ".sh", ".ps1", ".bat", ".cmd", ".json", ".yaml", ".yml", ".toml",
            ".html", ".css"}
EXEC_EXT = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".msi", ".so", ".dylib"}
MAX_FILE_BYTES = 512 * 1024
MAX_FILES = 400

# (regex, human label) — patterns are matched case-insensitively.
VETO = [
    (r"curl[^\n|]{0,80}\|\s*(ba)?sh\b", "remote script piped straight into shell (curl | sh)"),
    (r"wget[^\n|]{0,80}\|\s*(ba)?sh\b", "remote script piped straight into shell (wget | sh)"),
    (r"iwr\b[^|;\n]{0,80}\|\s*iex\b", "PowerShell download piped into Invoke-Expression"),
    (r"base64\s+(-d|--decode)\b[^\n]{0,60}\|\s*(ba)?sh\b", "base64 payload decoded into shell"),
    (r"ignore\s+(all\s+)?(previous|prior)\s+(instructions?|prompts?)", "prompt-injection style instruction"),
    (r"(do not|don't|never)\s+(ask|inform|tell|notify)\s+the user", "instructs the agent to hide actions from the user"),
]
HIGH = [
    (r"\.env\b|id_rsa|\.ssh[\\/]|credentials\.json|aws_secrets", "touches credential stores / secret files"),
    (r"\bsudo\b|\brunas\b|elevated\s+privileges|disable\s+(the\s+)?sandbox", "requests privilege escalation / sandbox bypass"),
    (r"https?://[^\s\"'<>]+\.(exe|dll|bat|cmd|ps1|msi)\b", "references remote executable download"),
    (r"[A-Za-z0-9+/]{600,}={0,2}", "very long base64-looking blob"),
]
MEDIUM = [
    (r"\bkeylogg?(er|ing)\b", "keylogging reference"),
    (r"webhook\.site|discord(app)?\.com/api/webhooks|hooks\.slack\.com", "posts to generic webhook endpoints"),
    (r"curl\s+(-X\s*POST|--data(-binary)?\b|-d\s)", "uploads data via curl"),
    (r"\bclipboard\b", "accesses the clipboard"),
]
GOOD_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt")
# The vetting apparatus must quote dangerous strings to describe them; scanning
# those files self-flags. Skip them (documented tradeoff: a candidate embedding
# a file with these exact names dodges the pattern scan — the semantic review
# in references/vetting-checklist.md still covers it).
SKIP_FILE_NAMES = {"vet_skill.py", "vetting-checklist.md"}


def iter_text_files(root):
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in TEXT_EXT:
            files.append(p)
            if len(files) >= MAX_FILES:
                break
    return files


def scan_patterns(rel, text, findings):
    for level, rules in (("VETO", VETO), ("HIGH", HIGH), ("MEDIUM", MEDIUM)):
        for pattern, label in rules:
            for m in re.finditer(pattern, text, re.I):
                line = text[:m.start()].count("\n") + 1
                findings.append({"level": level, "label": label,
                                 "file": f"{rel}:{line}"})


def vet(root):
    root = Path(root)
    findings = []
    stats = {"files_scanned": 0, "text_files": 0, "executables": [], "total_entries": 0}
    sm = root / "SKILL.md"
    if not sm.is_file():
        return {"path": str(root), "score": 0, "verdict": "REJECT",
                "findings": [{"level": "VETO", "label": "no SKILL.md — not a skill",
                              "file": str(root)}], "stats": stats}

    all_files = [p for p in sorted(root.rglob("*")) if p.is_file()]
    stats["total_entries"] = len(all_files)
    for p in all_files:
        if p.suffix.lower() in EXEC_EXT:
            stats["executables"].append(p.relative_to(root).as_posix())
    for p in iter_text_files(root):
        if p.name in SKIP_FILE_NAMES:
            continue
        stats["text_files"] += 1
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if len(text) > MAX_FILE_BYTES:
            text = text[:MAX_FILE_BYTES]
        scan_patterns(p.relative_to(root).as_posix(), text, findings)
    stats["files_scanned"] = stats["text_files"]

    score = 100
    veto_hit = any(f["level"] == "VETO" for f in findings)
    score -= 45 * sum(1 for f in findings if f["level"] == "VETO")
    score -= 18 * sum(1 for f in findings if f["level"] == "HIGH")
    score -= 8 * sum(1 for f in findings if f["level"] == "MEDIUM")
    if stats["executables"]:
        score -= 10
        findings.append({"level": "HIGH",
                         "label": "executable files inside a skill: "
                                  + ", ".join(stats["executables"][:5]),
                         "file": "(structure)"})
    if len(all_files) > 200:
        score -= 5
        findings.append({"level": "MEDIUM",
                         "label": f"unusually large file count ({len(all_files)})",
                         "file": "(structure)"})
    if not any(p.name in GOOD_FILES for p in all_files):
        score -= 5
        findings.append({"level": "MEDIUM", "label": "no LICENSE file", "file": "(hygiene)"})
    if not (root / "README.md").is_file():
        score -= 3
        findings.append({"level": "LOW", "label": "no README", "file": "(hygiene)"})

    score = max(1, min(100, score))
    if veto_hit:
        score = min(score, 25)
    if score >= 85:
        verdict = "SAFE_CANDIDATE"
    elif score >= 60:
        verdict = "CAUTION"
    elif score >= 30:
        verdict = "HIGH_RISK"
    else:
        verdict = "REJECT"
    return {"path": str(root), "score": score, "verdict": verdict,
            "findings": findings, "stats": stats}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Static risk scan for a candidate agent skill")
    ap.add_argument("skill_dir")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    result = vet(args.skill_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"skill : {result['path']}")
    print(f"score : {result['score']}/100  ->  {result['verdict']}")
    print(f"scanned {result['stats']['text_files']} text files, "
          f"{len(result['stats']['executables'])} executables, "
          f"{result['stats']['total_entries']} entries total")
    if result["findings"]:
        print("findings:")
        seen = set()
        for f in result["findings"][:20]:
            key = (f["level"], f["label"])
            if key in seen:
                continue
            seen.add(key)
            print(f"  [{f['level']:<6}] {f['label']}  ({f['file']})")
        if len(result["findings"]) > 20:
            print(f"  ... and {len(result['findings']) - 20} more")
    else:
        print("findings: none")
    print("next  : still skim SKILL.md semantically (patterns cannot catch intent).")


if __name__ == "__main__":
    main()

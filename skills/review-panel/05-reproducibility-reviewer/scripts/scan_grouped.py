#!/usr/bin/env python3
"""scan_grouped.py - the integrity scan's leads, grouped by idiom.

The vendored `experiment-integrity` scan reports one row per hit, which is right
for a tool and wrong for a reader: the same idiom at twelve call sites reads as
twelve problems. On a real paper the scan returned 30 leads on 18 files and 24 of
them were one idiom, a bare `except` around trace loading; on another it returned
twelve leads of which eleven were two idioms. The reading cost was the number of
hits, not the number of things to look at.

This runs the vendored scan unchanged, then groups its hits by idiom and prints
one line per idiom with the number of sites, the sites themselves and the scan's
own note. The vendored script is not edited: a local change to it is overwritten
by the next vendor sync, so the grouping lives here.

Usage
  scan_grouped.py CODE_DIR [CODE_DIR ...] [--out DIR] [--json] [--min-sites N]

`--out DIR` writes the scan's own output there, as before, and the grouping
alongside it. Exit 1 only when the scan itself cannot run.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
PANEL = HERE.parents[2]                      # skills/review-panel
SCAN = PANEL / "vendor" / "science-skill" / "skills" / "experiment-integrity" / "scripts" / "integrity_scan.py"

IDENT = re.compile(r"\b[A-Za-z_][A-Za-z_0-9]*\b")
NUMBER = re.compile(r"\b\d+(?:\.\d+)?\b")
KEYWORDS = {"if", "else", "elif", "for", "while", "in", "not", "and", "or", "return",
            "def", "class", "import", "from", "as", "with", "try", "except", "finally",
            "pass", "continue", "break", "None", "True", "False", "lambda", "yield",
            "is", "raise", "assert", "del", "global", "nonlocal", "await", "async"}


def idiom(src: str) -> str:
    """The shape of a hit with its own names removed, so the same idiom groups.

    `f[d] = f.get(d, 0) + 1` and `f[n] = f.get(n, 0) + 1` are one idiom at two
    sites; a group whose members differ only in the names they use is one thing
    to read.
    """
    text = NUMBER.sub("#", src)
    text = IDENT.sub(lambda m: m.group(0) if m.group(0) in KEYWORDS else "_", text)
    return re.sub(r"\s+", " ", text).strip()


def run_scan(paths: list[str], out: Path) -> dict:
    if not SCAN.exists():
        raise SystemExit(f"the vendored scan is missing at {SCAN}")
    out.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([sys.executable, "-I", str(SCAN), *paths, "--out", str(out)],
                          capture_output=True, text=True)
    payload = out / "integrity_scan.json"
    if proc.returncode != 0 or not payload.exists():
        raise SystemExit(f"the scan failed (exit {proc.returncode}):\n{proc.stderr.strip()[:800]}")
    return json.loads(payload.read_text(encoding="utf-8"))


def group(hits: list[dict]) -> list[dict]:
    groups: dict[tuple[str, str], dict] = {}
    for hit in hits:
        key = (hit.get("code", "?"), idiom(hit.get("src", "")))
        entry = groups.setdefault(key, {"code": key[0], "idiom": key[1],
                                        "note": hit.get("note", ""), "sites": []})
        entry["sites"].append({"file": hit.get("file", ""), "line": hit.get("line"),
                               "src": hit.get("src", "")})
    return sorted(groups.values(), key=lambda g: (-len(g["sites"]), g["code"], g["idiom"]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="code directories or files to scan")
    ap.add_argument("--out", help="write the scan and the grouping here")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-sites", type=int, default=1,
                    help="only print idioms with at least this many sites")
    args = ap.parse_args()

    out = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="integrity-"))
    data = run_scan(args.paths, out)
    hits = data.get("hits", [])
    groups = group(hits)
    files = {h.get("file", "") for h in hits}
    repeats = len(hits) - len(groups)

    if args.json:
        print(json.dumps({"leads": len(hits), "idioms": len(groups), "repeat_leads": repeats,
                          "files": len(files), "groups": groups}, indent=1))
    else:
        print(f"# Integrity scan, grouped: {', '.join(args.paths)}")
        print()
        print(f"{len(hits)} lead{'' if len(hits) == 1 else 's'} in "
              f"{len(groups)} idiom{'' if len(groups) == 1 else 's'} on "
              f"{len(files)} file{'' if len(files) == 1 else 's'}; "
              f"{repeats} lead{'' if repeats == 1 else 's'} repeat an idiom already listed.")
        print()
        print("| code | sites | idiom | note |")
        print("|---|---|---|---|")
        for g in groups:
            if len(g["sites"]) < args.min_sites:
                continue
            first = g["sites"][0]["src"].replace("|", "\\|")
            print(f"| {g['code']} | {len(g['sites'])} | `{first}` | {g['note']} |")
        print()
        for g in groups:
            if len(g["sites"]) < args.min_sites or len(g["sites"]) < 2:
                continue
            print(f"## {g['code']} at {len(g['sites'])} sites")
            for s in g["sites"]:
                print(f"- {s['file']}:{s['line']}  `{s['src']}`")
            print()
    return 0


if __name__ == "__main__":
    sys.exit(main())

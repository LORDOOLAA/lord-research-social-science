#!/usr/bin/env python3
"""pin_instruction.py - does the pack instruction actually pin every entry file?

review_pack.py takes --manuscript with nargs='*'. One flag carries every path;
a repeated flag replaces the earlier one, and PIN.json then records the last file
only, so line numbers in the reports refer to a version nothing hashed. The trap
is not in the script, it is in how the command is written down, so the check is a
check on the skill text: no code block may repeat the flag, and the text has to
tell the operator to compare the pinned count against the entry list.

Usage
  pin_instruction.py SKILL.md [SKILL.md ...] [--json]

Exit 1 on a documented command that repeats the flag, or on text that never asks
for the pinned count to be checked; 0 when the instruction is safe.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

FLAG = "--manuscript"
FENCE = re.compile(r"```(.*?)```", re.S)
CHECK_HINT = re.compile(r"manuscripts pinned|pinned count|records fewer hashes|fewer hashes", re.I)


def blocks(text: str) -> list[str]:
    return FENCE.findall(text)


def check(path: str) -> list[dict]:
    text = open(path, encoding="utf-8", errors="replace").read()
    findings = []
    for i, block in enumerate(blocks(text), start=1):
        for line in block.splitlines():
            if line.count(FLAG) > 1:
                findings.append({
                    "where": f"{path} code block {i}",
                    "text": line.strip()[:140],
                    "why": (f"the command repeats {FLAG}; with nargs='*' the second flag replaces the first "
                            f"and PIN.json records only the last file"),
                })
    if not CHECK_HINT.search(text):
        findings.append({
            "where": path,
            "text": "",
            "why": ("the text never asks the operator to compare the 'manuscripts pinned:' count with the "
                    "entry files, so a silent single-file pin passes unnoticed"),
        })
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    report = {p: check(p) for p in args.files}
    total = sum(len(v) for v in report.values())
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for path, findings in report.items():
            for f in findings:
                print(f"FINDING {f['where']}: {f['why']}")
                if f["text"]:
                    print(f"        {f['text']}")
            if not findings:
                print(f"ok      {path}: the pack instruction pins every entry file")
        print(f"{total} finding(s) in {len(report)} file(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

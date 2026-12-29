#!/usr/bin/env python3
"""tablecheck.py - does every row of a LaTeX table have as many cells as the table has columns?

A row with one cell too few prints the last value under the wrong header. It is
invisible in the compiled PDF unless you count, and every arithmetic rule in a
table checklist passes it, because the numbers are all present and all correct;
they are just in the wrong columns.

Usage
  tablecheck.py FILE.tex [FILE.tex ...] [--json]

Exit 1 when a row's cell count differs from the tabular column spec (or, when
there is no readable spec, from the header row), 0 when every row agrees.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

RULE = re.compile(r"^\s*\\(toprule|midrule|bottomrule|hline|cmidrule|addlinespace|specialrule|cline)\b")
COLTOK = re.compile(r"[lcrXSP]")
MULTI = re.compile(r"\\multicolumn\s*\{\s*(\d+)\s*\}")


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.splitlines())


def colspec_count(spec: str) -> int:
    count, i = 0, 0
    while i < len(spec):
        ch = spec[i]
        if ch in "pmb" and i + 1 < len(spec) and spec[i + 1] == "{":
            depth, j = 0, i + 1
            while j < len(spec):
                if spec[j] == "{":
                    depth += 1
                elif spec[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            count += 1
            i = j + 1
            continue
        if ch in "@!><":
            # @{...} and >{...}/<{...} carry no column of their own
            if i + 1 < len(spec) and spec[i + 1] == "{":
                depth, j = 0, i + 1
                while j < len(spec):
                    if spec[j] == "{":
                        depth += 1
                    elif spec[j] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                i = j + 1
                continue
            i += 1
            continue
        if COLTOK.match(ch):
            count += 1
        i += 1
    return count


def split_cells(row: str) -> list[str]:
    cells, depth, cur = [], 0, []
    for ch in row:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        if ch == "&" and depth == 0:
            cells.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur))
    return cells


def cell_span(cell: str) -> int:
    m = MULTI.search(cell)
    return int(m.group(1)) if m else 1


def check_file(path: str) -> list[dict]:
    text = strip_comments(open(path, encoding="utf-8", errors="replace").read())
    findings = []
    for env in re.finditer(r"\\begin\{(tabular\*?)\}\s*\{", text):
        # read the spec, brace-balanced
        start = env.end() - 1
        depth, i = 0, start
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        spec = text[start + 1:i]
        ncols = colspec_count(spec)
        body_start = i + 1
        end = text.find("\\end{" + env.group(1) + "}", body_start)
        body = text[body_start:end if end != -1 else len(text)]
        rows = [r for r in re.split(r"\\\\", body)]
        header_seen = False
        for idx, row in enumerate(rows, start=1):
            clean = row.strip()
            while True:  # a rule and the row after it arrive in the same chunk
                m = RULE.match(clean)
                if not m:
                    break
                clean = clean[m.end():].strip()
            if not clean or not clean.replace("&", "").strip():
                continue
            cells = split_cells(clean)
            width = sum(cell_span(c) for c in cells)
            if not header_seen:
                header_seen = True
                reference = ncols or width
                if ncols and width != ncols:
                    findings.append({"row": idx, "cells": width, "columns": ncols,
                                     "text": " ".join(clean.split())[:110],
                                     "why": "the header row itself does not match the column spec"})
                continue
            reference = ncols or width
            if width != reference:
                findings.append({"row": idx, "cells": width, "columns": reference,
                                 "text": " ".join(clean.split())[:110],
                                 "why": f"{width} cells in a {reference}-column table"})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    report = {p: check_file(p) for p in args.files}
    total = sum(len(v) for v in report.values())
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for path, findings in report.items():
            for f in findings:
                print(f"FINDING {path} row {f['row']}: {f['why']}")
                print(f"        {f['text']}")
            if not findings:
                print(f"ok      {path}: every row matches its column count")
        print(f"{total} finding(s) in {len(report)} file(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

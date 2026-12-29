#!/usr/bin/env python3
"""construction_trace.py - does the archive contain the construction the abstract names?

An abstract can describe a sensitivity construction in its own parameters ("a law
with b=0.50 and K=0.75 K_law still holds at all sixteen moduli") when no code path
computes that construction. The number then comes from nowhere, and no table cell
or figure contains it, so an abstract-against-tables check never sees it.

This script reads the abstract, pulls the parameter values out of any construction
it names, and looks for those values in the archive's code. A parameter with no
home in the code is a finding: either the construction was never computed, or it
was computed once by hand and the archive cannot reproduce it.

Usage
  construction_trace.py --abstract paper/main.tex --code code/ [--json]

Exit 1 when the abstract names a parameterised construction the code does not
contain, 0 when every named parameter has a home (or the abstract names none).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

SLOPE = re.compile(r"\$?\s*b\s*=\s*([0-9]*\.?[0-9]+)")
KFACTOR = re.compile(r"([0-9]*\.?[0-9]+)\s*\\?,?\s*K\s*_?\s*\{?\s*\\?rm\s+law")


def abstract_of(path: str) -> str:
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if m:
        return m.group(1)
    # markdown: the block after a line that is only 'Abstract' or '# Abstract'
    m = re.search(r"^#*\s*Abstract\s*$(.*?)(?=^#\s|\Z)", text, re.S | re.M | re.I)
    return m.group(1) if m else ""


def code_corpus(root: str) -> dict[str, str]:
    out = {}
    for dirpath, dirnames, files in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__"}]
        for fn in files:
            if fn.endswith((".py", ".R", ".jl", ".m", ".ipynb", ".sh")):
                p = os.path.join(dirpath, fn)
                try:
                    out[p] = open(p, encoding="utf-8", errors="replace").read()
                except OSError:
                    pass
    return out


def variants(value: str) -> set[str]:
    v = float(value)
    return {value, f"{v:g}", f"{v:.2f}", f"{v:.1f}", f"{v:.3f}"}


def where(value: str, corpus: dict[str, str]) -> list[str]:
    forms = variants(value)
    hits = []
    for path, text in corpus.items():
        if any(re.search(r"(?<![0-9.])" + re.escape(f) + r"(?![0-9])", text) for f in forms):
            hits.append(path)
    return hits


def check(abstract: str, corpus: dict[str, str]) -> list[dict]:
    """One construction = every parameter the abstract names in one place.

    A single constant proves nothing: 0.5 is a common number and appears in code
    that has nothing to do with this construction. The rule is co-occurrence: one
    code file has to name all of the construction's parameters. That still only
    proves the code names them, not that it computes the right quantity, and the
    report says so.
    """
    named = []
    for m in SLOPE.finditer(abstract):
        named.append(("b", m.group(1)))
    for m in KFACTOR.finditer(abstract):
        named.append(("K_law factor", m.group(1)))
    if not named:
        return []
    seen = {label: where(value, corpus) for label, value in named}
    if any(all(path in seen[label] for label, _ in named) for path in corpus):
        return []
    missing = [{"parameter": label, "value": value, "found_in": seen[label]}
               for label, value in named if not seen[label]]
    construction = ", ".join(f"{label}={value}" for label, value in named)
    detail = "; ".join(f"{label}={value} in {', '.join(seen[label]) or 'no file'}"
                       for label, value in named)
    return [{
        "parameter": "construction",
        "value": construction,
        "why": (f"the abstract names the construction {construction} but no code file contains all of it"
                f" ({detail})"),
        "missing": missing,
        "searched": sorted(corpus),
    }]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--abstract", required=True)
    ap.add_argument("--code", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    abstract = abstract_of(args.abstract)
    corpus = code_corpus(args.code)
    findings = check(abstract, corpus)
    if args.json:
        print(json.dumps({"abstract": args.abstract, "code_root": args.code,
                          "code_files": sorted(corpus), "findings": findings}, indent=1))
    else:
        if not abstract.strip():
            print(f"note    {args.abstract}: no abstract found")
        print(f"code root {args.code}: {len(corpus)} source file(s)")
        for f in findings:
            print(f"FINDING {f['parameter']}={f['value']}: {f['why']}")
        if abstract.strip() and not findings:
            print("ok      every construction named in the abstract has a home in the code")
        print(f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

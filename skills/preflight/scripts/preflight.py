#!/usr/bin/env python3
"""preflight: run every mechanical checker in this layer and print one verdict.

Usage:
  python3 preflight.py --root project/ [--data results.csv] [--artefact code/]

Exit codes: 0 pass, 1 fix, 2 block.
"""
import argparse
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYER = os.path.dirname(HERE)


def script(rel):
    return os.path.join(LAYER, rel)


CHECKERS = {
    "slop": script("01-slop-scan/scripts/slopscan.py"),
    "number": script("03-number-audit/scripts/numberaudit.py"),
    "figure": script("05-figure-check/scripts/figcheck.py"),
    "repro": script("08-repro-check/scripts/reprocheck.py"),
}
MANUAL = ["deslop (02)", "number-proof for LaTeX (04)", "chart-says-so (06)", "citation-audit (07)"]


def run(cmd):
    try:
        proc = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    if proc.returncode == 3:
        return None, (proc.stderr or "").strip()[:200]
    try:
        return json.loads(proc.stdout), None
    except ValueError:
        return None, (proc.stderr or proc.stdout or "no json output").strip()[:200]


def find_manuscripts(root, given):
    if given:
        return given
    out = []
    for pat in ("*.md", "*.tex", "*.txt", "paper/*.md", "manuscript/*.md", "sections/*.tex"):
        for p in glob.glob(os.path.join(root, pat)):
            base = os.path.basename(p).lower()
            if base.startswith("readme") or base in ("credits.md", "license.md", "changelog.md"):
                continue
            out.append(p)
    return sorted(set(out))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the verification layer over a project.")
    ap.add_argument("--root", required=True)
    ap.add_argument("--manuscript", action="append", default=[])
    ap.add_argument("--data", action="append", default=[])
    ap.add_argument("--card", action="append", default=[])
    ap.add_argument("--artefact", default=None)
    ap.add_argument("--claims", default=None)
    ap.add_argument("--skip", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    results, skipped = [], []

    manuscripts = find_manuscripts(root, args.manuscript)
    cards = args.card or sorted(glob.glob(os.path.join(root, "**", "*.card.json"), recursive=True))

    if "slop" not in skip:
        if manuscripts:
            for m in manuscripts:
                data, err = run([CHECKERS["slop"], m, "--json"])
                if err or not data:
                    skipped.append(("slop", m, err or "no output"))
                    continue
                results.append({"checker": "slop", "input": os.path.relpath(m, root), "gate": data["gate"],
                                "summary": f"{len(data['findings'])} findings, "
                                           f"{sum(1 for f in data['findings'] if f.get('in_abstract'))} in the abstract",
                                "path": m})
        else:
            skipped.append(("slop", "", "no manuscript found"))

    if "number" not in skip:
        if manuscripts and args.data:
            for m in manuscripts:
                cmd = [CHECKERS["number"], m, "--json"]
                for d in args.data:
                    cmd += ["--data", d]
                data, err = run(cmd)
                if err or not data:
                    skipped.append(("number", m, err or "no output"))
                    continue
                c = data.get("counts") or {}
                results.append({"checker": "number", "input": os.path.relpath(m, root), "gate": data["gate"],
                                "summary": f"{c.get('unmatched', 0)} unmatched, "
                                           f"{c.get('stale-abstract', 0)} stale abstract, "
                                           f"{c.get('arithmetic', 0)} arithmetic",
                                "path": m})
        elif not args.data:
            skipped.append(("number", "", "no --data given"))

    if "figure" not in skip:
        if cards:
            for c in cards:
                data, err = run([CHECKERS["figure"], c, "--json"])
                if err or not data:
                    skipped.append(("figure", c, err or "no output"))
                    continue
                holds = sum(1 for f in data["findings"] if f["severity"] == "HOLD")
                fixes = sum(1 for f in data["findings"] if f["severity"] == "FIX")
                results.append({"checker": "figure", "input": os.path.relpath(c, root), "gate": data["gate"],
                                "summary": f"{holds} hold, {fixes} fix", "path": c})
        else:
            skipped.append(("figure", "", "no *.card.json found"))

    if "repro" not in skip:
        art = args.artefact or (os.path.join(root, "artefact") if os.path.isdir(os.path.join(root, "artefact")) else None)
        if art:
            cmd = [CHECKERS["repro"], art, "--json"]
            if args.claims:
                cmd += ["--claims", args.claims]
            data, err = run(cmd)
            if err or not data:
                skipped.append(("repro", art, err or "no output"))
            else:
                fails = sum(1 for c in data["checks"] if c["severity"] == "FAIL")
                results.append({"checker": "repro", "input": os.path.relpath(art, root),
                                "gate": "PASS" if data["verdict"] == "REPRODUCIBLE" else data["verdict"],
                                "summary": f"{data['verdict'].lower()}, {fails} blocking", "path": art})
        else:
            skipped.append(("repro", "", "no artefact directory"))

    blocking = [r for r in results if r["gate"] in ("HOLD", "NOT REPRODUCIBLE")]
    fixing = [r for r in results if r["gate"] in ("FIX", "PARTIAL")]
    verdict = "BLOCK" if blocking else ("FIX" if fixing else ("PASS" if results else "NOTHING RUN"))

    if args.json:
        print(json.dumps({"root": root, "verdict": verdict, "results": results,
                          "skipped": [{"checker": s[0], "input": s[1], "reason": s[2]} for s in skipped],
                          "manual": MANUAL}, indent=2))
    else:
        print(f"{root}/")
        for r in results:
            print(f"  {r['checker']:<7} {r['input']:<28} {r['gate']:<6} {r['summary']}")
        for s in skipped:
            print(f"  {s[0]:<7} {s[1]:<28} {'SKIP':<6} {s[2]}")
        print(f"verdict: {verdict} ({len(blocking)} blocking, {len(fixing)} fix)")
        print("manual: " + ", ".join(MANUAL))
    return 0 if verdict == "PASS" else (1 if verdict == "FIX" else 2)


if __name__ == "__main__":
    sys.exit(main())

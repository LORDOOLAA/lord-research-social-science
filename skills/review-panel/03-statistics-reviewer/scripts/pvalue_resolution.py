#!/usr/bin/env python3
"""pvalue_resolution.py - is a reported p-value finer than the design can resolve?

A randomisation or permutation test over k treated units out of n has a finite
number of assignments, C(n,k). No p-value from that design can be smaller than
1/C(n,k) one-sided, or 2/C(n,k) two-sided. A paper that prints a smaller p has
either used a different test than the one described, or reported a limit that
its own design cannot reach.

Usage
  pvalue_resolution.py CLAIMS.json [--json]

CLAIMS.json
  {"design": {"units": 16, "treated": 4, "label": "modulus-clustered randomisation"},
   "claims": [{"id": "M3", "where": "section 7", "p": "<0.0001", "sided": "two-sided"}]}

Exit 1 when at least one claim is below the design's resolution, 0 otherwise.
The output is the arithmetic, so a reader can check it without trusting it.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys


def parse_p(text: str) -> float:
    m = re.search(r"([0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)", str(text))
    if not m:
        raise ValueError(f"no number in {text!r}")
    return float(m.group(1))


def attainable(units: int, treated: int) -> tuple[int, float, float]:
    assignments = math.comb(units, treated)
    return assignments, 1.0 / assignments, min(1.0, 2.0 / assignments)


def check(doc: dict) -> tuple[list[dict], dict]:
    design = doc["design"]
    n, k = int(design["units"]), int(design["treated"])
    assignments, one, two = attainable(n, k)
    findings = []
    for claim in doc.get("claims", []):
        p = parse_p(claim["p"])
        sided = claim.get("sided", "two-sided")
        floor = one if sided == "one-sided" else two
        if p < floor - 1e-12:
            findings.append({
                "id": claim.get("id", "?"),
                "where": claim.get("where", ""),
                "reported": claim["p"],
                "sided": sided,
                "attainable_floor": floor,
                "why": (f"C({n},{k}) = {assignments:,} assignments, so the smallest attainable "
                        f"{sided} p is {floor:.4g}; the reported {claim['p']} is below it"),
            })
    return findings, {"units": n, "treated": k, "assignments": assignments,
                      "floor_one_sided": one, "floor_two_sided": two,
                      "label": design.get("label", "")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("claims")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    doc = json.load(open(args.claims, encoding="utf-8"))
    findings, design = check(doc)
    if args.json:
        print(json.dumps({"design": design, "findings": findings}, indent=1))
    else:
        print(f"design: {design['label']} ({design['treated']} of {design['units']} treated)")
        print(f"  assignments C({design['units']},{design['treated']}) = {design['assignments']:,}")
        print(f"  smallest attainable p: {design['floor_one_sided']:.4g} one-sided, "
              f"{design['floor_two_sided']:.4g} two-sided")
        for f in findings:
            print(f"FINDING {f['id']} ({f['where']}): reported {f['reported']} {f['sided']}; "
                  f"{f['why']}")
        print(f"{len(findings)} finding(s) on {len(doc.get('claims', []))} claim(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

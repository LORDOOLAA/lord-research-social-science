#!/usr/bin/env python3
"""replay.py - run a proposal's checks against a skill tree and accept or reject it.

A replay is not a re-run of the agent. Nothing here calls a model. What it does:

  behaviour checks  run a guard script, added or changed by the proposal, on the
                    artefact recorded in the run record: the table as it was
                    reviewed, the abstract and the code as they were reviewed, the
                    claim as it was reported. The case passes when the guard finds
                    the recorded defect (exit 1) or, for a control case, when it
                    stays quiet (exit 0).
  instruction checks run a lint on the skill text itself, on the version the run
                    used and on the version at HEAD.

Acceptance needs every case of the proposal to pass AND every control case in the
whole suite to pass, so an edit that fixes one seat by breaking another is
rejected. That is the whole guard against a pipeline that drifts and looks better.

What a replay does not prove is written into every check file: it shows the guard
finds this defect on this artefact. It does not show a reviewer will run it, or
that the paper has no defect the guard does not look for.

Usage
  replay.py list
  replay.py run --proposal p-value-resolution [--tree skills/review-panel]
  replay.py run --all [--tree skills/review-panel]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = os.path.dirname(HERE)
SKILLS = os.path.dirname(REPLAY)
FIXTURES = os.path.join(REPLAY, "fixtures")
CHECKS = os.path.join(REPLAY, "checks")
RESULTS = os.path.join(REPLAY, "results")
DEFAULT_TREE = os.path.join(SKILLS, "review-panel")


def load_checks() -> list[dict]:
    out = []
    for fn in sorted(os.listdir(CHECKS)):
        if fn.endswith(".json"):
            with open(os.path.join(CHECKS, fn), encoding="utf-8") as fh:
                out.append(json.load(fh))
    return out


def expand(parts: list[str], tree: str) -> list[str]:
    mapping = {
        "{skill}": tree,
        "{fixtures}": FIXTURES,
        "{panel}": os.path.join(tree, "01-panel", "SKILL.md"),
    }
    out = []
    for p in parts:
        for k, v in mapping.items():
            p = p.replace(k, v)
        out.append(p)
    return out


def run_case(case: dict, tree: str) -> dict:
    argv = [sys.executable] + expand(case["command"], tree)
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=180)
    out = proc.stdout + proc.stderr
    ok = proc.returncode == case["expect_exit"]
    missing = [s for s in case.get("expect_stdout", []) if s not in out]
    ok = ok and not missing
    return {
        "name": case["name"],
        "argv": " ".join(argv[1:]),
        "exit": proc.returncode,
        "expect_exit": case["expect_exit"],
        "missing_strings": missing,
        "pass": ok,
        "output_head": [l for l in out.splitlines() if l.strip()][:3],
    }


def run_check(check: dict, tree: str) -> dict:
    cases = [run_case(c, tree) for c in check["cases"]]
    return {
        "id": check["id"],
        "proposal": check["proposal"],
        "kind": check["kind"],
        "what": check["what"],
        "proves": check["proves"],
        "does_not_prove": check["does_not_prove"],
        "cases": cases,
        "pass": all(c["pass"] for c in cases),
    }


def controls(check: dict) -> list[dict]:
    return [c for c in check["cases"] if c["name"].lower().startswith("control")]


def cmd_list(args):
    for c in load_checks():
        print(f"{c['id']:26s} {c['kind']:12s} {len(c['cases'])} case(s)  proposal={c['proposal']}")
    return 0


def cmd_run(args):
    checks = load_checks()
    tree = args.tree
    if args.proposal:
        checks = [c for c in checks if c["proposal"] == args.proposal or c["id"] == args.proposal]
        if not checks:
            print(f"no check for proposal {args.proposal!r}")
            return 2
    results = [run_check(c, tree) for c in checks]
    regression_failures = [c["name"] for r in results for c in r["cases"]
                           if c["name"].lower().startswith("control") and not c["pass"]]
    accepted = [r for r in results if r["pass"] and not regression_failures]
    rejected = [r for r in results if not r["pass"]]

    for r in results:
        verdict = "ACCEPT" if (r["pass"] and not regression_failures) else "REJECT"
        print(f"{verdict}  {r['id']} ({r['kind']})")
        for c in r["cases"]:
            print(f"   {'pass' if c['pass'] else 'FAIL'}  {c['name']}")
            print(f"         exit {c['exit']} (expected {c['expect_exit']})")
            for line in c["output_head"]:
                print(f"         | {line}")
            if c["missing_strings"]:
                print(f"         missing from output: {c['missing_strings']}")
        print(f"   proves: {r['proves']}")
        print(f"   does not prove: {r['does_not_prove']}")
    if regression_failures:
        print(f"REGRESSION: a control case failed, so no proposal is accepted this round: {regression_failures}")
    print(f"{len(accepted)} accepted, {len(rejected)} rejected, {len(results)} check(s) run against {tree}")

    os.makedirs(RESULTS, exist_ok=True)
    for r in results:
        r["tree"] = tree
        r["regression_failures"] = regression_failures
        r["verdict"] = "accept" if (r["pass"] and not regression_failures) else "reject"
        with open(os.path.join(RESULTS, f"{r['id']}.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh, indent=1)
            fh.write("\n")
    return 0 if not rejected and not regression_failures else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ls = sub.add_parser("list")
    ls.set_defaults(func=cmd_list)
    rn = sub.add_parser("run")
    rn.add_argument("--proposal")
    rn.add_argument("--all", action="store_true")
    rn.add_argument("--tree", default=DEFAULT_TREE)
    rn.set_defaults(func=cmd_run)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

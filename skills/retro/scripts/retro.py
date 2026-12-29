#!/usr/bin/env python3
"""retro.py - read the run records, cluster what went wrong, propose edits.

It reads every run record under a runs directory, groups the events by the cluster
they declare, and writes one proposal per cluster to skills/retro/proposals/.
A proposal is never applied by this script. It states the failure, the evidence
from the runs, the edit that would have prevented it, and the replay check that
has to pass before the edit counts.

A cluster is not a finding until it has a guard. The proposal says which of the
three states it is in:

  applied     the guard exists in the target skill and a replay result accepts it
  ready       the guard exists but has not been replayed
  needs-guard the requirement is written and nothing implements it yet

Usage
  retro.py [--runs-dir DIR] [--out DIR] [--min-runs N]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(HERE)
SKILLS = os.path.dirname(RETRO)
REPLAY = os.path.join(SKILLS, "replay")


def records(runs_dir: str) -> list[dict]:
    out = []
    for root, dirs, files in os.walk(runs_dir):
        dirs.sort()
        for fn in sorted(files):
            if fn == "run.json":
                with open(os.path.join(root, fn), encoding="utf-8") as fh:
                    out.append(json.load(fh))
    return out


def cluster(runs: list[dict]) -> dict:
    groups: dict[str, list[dict]] = {}
    for run in runs:
        for event in run["events"]:
            groups.setdefault(event["cluster"], []).append({"run": run, "event": event})
    return groups


def state(entry: dict) -> str:
    guard = entry.get("guard")
    if not guard:
        return "needs-guard"
    if not os.path.exists(os.path.join(SKILLS, "..", guard)):
        return "needs-guard"
    result = os.path.join(REPLAY, "results", f"{entry.get('check', '')}.json")
    if os.path.exists(result):
        with open(result, encoding="utf-8") as fh:
            if json.load(fh).get("verdict") == "accept":
                return "applied"
    return "ready"


def proposal(cid: str, entry: dict, items: list[dict]) -> dict:
    runs = sorted({i["run"]["run_id"] for i in items})
    attempts = sum(i["event"]["cost"].get("attempts", 1) for i in items)
    extra = sum(i["event"]["cost"].get("extra_calls", 0) for i in items)
    return {
        "cluster": cid,
        "title": entry["title"],
        "target": entry["target"],
        "state": state(entry),
        "runs": runs,
        "event_count": len(items),
        "attempts_in_trace": attempts,
        "extra_tool_calls": extra,
        "requirement": entry["requirement"],
        "guard": entry.get("guard"),
        "check": entry.get("check"),
        "blocked_by": entry.get("blocked_by"),
        "evidence": [
            {
                "run": i["run"]["run_id"],
                "event": i["event"]["id"],
                "kind": i["event"]["kind"],
                "skill_says": i["event"]["skill_ref"]["quote"],
                "skill_file": f"{i['event']['skill_ref']['path']}:{i['event'].get('line') or i['event']['skill_ref'].get('line', '')}",
                "what_happened": i["event"]["actual"],
                "workaround": i["event"]["workaround"],
                "replay_mode": i["event"]["replay"]["mode"],
            }
            for i in items
        ],
    }


def render_md(p: dict) -> str:
    lines = [
        f"# {p['cluster']}: {p['title']}",
        "",
        f"State: **{p['state']}**. Target: `{p['target']}`.",
        f"Seen in {len(p['runs'])} run(s): {', '.join(p['runs'])}. "
        f"{p['event_count']} event(s), {p['attempts_in_trace']} attempt(s) in the trace, "
        f"{p['extra_tool_calls']} extra tool call(s).",
        "",
        "## What the edit has to do",
        "",
        p["requirement"],
        "",
    ]
    if p["guard"]:
        lines += [f"Guard: `{p['guard']}`  ", f"Replay check: `{p['check']}`", ""]
    if p["blocked_by"]:
        lines += ["## What blocks it", "", p["blocked_by"], ""]
    lines += ["## Evidence", ""]
    for e in p["evidence"]:
        lines += [
            f"- `{e['run']}` {e['event']} ({e['kind']}), from `{e['skill_file']}`:",
            f"  skill says: {e['skill_says']!r}",
            f"  what happened: {e['what_happened']}",
            f"  workaround: {e['workaround']}",
            f"  replay mode: {e['replay_mode']}",
            "",
        ]
    lines += [
        "## Acceptance",
        "",
        "Not accepted until `skills/replay/scripts/replay.py run --proposal "
        f"{p['cluster']}` passes every case of `{p['check']}` and no control case anywhere in the suite fails.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", default=os.path.join(SKILLS, "run-record", "runs"))
    ap.add_argument("--out", default=os.path.join(RETRO, "proposals"))
    args = ap.parse_args()

    with open(os.path.join(RETRO, "clusters.json"), encoding="utf-8") as fh:
        taxonomy = json.load(fh)
    runs = records(args.runs_dir)
    groups = cluster(runs)
    os.makedirs(args.out, exist_ok=True)

    unknown = sorted(set(groups) - set(taxonomy))
    proposals = []
    for cid in sorted(groups):
        entry = taxonomy.get(cid)
        if not entry:
            print(f"warning: cluster {cid!r} has events but no entry in clusters.json")
            continue
        p = proposal(cid, entry, groups[cid])
        proposals.append(p)
        with open(os.path.join(args.out, f"{cid}.json"), "w", encoding="utf-8") as fh:
            json.dump(p, fh, indent=1)
            fh.write("\n")
        with open(os.path.join(args.out, f"{cid}.md"), "w", encoding="utf-8") as fh:
            fh.write(render_md(p))

    print(f"{len(runs)} run(s), {sum(len(r['events']) for r in runs)} event(s), "
          f"{len(groups)} cluster(s), {len(proposals)} proposal(s)")
    for p in sorted(proposals, key=lambda x: (x["state"], -x["extra_tool_calls"])):
        print(f"  {p['state']:12s} {p['cluster']:36s} runs={len(p['runs'])} "
              f"extra_calls={p['extra_tool_calls']:2d}  {p['title']}")
    if unknown:
        print(f"unclassified clusters: {unknown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

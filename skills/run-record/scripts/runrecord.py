#!/usr/bin/env python3
"""runrecord.py - write, validate and count run records.

A run record is one JSON file per run, written by the stage that ran, in the
project's working directory or in this skill's runs/ folder. No server, no
endpoint, no telemetry: a plain file that git can carry.

Subcommands
  validate FILE...            check records against schema/run-record.schema.json
  list --runs-dir DIR         one line per record
  stats --runs-dir DIR        counts by skill, outcome and failure cluster
  from-trace TRACE            observables for a record, counted from a trace file
  check-claims RUN TRACE      re-derive every event's attempt count from the trace

A trace file is the agent's own tool-call log, reduced to what is externally
visible: an ordered list of commands and their exit codes. It contains no
reasoning, because reasoning is not observable and this record does not pretend
to hold it.

Trace format (skills/run-record/runs/<run-id>/trace.json):
  {"run": "...", "started_at": "ISO", "ended_at": "ISO",
   "calls": [{"seq": 1, "at": "ISO", "command": "...", "exit": 0}, ...]}
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCHEMA = os.path.join(SKILL, "schema", "run-record.schema.json")


# --------------------------------------------------------------------------- #
# a small validator for the subset of JSON Schema this schema uses
# --------------------------------------------------------------------------- #

def _type_ok(value, want):
    return {
        "object": dict, "array": list, "string": str, "integer": int,
        "number": (int, float), "boolean": bool, "null": type(None),
    }[want] and isinstance(value, {
        "object": dict, "array": list, "string": str, "integer": int,
        "number": (int, float), "boolean": bool, "null": type(None),
    }[want]) and not (want in ("integer", "number") and isinstance(value, bool))


def validate(value, schema, path="$", errors=None):
    errors = [] if errors is None else errors
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: must be {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not one of {schema['enum']}")
    if "type" in schema and not _type_ok(value, schema["type"]):
        errors.append(f"{path}: expected {schema['type']}, got {type(value).__name__}")
        return errors
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
        if schema.get("format") == "date-time":
            try:
                dt.datetime.strptime(value.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")
            except ValueError:
                errors.append(f"{path}: not an ISO date-time: {value!r}")
    if isinstance(value, int) and "minimum" in schema and value < schema["minimum"]:
        errors.append(f"{path}: below minimum {schema['minimum']}")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required field {key!r}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: unknown field {key!r}")
        for key, sub in props.items():
            if key in value:
                validate(value[key], sub, f"{path}.{key}", errors)
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            validate(item, schema["items"], f"{path}[{i}]", errors)
    return errors


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------- #
# observables from a trace
# --------------------------------------------------------------------------- #

def norm(cmd: str) -> str:
    return re.sub(r"[0-9]+", "#", " ".join(cmd.split()))[:70]


def observables(trace: dict) -> dict:
    calls = trace.get("calls", [])
    groups = {}
    for c in calls:
        groups[norm(c.get("command", ""))] = groups.get(norm(c.get("command", "")), 0) + 1
    start = trace.get("started_at")
    end = trace.get("ended_at")
    seconds = 0
    if start and end:
        fmt = "%Y-%m-%dT%H:%M:%SZ"
        seconds = int((dt.datetime.strptime(end, fmt) - dt.datetime.strptime(start, fmt)).total_seconds())
    return {
        "tool_calls": len(calls),
        "failed_tool_calls": sum(1 for c in calls if c.get("exit") not in (0, None)),
        "distinct_commands": len(groups),
        "retry_groups": sum(1 for v in groups.values() if v > 1),
        "wall_clock_seconds": seconds,
        "derived_from": f"trace {trace.get('run', '?')}: {len(calls)} tool calls",
    }


def count_matching(trace: dict, needle: str) -> int:
    return sum(1 for c in trace.get("calls", []) if needle in c.get("command", ""))


# --------------------------------------------------------------------------- #
# commands
# --------------------------------------------------------------------------- #

def cmd_validate(args):
    schema = load(SCHEMA)
    bad = 0
    for path in args.files:
        errors = validate(load(path), schema)
        if errors:
            bad += 1
            print(f"{path}: INVALID")
            for e in errors:
                print(f"  {e}")
        else:
            print(f"{path}: valid")
    return 1 if bad else 0


def find_records(runs_dir):
    out = []
    for root, dirs, files in os.walk(runs_dir):
        dirs.sort()
        for fn in sorted(files):
            if fn == "run.json":
                out.append(os.path.join(root, fn))
    return out


def cmd_list(args):
    rows = [load(p) for p in find_records(args.runs_dir)]
    for r in rows:
        o = r["observables"]
        print(f"{r['run_id']:34s} {r['skill']['name']:38s} {r['outcome']:9s} "
              f"calls={o['tool_calls']:3d} failed={o['failed_tool_calls']:2d} events={len(r['events'])}")
    print(f"{len(rows)} records")
    return 0


def cmd_stats(args):
    rows = [load(p) for p in find_records(args.runs_dir)]
    by_skill, by_outcome, by_cluster, by_mode = {}, {}, {}, {}
    for r in rows:
        by_skill[r["skill"]["name"]] = by_skill.get(r["skill"]["name"], 0) + 1
        by_outcome[r["outcome"]] = by_outcome.get(r["outcome"], 0) + 1
        for e in r["events"]:
            by_cluster[e["cluster"]] = by_cluster.get(e["cluster"], 0) + 1
            by_mode[e["replay"]["mode"]] = by_mode.get(e["replay"]["mode"], 0) + 1
    print(json.dumps({"records": len(rows), "by_skill": by_skill, "by_outcome": by_outcome,
                      "by_cluster": by_cluster, "replay_mode": by_mode}, indent=1, sort_keys=True))
    return 0


def cmd_from_trace(args):
    print(json.dumps(observables(load(args.trace)), indent=1))
    return 0


def cmd_check_claims(args):
    run = load(args.run)
    trace = load(args.trace)
    bad = 0
    for e in run["events"]:
        match = e.get("cost", {}).get("match")
        if not match:
            continue
        got = count_matching(trace, match)
        if got != e["cost"]["attempts"]:
            bad += 1
            print(f"{e['id']} {e['cluster']}: record says attempts={e['cost']['attempts']}, "
                  f"trace has {got} calls matching {match!r}")
    print(f"{len(run['events'])} events, {bad} claims that the trace does not support")
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate")
    v.add_argument("files", nargs="+")
    v.set_defaults(func=cmd_validate)

    ls = sub.add_parser("list")
    ls.add_argument("--runs-dir", default=os.path.join(SKILL, "runs"))
    ls.set_defaults(func=cmd_list)

    st = sub.add_parser("stats")
    st.add_argument("--runs-dir", default=os.path.join(SKILL, "runs"))
    st.set_defaults(func=cmd_stats)

    ft = sub.add_parser("from-trace")
    ft.add_argument("trace")
    ft.set_defaults(func=cmd_from_trace)

    cc = sub.add_parser("check-claims")
    cc.add_argument("run")
    cc.add_argument("trace")
    cc.set_defaults(func=cmd_check_claims)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

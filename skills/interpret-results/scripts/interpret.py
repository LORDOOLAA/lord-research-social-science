#!/usr/bin/env python3
"""Turn a results table into claims with the right strength.

Input CSV needs at least: condition, seed, and the metric column.
  condition,seed,top1_accuracy
  base,0,91.2
  base,1,91.5
  ours,0,92.6

Usage:
  interpret.py --results results.csv --metric top1_accuracy --baseline base \
               [--treatment ours] [--threshold 0.5] [--direction higher_better] \
               [--out results/claims.md] [--json]

Exit codes: 0 ok, 1 the data cannot support the comparison, 2 bad usage.
"""
import argparse, csv, json, os, random, statistics, sys

BOOT = 5000
random.seed(12345)


def load(path, metric):
    rows, missing = [], 0
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            cond = (r.get("condition") or "").strip()
            if not cond:
                continue
            seed = (r.get("seed") or "").strip()
            raw = (r.get(metric) or "").strip()
            if raw == "":
                missing += 1
                rows.append({"condition": cond, "seed": seed, "value": None})
                continue
            try:
                rows.append({"condition": cond, "seed": seed, "value": float(raw)})
            except ValueError:
                print(f"non-numeric value {raw!r} for condition {cond}, treated as missing", file=sys.stderr)
                missing += 1
                rows.append({"condition": cond, "seed": seed, "value": None})
    return rows, missing


def boot_ci(vals, stat=statistics.mean, n=BOOT):
    if len(vals) < 2:
        return (float("nan"), float("nan"))
    means = []
    k = len(vals)
    for _ in range(n):
        means.append(stat([vals[random.randrange(k)] for _ in range(k)]))
    means.sort()
    lo = means[int(0.025 * n)]
    hi = means[int(0.975 * n) - 1]
    return (lo, hi)


def diff_ci(a, b, paired, n=BOOT):
    """b - a, the treatment minus the baseline."""
    if paired:
        d = [y - x for x, y in zip(a, b)]
        lo, hi = boot_ci(d)
        return statistics.mean(d), lo, hi
    point = statistics.mean(b) - statistics.mean(a)
    stats = []
    for _ in range(n):
        sa = [a[random.randrange(len(a))] for _ in range(len(a))]
        sb = [b[random.randrange(len(b))] for _ in range(len(b))]
        stats.append(statistics.mean(sb) - statistics.mean(sa))
    stats.sort()
    return point, stats[int(0.025 * n)], stats[int(0.975 * n) - 1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True)
    ap.add_argument("--metric", required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--treatment", default=None, help="default: every condition that is not the baseline")
    ap.add_argument("--threshold", type=float, default=None, help="smallest difference that would matter")
    ap.add_argument("--direction", default="higher_better", choices=["higher_better", "lower_better"])
    ap.add_argument("--out", default=None, help="write the claims ledger here")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if not os.path.exists(a.results):
        print(f"no such file: {a.results}", file=sys.stderr)
        return 2
    rows, missing = load(a.results, a.metric)
    if not rows:
        print("no rows with a condition column", file=sys.stderr)
        return 2

    conds = {}
    for r in rows:
        conds.setdefault(r["condition"], [])
        if r["value"] is not None:
            conds[r["condition"]].append(r)
    if a.baseline not in conds:
        print(f"baseline '{a.baseline}' not in the table: {', '.join(sorted(conds))}", file=sys.stderr)
        return 2

    warnings = []
    if missing:
        warnings.append(f"{missing} run(s) with no value: counted, not deleted. Say so in the paper")

    summary = {}
    for c, rs in sorted(conds.items()):
        vals = [r["value"] for r in rs]
        if len(vals) < 2:
            warnings.append(f"{c}: {len(vals)} run(s). One run is an anecdote, not a condition")
            summary[c] = {"n": len(vals), "mean": vals[0] if vals else None, "sd": None, "ci": None}
            continue
        if len(vals) < 3:
            warnings.append(f"{c}: {len(vals)} seeds. Three is the minimum for a claim about a difference")
        sd = statistics.stdev(vals)
        lo, hi = boot_ci(vals)
        summary[c] = {"n": len(vals), "mean": statistics.mean(vals), "sd": sd, "ci": [lo, hi]}

    base_rows = conds[a.baseline]
    base_vals = [r["value"] for r in base_rows]
    treatments = [a.treatment] if a.treatment else [c for c in sorted(conds) if c != a.baseline]

    comparisons = []
    for t in treatments:
        if t not in conds:
            print(f"treatment '{t}' not in the table", file=sys.stderr)
            return 2
        t_rows = conds[t]
        t_vals = [r["value"] for r in t_rows]
        if not t_vals or not base_vals:
            comparisons.append({"treatment": t, "verdict": "no data"})
            continue
        paired = (len(t_vals) == len(base_vals) and
                  [r["seed"] for r in t_rows] == [r["seed"] for r in base_rows] and
                  all(r["seed"] for r in t_rows))
        if not paired and len(t_vals) != len(base_vals):
            warnings.append(f"{t}: {len(t_vals)} runs against {len(base_vals)} for the baseline, unpaired test")
        if len(t_vals) < 2 or len(base_vals) < 2:
            comparisons.append({"treatment": t, "verdict": "underpowered", "paired": paired})
            continue
        point, lo, hi = diff_ci(base_vals, t_vals, paired)
        excludes_zero = (lo > 0) or (hi < 0)
        clears = True if a.threshold is None else (abs(point) >= a.threshold)
        if not excludes_zero:
            verdict = "not supported"
        elif not clears:
            verdict = "not supported (below threshold)"
        elif (hi - lo) > abs(point):
            verdict = "supported but wide"
        else:
            verdict = "supported"
        if a.direction == "lower_better" and point > 0 and excludes_zero:
            warnings.append(f"{t}: the metric is lower_better but this condition is higher, check the sign before writing")
        comparisons.append({"treatment": t, "baseline": a.baseline, "paired": paired,
                            "delta": point, "ci": [lo, hi], "verdict": verdict,
                            "threshold": a.threshold})

    cannot = []
    if all(summary[c]["n"] < 3 for c in summary):
        cannot.append("Fewer than three seeds per condition: no claim about a difference is safe.")
    if len(summary) < 2:
        cannot.append("Only one condition in the table.")
    for c, s in summary.items():
        if s.get("sd") and s.get("mean") is not None and s["sd"] > abs(s["mean"]) * 0.5:
            cannot.append(f"{c}: the run-to-run spread ({s['sd']:.3f}) is large next to the mean, "
                          f"so small differences are noise.")
    cannot.append("One dataset, one model family: the result is about this setting, not about the method in general.")
    if missing:
        cannot.append(f"{missing} run(s) produced no value; the conditions are compared on the runs that survived.")

    lines = [f"# Claims ledger: {a.metric}", "",
             f"Baseline: **{a.baseline}**. Threshold for a meaningful difference: "
             f"{a.threshold if a.threshold is not None else 'not set'}. Direction: {a.direction}.", "",
             "## Conditions", "", "| Condition | n | Mean | SD | 95% CI |", "|---|---|---|---|---|"]
    for c, s in summary.items():
        ci = f"[{s['ci'][0]:.3f}, {s['ci'][1]:.3f}]" if s.get("ci") else "n/a"
        sd = f"{s['sd']:.3f}" if s.get("sd") is not None else "n/a"
        mean = f"{s['mean']:.3f}" if s.get("mean") is not None else "n/a"
        lines.append(f"| {c} | {s['n']} | {mean} | {sd} | {ci} |")

    supported = [c for c in comparisons if c["verdict"].startswith("supported")]
    unsupported = [c for c in comparisons if c["verdict"].startswith("not supported")]
    weak = [c for c in comparisons if c["verdict"] == "underpowered" or c["verdict"] == "no data"]

    lines += ["", "## Supported", ""]
    if supported:
        for c in supported:
            lines.append(f"- **{c['treatment']} vs {c['baseline']}**: {c['delta']:+.3f} "
                         f"(95% CI {c['ci'][0]:+.3f} to {c['ci'][1]:+.3f}), {c['verdict']}. "
                         f"{'Paired' if c['paired'] else 'Unpaired'} by seed.")
    else:
        lines.append("- Nothing in this table clears the bar. That is the result.")
    lines += ["", "## Not supported", ""]
    lines += [f"- **{c['treatment']}**: {c.get('delta', float('nan')):+.3f} "
              f"(95% CI {c['ci'][0]:+.3f} to {c['ci'][1]:+.3f}). Report it as a null result, do not drop it."
              for c in unsupported] or ["- None: every comparison cleared the bar."]
    lines += ["", "## Cannot say", ""] + [f"- {x}" for x in cannot]
    if weak:
        lines += ["", "## Underpowered", ""] + [f"- {c['treatment']}: {c['verdict']}" for c in weak]
    if warnings:
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]

    text = "\n".join(lines) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        open(a.out, "w").write(text)
        print(f"wrote {a.out}")
    if a.json:
        print(json.dumps({"conditions": summary, "comparisons": comparisons,
                          "cannot_say": cannot, "warnings": warnings}, indent=2))
    elif not a.out:
        print(text)
    return 0 if supported or unsupported else 1


if __name__ == "__main__":
    sys.exit(main())

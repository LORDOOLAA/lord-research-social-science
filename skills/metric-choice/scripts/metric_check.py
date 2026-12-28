#!/usr/bin/env python3
"""Check a metric definition before the first run.

Usage:
  metric_check.py --init [--dir DIR]
  metric_check.py [--dir DIR] [--json]

Exit codes: 0 clean, 1 problems found, 2 bad usage.
"""
import argparse, json, os, sys

TEMPLATE = """\
# One primary. Everything else explains it, never replaces it.
metrics:
  - name: top1_accuracy
    primary: true
    definition: "top-1 accuracy on the held-out test split, best checkpoint by validation loss"
    dataset: ""
    split: test
    aggregation: ""          # macro over classes, micro over items, mean over seeds
    direction: higher_better # higher_better | lower_better
    unit: points             # points | percent | seconds | ratio
    baseline_value: null     # current best known value on this exact metric
    ceiling: null            # the practical maximum, not the theoretical one
    planned_effect: null     # the improvement the experiment is designed to detect
    class_balance: null      # minority class fraction, if classification
    blind_spot: ""           # what this metric cannot see
    gaming_risk: ""          # the specific way it gets gamed here
    guard: ""                # the rule that prevents it
    cost: ""                 # cheap | minutes | human-eval

  - name: ""
    primary: false
    definition: ""
    dataset: ""
    split: ""
    aggregation: ""
    direction: higher_better
    unit: ""
    baseline_value: null
    ceiling: null
    planned_effect: null
    class_balance: null
    blind_spot: ""
    gaming_risk: ""
    guard: ""
    cost: ""
    relation_to_primary: ""  # how this one explains the primary
"""

REQUIRED = ["name", "definition", "dataset", "split", "aggregation", "direction", "unit",
            "blind_spot", "gaming_risk", "guard", "cost"]


def check(doc):
    errors, warnings = [], []
    ms = doc.get("metrics") or []
    if not ms:
        return ["no metrics defined"], []
    prim = [m for m in ms if m.get("primary")]
    if not prim:
        errors.append("no metric marked primary")
    if len(prim) > 1:
        errors.append(f"{len(prim)} primary metrics: a result with two primaries is whichever one you like")

    for m in ms:
        name = m.get("name") or "<unnamed>"
        for f in REQUIRED:
            if m.get(f) in (None, "", []):
                errors.append(f"{name}: '{f}' is empty")
        if m.get("direction") not in ("higher_better", "lower_better"):
            errors.append(f"{name}: direction must be higher_better or lower_better")
        low = name.lower()
        if "error" in low and m.get("direction") == "higher_better":
            errors.append(f"{name}: an error metric cannot be higher_better")
        if ("accuracy" in low or "f1" in low) and m.get("direction") == "lower_better":
            errors.append(f"{name}: an accuracy metric cannot be lower_better")

        base, ceil, eff = m.get("baseline_value"), m.get("ceiling"), m.get("planned_effect")
        if base is not None and ceil is not None and eff:
            if m.get("direction") == "higher_better":
                headroom = ceil - base
            else:
                headroom = base - ceil
            if headroom <= 0:
                errors.append(f"{name}: baseline {base} is already at or past the ceiling {ceil}")
            elif eff > headroom:
                errors.append(f"{name}: planned effect {eff} does not fit in the headroom {headroom:.3f}")
            elif eff > headroom * 0.5:
                warnings.append(f"{name}: planned effect uses {eff/headroom:.0%} of the headroom, which is optimistic")
        if base is not None and ceil is None:
            warnings.append(f"{name}: no ceiling given, so headroom cannot be checked")

        bal = m.get("class_balance")
        if bal is not None and isinstance(bal, (int, float)) and bal < 0.2 and "accuracy" in low:
            warnings.append(f"{name}: accuracy with a {bal:.0%} minority class hides the minority; "
                            f"report balanced accuracy or macro F1 alongside")
        if m.get("cost") == "human-eval" and m.get("primary"):
            warnings.append(f"{name}: primary metric needs human evaluation, so the sample size is a budget question")

        if not m.get("primary"):
            if not m.get("relation_to_primary"):
                warnings.append(f"{name}: secondary metric with no relation_to_primary: say how it explains the primary")

    p = prim[0] if prim else None
    if p:
        for m in ms:
            if m is p:
                continue
            if m.get("direction") and p.get("direction") and m["direction"] != p["direction"]:
                warnings.append(f"{m.get('name')} moves opposite to the primary: say in the paper which one wins if they disagree")
    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, "metrics.yaml")
    if a.init:
        if os.path.exists(path):
            print(f"refusing to overwrite {path}", file=sys.stderr)
            return 1
        open(path, "w").write(TEMPLATE)
        print(f"wrote {path}")
        return 0
    if not os.path.exists(path):
        print(f"no metrics.yaml in {a.dir}: run with --init", file=sys.stderr)
        return 2
    try:
        import yaml
        doc = yaml.safe_load(open(path)) or {}
    except ImportError:
        print("pyyaml is required", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"metrics.yaml does not parse: {e}", file=sys.stderr)
        return 1
    errors, warnings = check(doc)
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=2))
    else:
        for e in errors:
            print(f"ERROR   {e}")
        for w in warnings:
            print(f"WARNING {w}")
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

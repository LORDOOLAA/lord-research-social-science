#!/usr/bin/env python3
"""Check a grant proposal outline for the failures that get it rejected.

Usage:
  proposal_check.py --init [--dir DIR]
  proposal_check.py [--dir DIR] [--json]

Exit codes: 0 clean, 1 problems, 2 bad usage.
"""
import argparse, datetime, json, os, sys

TEMPLATE = """\
call: ""                  # funder and scheme, exact name
deadline: ""              # YYYY-MM-DD
limits:
  pages: 0
  words: 0
  budget_total: 0         # in the funder's currency
  budget_caps: {}         # e.g. {equipment: 5000, travel: 2000}
fit: ""                   # the call's priorities, quoted, and which aim serves each
priorities: []            # the call's own words, copied
compliance:
  anonymised: false
  data_management_plan: false
  ethics_statement: false
  letters_of_support: false
  cost_share: false
aims:
  - id: A1
    title: ""
    hypothesis: ""
    approach: ""
    deliverable: ""
    risk: ""
    depends_on: []
budget:
  - line: ""
    amount: 0
    serves: []            # aim ids
objections: []            # the three questions a panel will ask
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, "proposal.yaml")
    if a.init:
        if os.path.exists(path):
            print(f"refusing to overwrite {path}", file=sys.stderr)
            return 1
        open(path, "w").write(TEMPLATE)
        print(f"wrote {path}")
        return 0
    if not os.path.exists(path):
        print(f"no proposal.yaml in {a.dir}: run with --init", file=sys.stderr)
        return 2
    try:
        import yaml
        d = yaml.safe_load(open(path)) or {}
    except ImportError:
        print("pyyaml is required", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"proposal.yaml does not parse: {e}", file=sys.stderr)
        return 1

    errors, warnings = [], []
    aims = d.get("aims") or []
    budget = d.get("budget") or []
    limits = d.get("limits") or {}
    if not aims:
        errors.append("no aims")
    for aim in aims:
        aid = aim.get("id") or "?"
        for f in ("title", "hypothesis", "approach", "deliverable", "risk"):
            if not str(aim.get(f) or "").strip():
                errors.append(f"{aid}: '{f}' is empty")
        if str(aim.get("hypothesis", "")).strip() and not any(w in str(aim["hypothesis"]).lower() for w in ("if", "then", "than", "increase", "reduce", "improve", "compare", "test")):
            warnings.append(f"{aid}: hypothesis does not read as a testable claim")
    if len(aims) > 1 and all((aim.get("depends_on") or []) and aims[0].get("id") in (aim.get("depends_on") or []) for aim in aims[1:]):
        errors.append("every aim depends on the first: that is one aim written three times")
    ids = {aim.get("id") for aim in aims}
    for b in budget:
        serves = b.get("serves") or []
        if not serves:
            errors.append(f"budget line '{b.get('line','?')}' serves no aim")
        for s in serves:
            if s not in ids:
                errors.append(f"budget line '{b.get('line','?')}' serves unknown aim {s}")
    served = {s for b in budget for s in (b.get("serves") or [])}
    for aid in ids - served:
        errors.append(f"aim {aid} has no budget line")
    total = sum(float(b.get("amount") or 0) for b in budget)
    cap = limits.get("budget_total")
    if cap and total > cap:
        errors.append(f"budget total {total} exceeds the limit {cap}")
    for cat, capv in (limits.get("budget_caps") or {}).items():
        s = sum(float(b.get("amount") or 0) for b in budget if cat.lower() in str(b.get("line", "")).lower())
        if s > capv:
            errors.append(f"{cat} spends {s}, over its cap {capv}")
    dl = None
    try:
        dl = datetime.date.fromisoformat(str(d.get("deadline") or "").strip())
    except Exception:
        errors.append("deadline is missing or not YYYY-MM-DD")
    if dl and dl < datetime.date.today():
        errors.append(f"deadline {dl} has passed")
    elif dl and (dl - datetime.date.today()).days < 14:
        warnings.append(f"{(dl - datetime.date.today()).days} days to deadline: letters of support and cost-share need longer")
    if not str(d.get("fit") or "").strip():
        errors.append("no fit paragraph")
    pri = [str(p).lower() for p in (d.get("priorities") or []) if str(p).strip()]
    if pri and d.get("fit"):
        hit = [p for p in pri if p.split()[0] in str(d["fit"]).lower()]
        if not hit:
            errors.append("the fit paragraph uses none of the call's own priority words")
        elif len(hit) < len(pri):
            warnings.append(f"fit covers {len(hit)} of {len(pri)} stated priorities")
    comp = d.get("compliance") or {}
    for k, v in comp.items():
        if v is False:
            errors.append(f"compliance item not done: {k}")
    if not d.get("objections"):
        warnings.append("no objections listed: write the three questions a panel will ask")

    lines = ["# Proposal check", "", f"Call: {d.get('call') or '(none)'}  Deadline: {d.get('deadline')}  "
             f"Aims: {len(aims)}  Budget: {total}", "", "## Problems", ""]
    lines += [f"- {e}" for e in errors] or ["- None."]
    lines += ["", "## Warnings", ""] + ([f"- {w}" for w in warnings] or ["- None."])
    text = "\n".join(lines) + "\n"
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "total": total}, indent=2))
    else:
        print(text)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

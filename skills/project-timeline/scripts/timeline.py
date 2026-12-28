#!/usr/bin/env python3
"""Schedule a research project from its tasks, with the people in it.

Usage:
  timeline.py --init [--dir DIR]
  timeline.py [--dir DIR] [--deadline YYYY-MM-DD] [--as-of YYYY-MM-DD] [--render] [--json]

Two things decide when a plan finishes: the order the tasks have to happen in, and
who is free to do them. A dependency graph on its own assumes every person can work
on every task at the same time, which is why a plan built from it finishes early.
This schedules one task at a time per owner, in the order that keeps the finish
earliest, and prints both dates so the gap is visible.

Exit codes: 0 fits the deadline, 1 overruns or the graph is broken, 2 bad usage.
"""
import argparse, datetime, json, os, sys

DAY = datetime.timedelta(days=1)

TEMPLATE = """\
# Owner is a person, not a team: two tasks with the same owner run one after the
# other, whatever the dependencies say. Leave owner empty and the task is treated
# as work nobody is booked for, which is how a plan finishes early.
start: ""            # YYYY-MM-DD, the first day you can work on this
deadline: ""         # YYYY-MM-DD, the real one
tasks:
  - id: baseline
    name: "Reproduce the strongest baseline"
    days: 10
    depends_on: []
    owner: ""
    done: false
    done_on: ""
  - id: design
    name: "Fix the design and metrics"
    days: 3
    depends_on: []
    owner: ""
    done: false
    done_on: ""
  - id: main-runs
    name: "Main experiment sweep"
    days: 12
    depends_on: [baseline, design]
    owner: ""
    done: false
    done_on: ""
  - id: figures
    name: "Figures and tables"
    days: 4
    depends_on: [main-runs]
    owner: ""
    done: false
    done_on: ""
  - id: draft
    name: "Full draft"
    days: 8
    depends_on: [figures]
    owner: ""
    done: false
    done_on: ""
  - id: advisor-read
    name: "Advisor reads the draft"
    days: 7
    depends_on: [draft]
    owner: ""
    done: false
    done_on: ""
  - id: final
    name: "Revision and submission"
    days: 5
    depends_on: [advisor-read]
    owner: ""
    done: false
    done_on: ""
"""


def parse(d):
    try:
        return datetime.date.fromisoformat(str(d).strip())
    except Exception:
        return None


def days_of(t):
    try:
        return int(t.get("days") or 0)
    except Exception:
        return 0


def deps_of(t):
    return list(t.get("depends_on") or [])


def owner_of(t):
    return str(t.get("owner") or "").strip()


def topological(by_id):
    """Order every task after the tasks it depends on. Reports cycles as errors."""
    errors, order, state = [], [], {}

    def visit(tid, stack):
        if errors:
            return False
        if state.get(tid) == "done":
            return True
        if state.get(tid) == "visiting":
            errors.append("dependency cycle: " + " -> ".join(stack + [tid]))
            return False
        state[tid] = "visiting"
        for d in deps_of(by_id[tid]):
            if d in by_id and not visit(d, stack + [tid]):
                return False
        state[tid] = "done"
        order.append(tid)
        return True

    for tid in by_id:
        visit(tid, [])
    return order, errors


def cpm(by_id, order, start):
    """Unconstrained dates: every task may start as soon as its dependencies allow.

    This is the classic critical path method, and it is the optimistic date: it
    assumes the people on the tasks are never busy with anything else.
    """
    es, ef = {}, {}
    for tid in order:
        t = by_id[tid]
        s = start
        for d in deps_of(t):
            s = max(s, ef[d])
        if t.get("done") and parse(t.get("done_on")):
            s = min(s, parse(t.get("done_on")))
            ef[tid] = parse(t.get("done_on"))
        else:
            ef[tid] = s + datetime.timedelta(days=days_of(t))
        es[tid] = s
    end = max(ef.values())
    dependents = {tid: [x for x in order if tid in deps_of(by_id[x])] for tid in order}
    ls, lf = {}, {}
    for tid in reversed(order):
        lf[tid] = min(ls[x] for x in dependents[tid]) if dependents[tid] else end
        ls[tid] = lf[tid] - datetime.timedelta(days=days_of(by_id[tid]))
    return es, ef, ls, lf, end


def earliest_free(intervals, est, days):
    """First start at or after est that leaves the owner free for `days` days."""
    s = est
    span = datetime.timedelta(days=days)
    for _ in range(len(intervals) + 1):
        moved = False
        for a, b, _tid in sorted(intervals):
            if s < b and a < s + span:
                s = b
                moved = True
        if not moved:
            break
    return s


def live_deps(tid, by_id, skip):
    """Dependencies of a task once the skipped tasks are spliced out of the graph.

    Skipping a step in the middle of a chain does not let the rest run in parallel:
    what came before the skipped task still has to come before what follows it.
    """
    out, stack = [], list(deps_of(by_id[tid]))
    while stack:
        d = stack.pop(0)
        if d in skip and d in by_id:
            stack = list(deps_of(by_id[d])) + stack
        elif d in by_id:
            out.append(d)
    return out


def schedule(by_id, order, start, ls, skip=None):
    """Serial schedule generation: one task at a time per owner, most urgent first.

    Priority is the latest start from the unconstrained pass, which is the rule the
    resource-constrained scheduling literature keeps finding at or near the best:
    the task that is already latest on its own chain goes first.
    """
    skip = skip or set()
    tasks = [tid for tid in order if tid not in skip]
    done, start_of, finish_of, waited = set(), {}, {}, {}
    intervals = {}
    while len(done) < len(tasks):
        ready = [tid for tid in tasks
                 if tid not in done and all(d in done for d in live_deps(tid, by_id, skip))]
        if not ready:
            break
        ready.sort(key=lambda tid: (ls.get(tid, start), -days_of(by_id[tid]), tid))
        tid = ready[0]
        t = by_id[tid]
        est = start
        for d in live_deps(tid, by_id, skip):
            if d in finish_of:
                est = max(est, finish_of[d])
        if t.get("done") and parse(t.get("done_on")):
            s = min(est, parse(t.get("done_on")))
            f = parse(t.get("done_on"))
        else:
            owner = owner_of(t)
            s = earliest_free(intervals.get(owner, []), est, days_of(t)) if owner else est
            f = s + datetime.timedelta(days=days_of(t))
        owner = owner_of(t)
        if owner:
            intervals.setdefault(owner, []).append((s, f, tid))
        start_of[tid], finish_of[tid] = s, f
        waited[tid] = max(0, (s - est).days)
        done.add(tid)
    finish = max(finish_of.values()) if finish_of else start
    return start_of, finish_of, waited, intervals, finish


def drivers(by_id, start_of, finish_of, intervals):
    """For each task, what actually set its start: a dependency, or its owner's queue."""
    driver = {}
    for tid in start_of:
        s = start_of[tid]
        cands = [(finish_of[d], "dependency", d) for d in deps_of(by_id[tid])
                 if d in finish_of and finish_of[d] == s]
        for a, b, other in intervals.get(owner_of(by_id[tid]), []):
            if other != tid and b == s:
                cands.append((b, "owner", other))
        if not cands:
            driver[tid] = None
            continue
        cands.sort(key=lambda c: (c[0], c[1] == "dependency"), reverse=True)
        driver[tid] = (cands[0][1], cands[0][2])
    return driver


def critical_sequence(by_id, finish_of, driver, start):
    cur = max(finish_of, key=lambda tid: (finish_of[tid], tid))
    seq = [cur]
    while driver.get(cur):
        _kind, prev = driver[cur]
        if prev in seq:
            break
        seq.append(prev)
        cur = prev
    return list(reversed(seq))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--deadline", default=None)
    ap.add_argument("--as-of", default=None, help="treat the plan as starting today at the earliest")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, "tasks.yaml")
    if a.init:
        if os.path.exists(path):
            print(f"refusing to overwrite {path}", file=sys.stderr)
            return 1
        open(path, "w").write(TEMPLATE)
        print(f"wrote {path}")
        return 0
    if not os.path.exists(path):
        print(f"no tasks.yaml in {a.dir}: run with --init", file=sys.stderr)
        return 2
    try:
        import yaml
        doc = yaml.safe_load(open(path)) or {}
    except ImportError:
        print("pyyaml is required", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"tasks.yaml does not parse: {e}", file=sys.stderr)
        return 1

    today = datetime.date.today()
    start = parse(doc.get("start")) or today
    as_of = parse(a.as_of)
    if as_of and as_of > start:
        start = as_of
    deadline = parse(a.deadline) or parse(doc.get("deadline"))
    tasks = doc.get("tasks") or []
    errors, warnings = [], []
    by_id = {}
    for t in tasks:
        tid = t.get("id")
        if not tid:
            errors.append("a task has no id")
            continue
        if tid in by_id:
            errors.append(f"duplicate task id {tid}")
        by_id[tid] = t
        if not t.get("name"):
            warnings.append(f"{tid}: no name")
        if not owner_of(t):
            warnings.append(f"{tid}: no owner, so it is scheduled as if nobody has to be free to do it")
        if not days_of(t):
            errors.append(f"{tid}: days must be a positive number")
        if t.get("done") and not parse(t.get("done_on")):
            warnings.append(f"{tid}: marked done with no done_on date, so it is scheduled as still to do")
    for t in tasks:
        for d in deps_of(t):
            if d not in by_id:
                errors.append(f"{t.get('id')}: depends on unknown task {d}")
    if errors:
        for e in errors:
            print(f"ERROR   {e}", file=sys.stderr)
        return 1
    if not by_id:
        print("no tasks in tasks.yaml", file=sys.stderr)
        return 2

    order, cycle_errors = topological(by_id)
    if cycle_errors:
        for e in cycle_errors:
            print(f"ERROR   {e}", file=sys.stderr)
        return 1

    es, ef, ls, lf, cpm_end = cpm(by_id, order, start)
    start_of, finish_of, waited, intervals, finish = schedule(by_id, order, start, ls)
    driver = drivers(by_id, start_of, finish_of, intervals)
    seq = critical_sequence(by_id, finish_of, driver, start)

    # What each task is worth cutting: reschedule the plan without it and measure
    # the finish. Only leaf tasks have a clean answer; cutting anything else means
    # cutting what depends on it too.
    dependents = {tid: [x for x in order if tid in deps_of(by_id[x])] for tid in order}
    cut = {}
    for tid in order:
        if by_id[tid].get("done"):
            continue
        _, _, _, _, without = schedule(by_id, order, start, ls, skip={tid})
        cut[tid] = (finish - without).days

    owners, unowned = {}, 0
    for tid in order:
        if by_id[tid].get("done"):
            continue
        o = owner_of(by_id[tid])
        if not o:
            unowned += days_of(by_id[tid])
            continue
        d = owners.setdefault(o, {"booked_days": 0, "tasks": 0, "first": start_of[tid], "last": finish_of[tid]})
        d["booked_days"] += days_of(by_id[tid])
        d["tasks"] += 1
        d["first"] = min(d["first"], start_of[tid])
        d["last"] = max(d["last"], finish_of[tid])

    overrun = (finish - deadline).days if deadline else None
    cpm_overrun = (cpm_end - deadline).days if deadline else None

    head = (f"Start: {start}. Finish with the owners' time: **{finish}**"
            + (f". Deadline: {deadline}, "
               + ("overrun by " + str(overrun) + " days" if overrun > 0 else "fits")
               + "." if deadline else "."))
    gap = (finish - cpm_end).days
    if gap > 0:
        head += (f"\nThe dependency graph alone finishes {cpm_end}, {gap} day(s) earlier: that date "
                 f"assumes the same person can be on more than one task at once.")

    lines = ["# Timeline", "", head, "",
             "| Task | Owner | Days | Start | Finish | Waited | On the critical sequence |",
             "|---|---|---|---|---|---|---|"]
    for tid in order:
        t = by_id[tid]
        lines.append(f"| {t.get('name', tid)} | {owner_of(t) or '—'} | {days_of(t)} | {start_of[tid]} | "
                     f"{finish_of[tid]} | {waited[tid] or ''} | {'yes' if tid in seq else ''} |")

    links = []
    for prev, cur in zip(seq, seq[1:]):
        kind, other = driver[cur]
        if other == prev and kind == "owner":
            links.append(f"{by_id[prev].get('name', prev)} -> {by_id[cur].get('name', cur)} (same person, not a dependency)")
    lines += ["", "Critical sequence: **" + " -> ".join(by_id[t].get("name", t) for t in seq) + "**"]
    if links:
        lines += ["", "Links in that chain that are one person's time rather than a dependency:"] + \
                 [f"- {x}" for x in links]

    lines += ["", "## Who sets the finish", ""]
    for o, d in sorted(owners.items(), key=lambda kv: -kv[1]["booked_days"]):
        span = (d["last"] - d["first"]).days or 1
        lines.append(f"- {o}: {d['booked_days']} day(s) booked over {span} day(s) of window, "
                     f"{d['tasks']} task(s), {d['booked_days'] / span:.0%} of it")
    if unowned:
        lines.append(f"- {unowned} day(s) of work with no owner: scheduled as if nobody has to be free "
                     f"to do it, which is the optimistic case")

    if cut:
        lines += ["", "## Cut value", "",
                  "What the finish does if a task disappears: the plan is rescheduled without it and the "
                  "two dates compared. A zero is a task you can drop for free; the largest number is the "
                  "one really holding the date. A step in the middle of a chain is removed without "
                  "letting the rest of the chain run in parallel.", "",
                  "| Task | Days the finish moves | Others depend on it |", "|---|---|---|"]
        for tid in sorted(cut, key=lambda t: (-cut[t], t)):
            waits = ", ".join(by_id[x].get("name", x) for x in dependents[tid]) or "—"
            lines.append(f"| {by_id[tid].get('name', tid)} | {cut[tid]} | {waits} |")
        free = [tid for tid in cut if cut[tid] == 0]
        if free:
            best = max(free, key=lambda tid: (not dependents[tid], days_of(by_id[tid]), tid))
            tail = f" ({days_of(by_id[best])} days of work freed"
            tail += (f"; the steps after it keep their order)." if dependents[best]
                     else ", and nothing else has to change).")
            lines += ["", f"Last thing you can cut without moving the finish: "
                          f"**{by_id[best].get('name', best)}**{tail}"]
        else:
            cheapest = min(cut, key=lambda tid: (cut[tid], tid))
            lines += ["", f"Nothing is free to cut: every task moves the finish. "
                          f"The cheapest is **{by_id[cheapest].get('name', cheapest)}** "
                          f"({cut[cheapest]} day(s))."]

    if overrun is not None and overrun > 0:
        lines += ["", "## Overrun", "",
                  f"The plan finishes {overrun} days after the deadline. Cut that many days from the "
                  f"tasks above, or move the deadline. Cutting a task on the critical sequence is the "
                  f"only cut that moves the date."]
    if warnings:
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]

    text = "\n".join(lines) + "\n"
    if a.render:
        open(os.path.join(a.dir, "timeline.md"), "w").write(text)
        print(f"wrote {os.path.join(a.dir, 'timeline.md')}")
    if a.json:
        print(json.dumps({"start": str(start), "finish": str(finish),
                          "finish_unconstrained": str(cpm_end),
                          "deadline": str(deadline) if deadline else None,
                          "overrun_days": overrun,
                          "overrun_days_unconstrained": cpm_overrun,
                          "critical_sequence": seq,
                          "cut_value": cut,
                          "owners": owners, "unowned_days": unowned,
                          "tasks": [{"id": t, "owner": owner_of(by_id[t]),
                                     "start": str(start_of[t]), "finish": str(finish_of[t]),
                                     "waited_for_owner_days": waited[t],
                                     "start_unconstrained": str(es[t])} for t in order],
                          "warnings": warnings}, indent=2, default=str))
    elif not a.render:
        print(text)
    return 1 if (overrun and overrun > 0) else 0


if __name__ == "__main__":
    sys.exit(main())

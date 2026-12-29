---
name: retro
description: Read a set of run records, cluster the failure and workaround events, and propose concrete edits to the skill files that would have prevented them. The output is a proposal with evidence and an acceptance test, never an edit. Use after a batch of runs, after a panel or pipeline round, or when a stage keeps costing more attempts than the work needs.
argument-hint: "[--runs-dir DIR] [--out DIR]"
license: MIT
---

# retro: turn run records into proposals

> Written for this repository.

```
python3 scripts/retro.py
```

Reads every `run.json` under `../run-record/runs/` (or `--runs-dir`), groups the
events by the cluster they declare, and writes one proposal per cluster to
`proposals/`, as JSON and as markdown.

A proposal is not a finding. It has three parts and it is only as good as the
weakest of them:

1. **The evidence.** Which runs hit it, what the skill said (quoted with a line
   number), what the work needed, what the agent did instead, and how many extra
   tool calls the workaround cost. All of it comes from the records.
2. **The requirement.** What the edit has to do, stated so that a reader can tell
   whether an edit meets it. Not "improve the citation seat": "the engine has to
   accept a LaTeX thebibliography, or the seat has to say how to convert one".
3. **The acceptance test.** The replay check that has to pass before the edit
   counts, and the control cases that have to keep passing.

## The three states

- `applied` - the guard is in the target skill and `../replay/results/` holds an
  accepting result for it.
- `ready` - the guard exists and has not been replayed.
- `needs-guard` - the requirement is written and nothing implements it. The
  proposal names what blocks it, in `blocked_by`. Most of these are blocked for a
  good reason: the fix belongs in another repository, or there is no fixture to
  test against yet.

`needs-guard` is the honest majority on a small dataset. Eleven clusters from two
runs produced four guards, because four failures had an artefact that could be
handed to a script and the other seven did not.

## What it does not do

- **It does not edit a skill.** Nothing in this skill writes outside
  `proposals/`. An edit is a proposal until a replay accepts it and someone
  applies it; that order is the point.
- **It does not rank by how annoying a failure felt.** The only weight it has is
  the trace: attempts, extra calls, how many runs hit it. A cluster with one event
  and no extra calls ranks last, and that is correct.
- **It cannot cluster a failure nobody wrote down.** The taxonomy in
  `clusters.json` covers the classes seen so far. An event with a cluster that is
  not in the file is reported as unclassified rather than silently grouped.

## Adding a cluster

A new failure class needs three things before it belongs in `clusters.json`: a
slug, a target skill, and a requirement specific enough to test. A cluster with no
possible acceptance test is still worth writing down - it goes in with
`"guard": null` and a `blocked_by` that says why - because the alternative is
losing the finding.

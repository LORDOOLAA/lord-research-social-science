---
name: run-record
description: Write down what one stage of one skill run actually did, in a fixed, versioned, machine-readable file. Records only what is observable from outside the agent: the tool calls, and the moments the skill's instructions did not match the work. Feeds the retro and replay skills. Use at the end of a stage that is meant to be improved, when a skill was worked around, or when a stage took more attempts than it should have.
argument-hint: "[run id] [--runs-dir DIR]"
license: MIT
---

# run-record: the observable facts of one run

> Written for this repository.

A run record answers one question: what did this stage actually do? Not what the
agent thought it was doing, and not how it felt about the work. Those are not
observable and cannot be checked, so this schema does not have fields for them.

Three things are observable, and they are the whole record:

1. **The tool calls.** An ordered list of commands and their exit codes, taken
   from the trace. `observables` counts them; nobody types those numbers by hand.
2. **The mismatch points.** The places where the skill said one thing and the work
   needed another. Each is written as: what the skill said (quoted, with a line
   number), what the work needed, what the agent did instead.
3. **The outcome.** Succeeded, partial, failed, abandoned.

Everything else a run record could contain - the plan, the reasoning, the number
of steps the agent believes it took - is out of scope on purpose. An agent cannot
introspect its own run; it can only look at its own tool calls and notice where it
stopped following the skill. A schema built on anything else records fiction.

## Writing one

```
python3 scripts/runrecord.py from-trace runs/<run-id>/trace.json     # the counts
python3 scripts/runrecord.py validate runs/<run-id>/run.json         # the schema
python3 scripts/runrecord.py check-claims runs/<run-id>/run.json \
                                    runs/<run-id>/trace.json         # the numbers
```

`check-claims` re-derives every event's attempt count from the trace. An event
whose `cost.attempts` does not match the number of trace commands matching
`cost.match` fails, so a claim that cannot be traced is caught before it reaches
the retro. Leave `cost.match` out only when the count cannot be derived from the
trace at all, and say so in the event.

The record is one JSON file per run, append-only. Do not edit an old record to
match a new view of the run: write a new record. `runs/` sits in this skill so
that the records travel with the skills they describe, and a project can keep its
own under `.research-runs/` in the working directory, which needs nothing but a
filesystem.

## The fields that carry the weight

- `events[].cluster` - a slug naming the class of failure. Two runs that hit the
  same trap use the same slug, and that is what makes the retro's count mean
  something. The taxonomy lives in `../retro/clusters.json`.
- `events[].replay.mode` - `behaviour` when a guard can be run on the recorded
  artefact, `instruction` when only the skill text can be linted, `none` when
  neither. A `none` needs a `reason` saying what would make a replay possible.
  An event marked `none` is not worthless: it is a known hole, written down.
- `known_good` - what already worked. A replay that breaks one of these is
  rejected however well it scores on the failures.

## What it does not do

- It does not judge the work. A stage can succeed and still leave four events;
  that is the normal case and the useful one.
- It does not measure time spent thinking, tokens, or cost. None of those are in
  the trace.
- It does not merge across runs. Clustering is the retro's job.

Schema: `schema/run-record.schema.json`, version 1.0.0. A field added, removed or
renamed is a new version, and old records stay valid against the version they
declare.

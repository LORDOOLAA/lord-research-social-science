---
name: project-timeline
description: "Build and track a research schedule from the tasks that actually gate each other and the people who have to do them: dependencies, one task at a time per owner, the critical sequence, the date the project really finishes, and what each task is worth cutting. Use at kickoff, when an advisor asks when the paper will be ready, or when a deadline is close and something has to be cut."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: running it
---

# Project timeline

> Original work. Not vendored. Every other skill in `skills/` is credited in `CREDITS.md`; this one is ours.

Research schedules fail by optimism about the wrong task. The critical path is almost never the experiment; it is the baseline that has to be reproduced before the experiment means anything, or the dataset that has to be licensed before anyone can run anything.

They fail a second way, and it is the one this skill is built around. A dependency graph has no people in it. Two tasks that do not depend on each other still take twice as long when the same student has to do both, and the critical path method assumes exactly that they do not: it schedules against unlimited resources. On a one-person project that assumption is most of the error, and the date it gives is a floor rather than a forecast.

## Procedure

1. **List the tasks that gate something.**

   ```bash
   python3 scripts/timeline.py --init --dir .
   ```

   Fill `tasks.yaml`. Each task needs a duration in days, an owner, and what it depends on. The owner is a person, not a team: the same name on two tasks means those two run one after the other, whatever the dependencies say. Include the non-research tasks: ethics approval, data access, the advisor's two-week read, the internal review before the deadline.

2. **Schedule it.**

   ```bash
   python3 scripts/timeline.py --dir . --deadline 2027-01-19 --render
   ```

   The script gives every task an earliest start and finish from the dependencies, then books each owner on one task at a time, most urgent first, and reports the date that produces. It writes `timeline.md`: the table, the critical sequence, who sets the finish, and what each task is worth cutting.

   Two dates come out. The dependency graph alone finishes earlier, and the gap between them is the finding: that earlier date is the one everybody quotes by accident. `examples/one-owner/` is the smallest case that shows it: three tasks, one person, and ten days between the two dates.

3. **Update it weekly, not daily.** Mark tasks `done: true` with a `done_on` date and rerun with `--as-of`. Slippage is measured against the plan, so the plan has to stay the plan: do not quietly shorten estimates to hide a slip.

4. **Cut by measured value.** For each task the script removes it, reschedules, and prints the days the finish moves. A task at 0 is free to drop. The largest number is the one holding the date. Cutting anything smaller than the overrun does not fix the overrun, which is the mistake people make when the deadline is close: they cut the easy thing instead of the thing that moves the date.

## What the script computes

- Earliest start and finish per task from the dependency graph alone, with no owner constraint. This is the optimistic date.
- The schedule with one task at a time per owner: each task starts on the first day its dependencies are done and its owner is free.
- The gap between the two dates in days, and the tasks that waited for their owner.
- The critical sequence: the chain that sets the finish, including the links that are one person's time rather than a dependency. Once resources are limited, the critical path is not a path in the dependency graph any more, and the chain that matters includes the queue.
- Per owner: days booked, the window they are booked over, and how full that window is.
- Cut value per task: the days the finish moves when the task is removed and the rest of the chain keeps its order.
- Cycles in the dependency graph, and tasks with no owner, no duration, or a duration of zero.

Slack is not reported. Under a resource constraint the slack of a task is not the number of days you can slip it, which is the trap the old output set: cut value is the number you can act on.

## Rules

- **The person is the resource.** One name, one task at a time. Two tasks for the same person are a queue, not a parallel pair, however independent they look.
- A task that nobody owns is not a task, it is a hope.
- **Never quote the unconstrained date.** It is the date the plan finishes if the same person can work on everything at once, and it is the number that turns into an apology later.
- Durations are calendar days of that person's attention, weekends included, because the person doing them works weekends in the last month whether the plan admits it or not. A task they do half-time for four weeks is 28 days, not 14.
- Put the advisor's reading time in the plan. It is always longer than you think and it always sits on the critical sequence.
- Re-plan when a task finishes early too. Slack you did not notice is slack you will not use.
- A cut smaller than the overrun is not a cut.

## What it does not model

- **Two people on one task.** Split the task, or give it to the person who will actually do it.
- **Partial attention.** Days are the calendar days that person gives the task, so a half-time commitment is written as twice the days.
- **Interleaving.** A person can switch between two tasks inside a week; the script runs them in sequence, which is the honest reading of a plan that carries no allocation in it.
- **Durations.** Each one is a single number somebody guessed. The plan is a forecast with a date on it, not a promise: re-run it weekly and let the date move.
- **Waiting that is not a task.** A vendor's two-week quote, a review that takes a month. Put it in the plan as a task with an owner, or it will not appear in the date.

## Background

The resource assumption is old and settled: the critical path method and PERT assume unlimited resources, and once resources are limited the critical path and the slack values stop meaning what they meant (Wiest, *Operations Research* 12(3), 1964, which is also where the critical sequence comes from). The rule used here, take the ready task with the latest start and place it at the earliest day its owner is free, is the serial schedule generation scheme with a latest-start priority, which comparisons of priority rules keep putting at or near the best (Kolisch 1996; the 17-rule comparison in *Sustainability* 13(17), 2021). On a plan with one or two people in it, the difference between that and the plain graph is measured in weeks.

## Handoff

The plan feeds `select-venue` (which deadline is actually reachable), `scientific-writing` (the writing block is reserved, not found), and the weekly note to your advisor (which tasks moved, and why).

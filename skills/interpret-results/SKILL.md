---
name: interpret-results
description: "Turn a results table into claims of the right size: what the numbers support, what they do not, and what the paper is allowed to say. Use after the runs are aggregated and before a single sentence of the results section is written, or when someone asks whether a difference is real."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: analysing
---

# Interpret results

> Original work. Not vendored. The rest of `skills/` is credited in `CREDITS.md`; this one is ours.

A results table is not a finding. The finding is a sentence with a strength attached, and the strength comes from the interval, the number of seeds, and how many things were compared. This skill produces that sentence and refuses the ones the data cannot carry.

## Procedure

1. **Get the runs into one table.** One row per run: `condition, seed, <metric>`. The sweep runner writes this. If a run crashed, it stays in the table with an empty metric and is counted, not deleted.

2. **Interpret.**

   ```bash
   python3 scripts/interpret.py --results results.csv --metric top1_accuracy \
       --baseline base --treatment ours --threshold 0.5
   ```

   The threshold is the smallest difference that would matter, from `metrics.yaml` (`planned_effect`). Without it the script reports the difference and refuses a verdict.

3. **Read the three lists it writes.**

   - **Supported.** The interval on the difference excludes zero and the point estimate clears the threshold.
   - **Not supported.** The interval includes zero. This is a real result: report it, do not bury it.
   - **Cannot say.** Single dataset, two seeds, a difference measured on the test split after the fact, an effect smaller than the run-to-run noise. This list goes in the limitations section.

4. **Write the sentence from the ledger, not from the mean.** "On CIFAR-10, with 5 seeds, the treatment improves top-1 by 1.2 points (95% CI 0.4 to 2.0) over the baseline" is a claim. "The treatment improves accuracy" is a wish.

5. **Check the claim against the design.** If the design said 3 seeds and the table has 3 seeds, fine. If the table has 3 seeds because the other 4 crashed, that is a different paper.

## What the script computes

- Per condition: n, mean, standard deviation, and a 95% interval on the mean (bootstrap).
- The difference against the baseline, paired by seed when both conditions share seeds, unpaired otherwise, with a 95% bootstrap interval.
- A verdict per comparison: supported, not supported, or underpowered.
- A claims ledger as Markdown, ready to paste into `results/claims.md`.
- Warnings for: fewer than 3 seeds, a standard deviation larger than the effect, a missing seed, a condition with one run, and a metric whose direction contradicts the sign of the difference.

## Rules

- The interval decides, not the mean. A difference of 1.2 with an interval from -0.3 to 2.7 is not a finding.
- Never delete a crashed run from the table. Count it, and say how many.
- Report the effect size in the metric's own units. "Statistically significant" with no number attached is not a result.
- If two conditions differ in more than one way, the difference is not attributable to either. That belongs in the cannot-say list.
- A result that contradicts the hypothesis is worth more than one that is quietly dropped. It goes in the paper.

## Handoff

`results/claims.md` is the only source the results and discussion sections may draw from. `scientific-writing` should refuse to write a sentence that is not in the ledger, and `peer-review` should check the reverse direction: every claim in the draft appears in the ledger.

---
name: metric-choice
description: "Choose the primary metric before the first run: what it measures, how it is computed, when it saturates, how it can be gamed, and what a difference on it would actually mean. Use while designing an experiment, when a reviewer asks why this metric, or when two metrics disagree and someone has to decide which one the paper reports."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: designing
---

# Metric choice

> Original work. This skill is not vendored from another repository. Everything else in `skills/` is credited in `CREDITS.md`; this one is ours.

The metric decides what the paper claims before any result exists. Picking it after the runs is how a project ends up reporting whichever number moved.

## Procedure

1. **Write the metric down.**

   ```bash
   python3 scripts/metric_check.py --init --dir .
   ```

   This writes `metrics.yaml`. One metric is `primary: true`; everything else is secondary and exists to explain the primary, not to replace it.

2. **Define it so a stranger could recompute it.** Dataset, split, aggregation across classes or items, and what counts as correct. "Accuracy" is not a definition. "Top-1 accuracy on the held-out test split, macro-averaged over 10 classes, after 200 epochs, best checkpoint by validation loss" is.

3. **Say what the metric misses.** Every metric has a blind spot, and the paper's limitations section is where it goes. Accuracy hides class imbalance. F1 hides calibration. BLEU hides factuality. Perplexity hides everything downstream. If you cannot name the blind spot, you do not understand the metric yet.

4. **Check for saturation and headroom.** A metric already at 98.2 with a ceiling of 99 cannot show a 2 point improvement. Put the current best known value in `baseline_value` and the practical ceiling in `ceiling`; the checker computes the headroom and complains when the planned effect does not fit in it.

5. **Name how it can be gamed.** Any metric that becomes a target stops measuring the thing. Write the specific failure: tuning on the test split, reporting the best of five seeds, choosing the checkpoint after seeing the test number, comparing at unequal compute. Then write the guard.

6. **Run the check.**

   ```bash
   python3 scripts/metric_check.py --dir .
   ```

## What the checker catches

- No primary metric, or more than one.
- A definition missing the dataset, the split, or the aggregation.
- No direction, or a direction that contradicts the metric's name.
- A planned effect larger than the remaining headroom.
- Accuracy chosen where the class balance is heavily skewed, with no mention of a balanced alternative.
- A metric with no stated blind spot, or no guard against the obvious way to game it.
- A secondary metric with no stated relationship to the primary, which is how contradictory numbers end up in the same table.

## Rules

- One primary metric per hypothesis. Two primaries means the result is whichever one you like.
- Report the secondary metrics whether or not they agree. A table with only the flattering metric is the first thing a referee notices.
- If the primary metric cannot be computed for a baseline you need, choose a different primary now, not after the baseline fails.
- Cost is part of the choice: a metric that needs human evaluation for every sample is a metric you can afford on 200 items, not 20,000.

## Handoff

`metrics.yaml` is read by `experimental-design` (it fixes the metric in the design), by `statistical-analysis` (it decides the test), and by `scientific-writing` (the results section reports exactly these, in this order).

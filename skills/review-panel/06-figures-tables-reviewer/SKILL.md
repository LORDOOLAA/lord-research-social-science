---
name: figures-tables-reviewer
description: Review every figure and table in a paper for whether it supports the sentence that cites it. Checks captions against what is actually plotted, axes, units, scales and truncation, what error bars and shading mean, whether points or conditions are hidden or double-plotted, whether bar charts conceal the distribution, table arithmetic and consistency, and print legibility. Use when reviewing a manuscript, when a figure is about to be published, or when a caption and a plot disagree.
argument-hint: "[manuscript or pack] [--figures 1,2,3]"
license: MIT
---

# figures-tables-reviewer: does the display support the sentence

> Written for this repository. Not vendored: no upstream commit applies to this file.


## The one test that matters

For every figure, three things have to agree: the sentence that cites it, the
caption, and what the plot actually shows. Read them in that order and ask what
a sceptical reader who looks only at the plot would conclude.

The failure this catches is the most common one in published papers: the plot is
correct, the caption is accurate, and the sentence citing it says something the
plot does not show. "Figure 3 shows that the method is more robust" over a plot
of accuracy on two datasets. "As Figure 2 makes clear, performance is stable"
over a line with three points.

Record the answer per display:

| display | cited by (sentence) | caption claims | plot shows | verdict |
|---|---|---|---|---|
| Fig 3 | §4.2 "robust across scales" | accuracy vs scale | accuracy at 2 scales | P1, overclaim |

## Captions

A caption is a claim, and it is the only part of the figure that survives being
printed small or read in a list.

- **What is plotted?** The quantity, the unit, the conditions, and the n. "Mean
  accuracy over 5 seeds" is a caption. "Results" is not.
- **What is the error bar?** SD, SEM, 95% CI, IQR, min-max, or nothing. If the
  caption does not say, that is a finding, and if the text says something
  different from the caption, that is a P0 on the display.
- **Does the bar match the numbers behind it?** A bar drawn as SEM over SD 0.10
  at n = 10 is 0.032; a 95% interval on 9 degrees of freedom is 0.072 either
  side. Both follow from the SD and n the paper reports, so both can be checked
  rather than estimated by eye: `../03-statistics-reviewer/scripts/recompute.py`
  with a `sem` or `ci` check. A bar whose length is not the one its stated
  meaning implies is a P0 on the display when the sentence citing it depends on
  the difference it draws.
- **What is the shading, the band, the dashed line?** Every visual element either
  is explained or is decoration.
- **Is the transformation stated?** Log scale, normalisation, smoothing,
  aggregation, clipping, a moving average. A smoothed curve that does not say it
  is smoothed is a misleading figure.
- **Does the caption claim a result?** "Our method outperforms the baseline"
  belongs in the text, not in a caption, and when it is in the caption it must be
  the thing the plot shows.
- **Is the caption standalone?** A reader who sees only the figure should know
  what is being compared, on what, with what uncertainty.
- **Statistical words need a test.** "Significantly less", "a clear trend",
  "outperforms", "robust across" in a caption must be backed by a test reported
  in the caption or the text. A caption that says "significantly less" over a
  scatter with no test is a P1: the figure cannot show significance, and the
  caption is asserting an analysis nobody performed.
- **The n per condition**, when n differs between conditions.

## Axes, units, scales

- **Both axes labelled, with units.** A quantity without a unit is not a
  measurement.
- **A truncated axis** on a bar chart, which exaggerates a difference. On a line
  chart, a non-zero origin can be legitimate; on a bar chart it is nearly always
  a distortion, because the bar's length is the encoded quantity.
- **A log scale that is not labelled as one**, or a log scale used where the
  claim is about absolute differences.
- **A broken axis**, which hides how large the gap is.
- **A dual y-axis**, which invites a correlation that may not exist.
- **Different scales across panels of the same figure**, so a panel looks better
  than it is. Compare the ticks across panels.
- **An axis range chosen to include or exclude a baseline.** A "flat" claim drawn
  on a range that is 1% of the data's variation.
- **Tick density and gridlines** that hide the data or imply precision the data
  do not have.

## What the marks show, and what they hide

- **Overplotting.** Ten thousand points drawn as ten thousand dots, with density
  invisible. Check for transparency, jitter, contouring, or a count.
- **Bar charts for distributions.** A bar and an error bar can hide a bimodal
  distribution, an outlier, or an n of 3. The check: is a strip, violin, or
  scatter available, and does the shape change the conclusion.
- **Smoothing without raw data**, or a fit line with no points.
- **Clipped or omitted points**, at the edges, in the tails, or the runs that
  failed. Look for a caption that says "for clarity, values above X are
  omitted".
- **Double-plotting.** The same condition drawn twice under two labels, or the
  same data in two panels counted as two pieces of evidence. Check the numbers
  against the table.
- **A reused panel.** The same plot appearing in two figures with different
  labels, or a panel from another paper.
- **Cherry-picked ranges.** A time window that starts after the transient, a
  subset of the seeds, the best of the runs.
- **Aggregation that hides a failure.** A mean over conditions where one
  condition fails completely.
- **A curve with no uncertainty**, where the text claims stability.

## Colour and print

- **Readable in greyscale** if the venue prints in greyscale, and readable for
  the common forms of colour blindness. Red-green encoding of a binary
  distinction is the usual failure.
- **A colourbar with a labelled scale**, not a rainbow.
- **Font size at print size**, not at screen size. Text below about 7pt in the
  final column width is unreadable.
- **Resolution** sufficient for print, and vector output for line art.
- **Every colour in the legend used in the plot**, and every plotted series in
  the legend.

## Tables

- **Arithmetic.** Columns that should sum to 100 that do not. A total row that
  does not equal its parts. Percentages computed from the wrong denominator.
- **n consistency.** n per row, n per column, n in the caption, n in the text.
  They should be the same number, and when they are not, the difference is
  either explained or a finding.
- **Units** in the header, once, for the whole column.
- **The symbol after a number.** "±" without a definition is not a result. Say
  what it is.
- **Bold or starred best values.** Recompute the column: the bolded value is
  sometimes not the best, and sometimes not significantly different from the
  second.
- **The denominator.** A percentage with no stated denominator, or one that
  differs between rows of the same table, cannot be checked or compared. Recompute
  the ones you can: a percentage of an implied n that does not match the column
  header is a P1. `../03-statistics-reviewer/scripts/recompute.py` does the two
  arithmetic checks a table always allows, a percentage against its counts and a
  column against the total it should sum to, and prints the working.
- **Significance markers** defined in the caption, with the test named.
- **Empty cells** that mean zero, missing, or not applicable, and are not
  distinguished.
- **Rounding** consistent within a column, and consistent with the text.
- **Rows that do not correspond to anything in the method.** A condition in a
  table that is not described anywhere.
- **The cell count.** Every row must carry as many cells as the column spec
  declares. A row one cell short prints its last value under the wrong header,
  and every arithmetic rule above still passes it because the numbers are all
  present and correct, only in the wrong columns. Run
  `scripts/tablecheck.py paper/tab/*.tex`; it counts cells against the spec and
  names the row.

## Consistency across the paper

- Figure ↔ table: the same quantity reported in both, with the same value.
- Figure ↔ abstract: the number in the abstract appears in a figure or table.
- Figure ↔ text: every figure and table cited at least once, in order, and every
  citation supported.
- Panel labels: (a), (b), (c) match the caption's order and description.
- A figure referenced before it appears, or never referenced at all.

## Findings that are P0 by default

- A caption that describes a different quantity from the one plotted.
- An error bar whose stated meaning does not match its computation, where the
  claim depends on it.
- A truncated axis on a bar chart that reverses or exaggerates the comparison
  the text makes.
- The same data double-plotted as two independent results.
- A table's bolded best value is not the best value, in the direction the text
  claims.
- A figure that shows the opposite of the sentence citing it.

## What this skill cannot catch

- **Whether the numbers are right.** You can catch a table that does not add up
  and a text number that does not match a cell; whether the analysis behind the
  cell is correct belongs to the statistics reviewer, and whether the number was
  transcribed correctly belongs to the number checker.
- **Whether the figure was generated from the data at all.** Without a generating
  script, a hand-drawn figure is indistinguishable from a plotted one; the
  reproducibility reviewer can check for the script.
- **Image manipulation.** Duplicated bands, spliced panels, and cloned regions in
  microscopy are a forensic check with its own tools, not a reading of the
  figure. Flag what looks implausible; do not accuse.
- **Whether the display is beautiful.** Legibility and honesty are the standard,
  not taste.

---
name: figure-check
description: "Check a figure and its caption for the things that are silently wrong: missing axis units, a truncated baseline on a bar chart, an unexplained error bar, a caption that claims something the plot does not show, a resolution or font size that fails in print, a colour pair that disappears in greyscale or for a colour-blind reader, and data that cannot be traced back to the table it came from. Reads PNG, JPEG, GIF and SVG plus a JSON card describing the figure. Use before submission or camera-ready."
metadata:
  origin: original
  stage: figures
  inputs: "figure image (png, jpg, gif, svg) and a JSON figure card"
  reports: "findings F01-F15 with severity and the edit; gate PASS/FIX/HOLD"
  runtime: "python3, standard library only"
---

# figure-check

A figure fails in two ways. It can be drawn wrong, and it can be described wrong. This checks both against a card that states what the figure is supposed to show.

The card is the point. Without it a checker can only look at pixels, and pixels do not know whether the y axis starts at zero because the data is a ratio or because the author wanted a bigger gap. Writing the card takes two minutes and makes every check below mechanical.

`chart-says-so` (vendored beside this) checks the words on a chart against the plotted numbers. This checks the figure as a printed object: units, scales, error bars, resolution, colour, and whether the numbers can be traced to a source table. Run both. They overlap only on the caption.

## What it checks

| Id | Check | Severity |
|---|---|---|
| F01 | Axis labels present on every axis that carries values | FIX |
| F02 | Unit stated for each value axis (or explicitly declared dimensionless) | FIX |
| F03 | Bar or column chart with a baseline above zero and no declared axis break | HOLD |
| F04 | Log scale not labelled as log | FIX |
| F05 | Two value axes on one plot | FIX |
| F06 | Error bars shown with no stated type or definition | HOLD |
| F07 | Error bars shown but n not stated | FIX |
| F08 | Replicates exist in the source data but no dispersion is shown | FIX |
| F09 | Significance claimed (p value, asterisks, "significant") with no test named | FIX |
| F10 | Resolution below 300 dpi at the placed width (below 150 is a HOLD) | FIX / HOLD |
| F11 | Font size below 7 pt in a vector figure (below 5 pt is a HOLD) | FIX / HOLD |
| F12 | Colour pair that fails under deuteranopia, protanopia or tritanopia, or in greyscale | FIX |
| F13 | Number in the caption that is not in the source data or the plotted values | HOLD |
| F14 | No source table or data file named, or a named one that is missing | FIX / HOLD |
| F15 | Caption that names the figure type instead of the finding, or is too short to carry one | FIX |

Every finding says what is wrong and what to change. None of them says "consider reviewing".

## How to run it

```bash
python3 scripts/figcheck.py --blank > figs/fig2.card.json   # start a card
python3 scripts/figcheck.py figs/fig2.card.json
python3 scripts/figcheck.py figs/fig2.card.json --json > fig2.check.json
```

Paths in the card are resolved relative to the card file, so a card can live beside the figure.

Exit codes: `0` pass, `1` findings, `2` bad card.

## The card

```json
{
  "figure": "fig2.png",
  "placed_width_in": 3.3,
  "kind": "bar",
  "axes": {"x": {"label": "Model", "unit": ""},
           "y": {"label": "Accuracy", "unit": "%"}},
  "scale": {"y_min": 40, "y_max": 100, "log_y": false, "twin_axis": false, "axis_break": false},
  "error_bars": {"type": "se", "definition": "standard error of the mean over 5 seeds", "n": 5},
  "significance": {"test": "Welch t-test", "correction": "Holm", "alpha": 0.05},
  "caption": "Figure 2. Accuracy on the shifted test set (mean, n = 5 seeds; error bars are s.e.m.).",
  "source": {"file": "results/main.csv", "x": "model", "y": "accuracy", "group": "model"},
  "palette": ["#1b6ca8", "#e07b39", "#4c9a2a"],
  "plotted": [{"label": "baseline", "y": [71.2], "err": [0.6]},
              {"label": "ours", "y": [74.1], "err": [0.4]}]
}
```

`kind` is one of `bar`, `column`, `stacked`, `line`, `scatter`, `box`, `violin`, `heatmap`, `diagram`. `placed_width_in` is the width the figure will occupy in the document (3.3 for a single column, 7.0 for a double). `error_bars.type` is one of `none`, `sd`, `se`, `sem`, `ci95`, `iqr`, `range`. `plotted` is optional; when present, every plotted value is checked against the source data.

`examples/fig2.card.json` fails on several checks and `examples/fig1.card.json` passes; `references/checklist.md` covers what the script cannot see.

## How it reports

```
figs/fig2.card.json
  HOLD F03  y axis starts at 40 on a bar chart; bar length then encodes a ratio the data does not have.
            Fix: start at zero, or switch to a dot plot, or declare axis_break with the break marked.
  FIX  F02  y axis has no unit.
            Fix: add the unit to the axis label, e.g. "Accuracy (%)".
  FIX  F12  #e07b39 and #4c9a2a are 9.4 dE apart under deuteranopia (threshold 20).
            Fix: separate them in lightness, or use a colour-blind safe palette.
  HOLD F13  caption says "5 seeds" but the source data has 3 rows for that group.
            Fix: correct the caption or the data.
gate: HOLD (2 hold, 2 fix)
```

`--json` returns `gate`, `findings[]` (`id`, `severity`, `message`, `fix`) and `notes[]` for what could not be checked.

## What the author does next

1. Every `HOLD` before the figure ships: a truncated baseline, an undefined error bar, a caption number that is not in the data. These change what the reader believes.
2. Every `FIX`: units, resolution, colour, caption wording. Mechanical.
3. Re-run after editing the figure. Re-run after editing the data too: F13 and F14 read the source file every time.
4. Look at the figure at 100% on paper or on a greyscale print preview. No script replaces that.

## What it cannot catch

- **Whether the plotted values are the right values.** It checks that they match the source table, not that the table is correct. `repro-check` covers that.
- **A misleading chart type.** A pie with twelve slices, a dual-axis trick, a 3D bar. Only the twin-axis case is mechanised.
- **Aesthetics.** Whether the figure is legible, balanced, or makes the point. That is judgement, and `chart-says-so` plus a reader do it.
- **Font size in a raster image.** Pixel dimensions do not reveal the point size of text drawn into a PNG. Export vector (SVG or PDF) if you want F11 to run.
- **Colour in a raster image.** The palette must be declared in the card. The script does not sample pixels.
- **Caption tone and accuracy of interpretation.** F13 checks numbers only. Whether the caption overclaims is a reviewer's job, and `chart-says-so` gets closer to it.

## Why the thresholds are what they are

300 dpi at placed width is the usual print requirement for raster figures; 150 dpi is the point at which a figure is visibly soft. 7 pt is the smallest type most journals accept in a figure. 20 dE is comfortably above the just-noticeable difference for colour-blind readers; the simulation uses the Machado (2009) matrices for deuteranopia, protanopia and tritanopia. Change any of them with `--min-dpi`, `--min-font-pt`, `--min-delta-e` if the venue says otherwise.

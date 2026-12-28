# The checks a script cannot do

`figcheck.py` covers what can be read from a file and a card. These are the rest, and they take about a minute per figure. Do them at 100% zoom, on paper or in a greyscale preview.

## Read the figure without the caption

Cover the caption. Say out loud what the figure shows and what the reader is meant to conclude. If the two differ, the figure is doing something the caption is not admitting.

## Axes

- Does the axis start where the data starts, or where zero is? For bars and areas, zero is not optional.
- Are the tick intervals even? A missing interval in the middle is a broken axis with no break mark.
- Is the scale linear on both axes, and if one is log, is it obvious from the ticks (1, 10, 100) rather than only from the caption?
- Are the axis labels the quantity and the unit, in the same order and the same wording as the table column they come from?

## Marks

- Can you tell which series is which without the legend? Direct labels beat a legend, and a legend inside the plot beats one outside it.
- Do overlapping points occlude each other so the count is wrong? Jitter, alpha, or a different mark.
- If there are error bars: can you see which direction they run, whether they are symmetric, and what they are? A bar with no explanation is a number the reader will guess at.

## Colour and print

- Print in greyscale. Every series should still be separable.
- Look at the figure through a colour-blind simulator if you have one. `figcheck.py` does this for a declared palette, but only for a declared palette.
- Are two colours used for something that is not a category, such as a gradient or a highlight? That is usually a mistake.

## Caption

- Does the caption state what is plotted, on what data, with what dispersion, and over how many runs?
- Does every number in the caption appear in the figure or the table?
- Does the caption claim a comparison the figure does not make? "Outperforms" needs both series visible on the same axis.
- Is the figure referred to in the text with a sentence that says what it shows, rather than "see Figure 3"?

## The one question

Would a reader who disagrees with your conclusion find anything in this figure to argue with? If not, the figure is decoration. If yes, the figure is evidence, and the caption should point at the thing they would argue with.

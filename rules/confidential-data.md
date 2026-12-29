<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/confidential-data.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# Confidential data

Rules for work that touches restricted-access data: administrative records, licensed
microdata, clinical records, anything covered by a data use agreement or an ethics approval
that limits disclosure.

## What counts as restricted

Data is restricted if any of these is true: it is covered by a data use agreement, it
identifies individuals directly or by combination, it comes from a register or an
administrative source with terms attached, or the ethics approval says so. If you are not
sure, treat it as restricted until the approval says otherwise.

## What may never leave the secure environment

- Row-level records, extracts, or samples, including "small" ones.
- Cells with counts below the source's minimum (usually 10, sometimes higher): suppress
  them, do not round them to zero.
- Statistics that are functions of a handful of records: maxima, minima, percentiles of
  small groups, exact means of a cell below the threshold.
- Free-text fields, identifiers, dates of birth, and any combination of quasi-identifiers
  that reconstructs an individual.
- Screenshots of the data, including of a terminal or an editor.

## What may leave

- Aggregated statistics that clear the source's thresholds, with the threshold and the
  suppression rule stated next to them.
- Published or pilot moments, cited to their source, instead of moments computed on the
  restricted data. A preregistration written outside the secure environment cites the
  literature, not the microdata.
- Code, provided it contains no data values and no paths that name a restricted file.

## Preregistrations and external documents

A preregistration is usually uploaded to a public registry before the data are analysed.
Anything in it is public. Do not put baseline means, standard deviations, intra-class
correlations, or cell sizes from restricted data into it. Cite the published source for the
moments you plan around, and say that the final analysis will re-estimate them.

## Reporting

Every table produced from restricted data carries: the source, the suppression rule applied,
and the name of the reviewer who cleared it. A number that has not cleared disclosure review
is left blank in a draft, with a note saying so, rather than filled with a provisional value
that later has to be chased down.

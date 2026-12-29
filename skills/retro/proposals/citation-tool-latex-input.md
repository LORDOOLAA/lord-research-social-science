# citation-tool-latex-input: The citation engine cannot read a LaTeX thebibliography

State: **needs-guard**. Target: `skills/citation-audit`.
Seen in 1 run(s): 2026-12-28-composite-panel. 1 event(s), 4 attempt(s) in the trace, 4 extra tool call(s).

## What the edit has to do

cv.py extract should accept .tex and pull the thebibliography block, or the citation seat should say how to convert one before it runs.

## What blocks it

cv.py belongs to skills/citation-audit; the fix and its fixture belong in that skill, not in the panel.

## Evidence

- `2026-12-28-composite-panel` E5 (tool_failure), from `skills/review-panel/07-citation-reviewer/SKILL.md:20`:
  skill says: 'python3 -I ../../citation-audit/scripts/cv.py extract refs.bib --out work/refs.json'
  what happened: cv.py extract accepts .txt/.md/.docx/.pdf/.bib/.ris/.json and refuses a LaTeX thebibliography. The manuscript's bibliography is a thebibliography block, so the documented command cannot run on the paper as it is.
  workaround: Converted the bibliography to text by hand, ran extract on that, then did the level-1 check with the arXiv API and the level-2 check by opening the load-bearing sources.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal citation-tool-latex-input` passes every case of `None` and no control case anywhere in the suite fails.

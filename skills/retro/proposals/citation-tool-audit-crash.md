# citation-tool-audit-crash: cv.py audit --sources arxiv crashes with a KeyError

State: **needs-guard**. Target: `skills/citation-audit`.
Seen in 1 run(s): 2026-12-28-threshold-panel. 1 event(s), 6 attempt(s) in the trace, 5 extra tool call(s).

## What the edit has to do

Fix the source list in cvp/verify.py and add a test that runs each source name through it.

## What blocks it

Same as above, plus a recorded response cache: the audit needs the network.

## Evidence

- `2026-12-28-threshold-panel` E4 (tool_failure), from `skills/review-panel/07-citation-reviewer/SKILL.md:23`:
  skill says: 'python3 -I ../../citation-audit/scripts/cv.py audit refs.bib \\'
  what happened: cv.py audit --sources arxiv crashes with KeyError 'arxiv' at cvp/verify.py:357, and crossref+openalex did not finish four references in 100 seconds. The seat's own command cannot complete on a paper with a normal bibliography.
  workaround: Fell back to lit_graph resolve plus manual reading of the sources, and recorded the citation seat as partially checked.
  replay mode: none

## Acceptance

Not accepted until `skills/replay/scripts/replay.py run --proposal citation-tool-audit-crash` passes every case of `None` and no control case anywhere in the suite fails.

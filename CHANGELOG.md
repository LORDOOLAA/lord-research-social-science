# Changelog

## v1.0.9 - 2027-01-01

Core `6e1e0f2` carried down from the shared pipeline: a link that does not resolve is now an error, the exceptions file is the documented way to say why one is deliberate, and the reproducibility seat groups its integrity leads by idiom.

- `scripts/check_repo.py`: an unresolvable relative link is reported as an error rather than a warning, unless `link-exceptions.txt` carries an entry for it. The file's own header now says why: a vendored file may legitimately point above the repository root, because upstream keeps it one directory deeper, and rewriting that vendored file to make a check pass would end the byte-identity claim its `ORIGIN.md` makes. An exception with a reason is the intended answer; a rewritten vendored file is a quiet fork.
- `link-exceptions.txt`: two entries added for exactly that case, `audit-reproducibility` and `interview-me` pointing three levels up at `templates/`, with the upstream, the commit and the reason on the line.
- `skills/review-panel/05-reproducibility-reviewer`: `scripts/scan_grouped.py` groups the integrity scan's leads by idiom, so a repeated pattern is one finding rather than forty. The seat's `SKILL.md` says when to use it. `skills/replay` gains the fixtures and results behind it, and `skills/retro/proposals/integrity-scan-no-dedupe` is updated from a proposal to a guarded fix.
- The core also gained `.github/workflows/checks.yml`, which runs the structural checks on every push and pull request. It is not carried here: this repository's own workflow files are left alone.

## v1.0.8 - 2026-12-31

Core `c48a990` carried down from the shared pipeline: the statistics and figures seats recompute the arithmetic instead of asserting it.

- `skills/review-panel/03-statistics-reviewer/scripts/recompute.py`: does the arithmetic a paper asks a reader to trust. Given the numbers a paper reports, it computes what they imply, prints the arithmetic, and exits 1 when a reported value does not follow from the values it was derived from. It covers a p value from a test statistic and its degrees of freedom, a percentage from a count and a total, a sign test, a standard error from an SD and an n, a confidence-interval half-width, the degrees of freedom a design implies, and whether a set of parts adds up to the stated total. A reported value may be a number or an inequality such as "<0.001", and an inequality passes only when the computed value satisfies it.
- `skills/review-panel/03-statistics-reviewer/SKILL.md` and `skills/review-panel/06-figures-tables-reviewer/SKILL.md`: both seats now say to run the recomputation and report the arithmetic beside the paper's number, rather than asserting that a figure or a table is consistent. The panel README said this was missing; this is the seat that had something to execute.
- `recompute.py --self-test` covers the distributions and each check kind, and a failing fixture exits 1.

## v1.0.7 - 2026-12-30

Core `74c0a24` carried down from the shared pipeline: the review panel's README now says where its findings actually come from.

- `skills/review-panel/README.md`: a new section, "Where the findings actually come from". Two runs on the same results paper and the two documented-problem papers in `validation/` put a pattern on the record: the seats that found things were the ones whose checklist ends in a number recomputed, a record opened or a file run. The statistics and figures seats found nothing by reading; six of the eight known-wrong numbers came from reviewers who left the seat, wrote a few lines against the artefact and compared what came out with what the text said. The novelty seat cannot open the candidates it names, so its verdict is "not found within these queries"; the writing seat returns the same three findings on any manuscript.
- The section also says what follows from it and is not yet in the seats: a stated computation from the paper, run against the artefact, with the paper's number printed beside the computed one. Until that exists, an honest report says which numbers were recomputed and which were only read.
- Nothing else changed. No skill, script, `skills.json` entry or checker behaviour.

## v1.0.6 - 2026-12-29

Core `c739830` carried down from the shared pipeline: the LaTeX bibliography conversion keeps the fields a citation audit actually checks.

- `skills/review-panel/07-citation-reviewer/scripts/tex_bib.py`: volume, number and pages are read from a reference whether or not the journal name is emphasised. Before this, a plain-text journal reference came out `@misc` with no venue, so the audit had no journal to compare against; a conference reference came out the same way. A plain-text name now becomes the journal only when a volume or a page range proves it is one, and stays `@misc` with a "no venue" line in the summary when it does not, because a name on its own could be a publisher or a series. A conference paper with a page range becomes `@inproceedings` with its booktitle and pages. DOI, URL and arXiv strings are stripped before the venue name is taken, so they no longer end up inside the journal field.
- `skills/review-panel/07-citation-reviewer/SKILL.md`: says what the conversion keeps, and that "no venue" in the summary is a finding to look at rather than a gap.
- `tex_bib.py --self-test`: nine cases where it had five, four of them at the entry level, covering a plain journal reference, an emphasised one, a conference reference, and a book that must stay `@misc`.
- `skills.json` and `README.md`: the core commit pin, and nothing else.

## v1.0.5 - 2026-12-29

Core `6bd840f` carried down from the shared pipeline: the citation seat can now read a LaTeX bibliography, and it audits in batches that finish instead of one run that hangs.

- `skills/review-panel/07-citation-reviewer/scripts/tex_bib.py`: turns a LaTeX `thebibliography` block into a `.bib` the citation engine can read. Handed a `.tex` directly the engine does not fail, it reads the whole document as one reference list and returns the preamble as author names. `--check` compares the keys cited in the `.tex` against the keys in the `.bib`, so a key that never made it across is a finding rather than a silent gap.
- `skills/review-panel/07-citation-reviewer/SKILL.md`: "A LaTeX paper first", which says to convert before auditing, and "Audit in batches, and say what you did not reach". The engine has no per-reference timeout, so a long list hangs: the same references in batches of about five came back in seconds where the whole list never finished. Each batch gets a wall-clock timeout, the reports that came back are kept, the batches that did not are recorded, and a partial audit is reported as a partial audit.
- `tex_bib.py` also stops corrupting multi-author entries: "Doe, A. and Roe, R." came out as `author = {Doe, A. and and Roe, R.}`, because the name splitter took everything before the comma as a surname and so read the word "and" as part of the second one. The separator is now stripped before the names are rejoined, and `--self-test` runs the parser over the five shapes it actually meets.
- `skills.json` and `README.md`: the core commit pin, and nothing else.

## v1.0.4 - 2026-12-29

Core `__CORE__` carried down from the shared pipeline: the entry interview now asks which citation style the target requires, and the citation reviewer checks the form against it instead of checking only that a source exists.

- `skills/capability-profile`: `frame: citation_style` records the style the work has to be in, and the entry interview asks for it. The answer is `venue` or `venue:NAME` where the venue has its own style and that overrides any general choice, `apa7`, `mla9`, `chicago-author-date`, `chicago-notes`, `ieee`, `vancouver`, or `bst:PATH` for a LaTeX style file. `unset` is a real answer when no venue is chosen yet: `--check` reports it as a warning and `--plan` blocks a plan at the writing or submission stage while it is still unset, because a reference list cannot be checked against a style nobody picked. `plan.yaml` gained an optional `stage:` so the check knows where the project is. `profile.py --self-test` runs 20 cases over the rules, including the difference between a blank style and an unset one.
- `skills/review-panel/07-citation-reviewer`: a new section, "The form the target requires". It reads the style and checks the reference list order, the in-text form, the punctuation of the scheme and the abbreviations against it, names the document and section it checked a venue's own style against, and when the style is unset reports that and checks only that every claim has a source and every source has a claim. Style findings are P2, P1 where the venue desk-rejects on format.
- `skills.json`: `capability-profile` hands and `07-citation-reviewer` what and cannot now name the citation style. No stage, input or table position changed.
- `README.md`: the core commit pin, and nothing else.

## v1.0.3 - 2026-12-29

Core `b6f4a14` carried down from the shared pipeline: a checker that reads links the way a reader does, the six house rules the skills cite, two templates, four more skills, and one exceptions file that says what will never resolve and why.

- `scripts/check_repo.py`: a link is now flagged only when the text looks like a path, so prose and code fragments stop counting as defects. A relative link that escapes the repository root resolves against the root, which is where the file the author meant lives here. The checker reads `link-exceptions.txt` and reports those separately, so its last line reads "N errors, M warnings, K known".
- `rules/`: six documents the vendored skills cite and the pipeline needs, written here rather than copied, each stating the rule the skill uses and naming the upstream file it stands in for: simulation conventions, R conventions, Stata conventions, confidential data, replication protocol, post-flight verification.
- `templates/`: `decision-record.md` and `passport-template.yaml`, vendored verbatim from `pedrohcgs/claude-code-my-workflow` at `fe707746` with `templates/ORIGIN.md`.
- `skills/audit-reproducibility`, `skills/review-paper`, `skills/capture-environment`: three skills the pipeline names as steps, vendored with `ORIGIN.md` and `LICENSE-UPSTREAM` from `pedrohcgs/claude-code-my-workflow` at `fe707746`.
- `skills/numerical-reliability-gate`: the gate a number has to pass before it enters a claim, vendored from `fkguo/nullius` at `3188486f1eaf`.
- `link-exceptions.txt`: every link that will never resolve inside the repository, one line each with the reason, so the warning count stays a count of real defects.
- `skills.json`: 135 entries where it had 131, `core_commit` now `b6f4a143e0de88b9ad416dccabf69935065f77d3`.
- `CREDITS.md`: the four new skills and their upstream rows, and the summary line moved to 111 vendored.
- `README.md`: the core commit pin, and nothing else.

## v1.0.2 - 2026-12-29

Core `15403be` carried down from the shared pipeline: three new skills, guard scripts in four review-panel seats, and the document that explains how the three fit together.

- `skills/run-record`, `skills/retro`, `skills/replay`: a run record of what one stage of one skill run actually did, a retro that clusters the failure and workaround events across records into proposals, and a replay that accepts a proposed edit only when its guard finds the recorded defect and every control case still passes. `run-record` carries a versioned schema and the records behind the proposals; `retro` carries its proposals; `replay` carries its checks, fixtures and results.
- `skills/review-panel/01-panel`, `02-section-reviewer`, `03-statistics-reviewer`, `06-figures-tables-reviewer`: each of the four seats now carries a guard script and the instruction for when to run it, covering manuscript pinning, construction traceability, p-value resolution and table cell counts.
- `docs/self-improvement.md`: how the record, retro and replay loop fits the rest of the pipeline.
- `skills.json`: 131 entries where it had 128, `core_commit` now `15403beb72fd8040e8bab6fa35b6fd0b1e7aa45b`.
- `CREDITS.md`: the licence split moved by one skill, one fewer MIT and one more Apache-2.0, and the count of skills written here is 24.
- `README.md`: the core commit pin, and nothing else.
- The field skills, the field section of `CREDITS.md` and the field entries in `skills.json` are unchanged.

## v1.0.1 - 2026-12-29

Core `5d2103f` carried down from the shared pipeline.

- `skills/review-panel/01-panel/SKILL.md`: every entry file now goes after a single `--manuscript`, with paths relative to the repository root. A second flag replaced the first, so `PIN.json` pinned only the last file and the rest of the paper's line numbers could not be checked; the skill now says to compare the `manuscripts pinned:` line against the entry files before dispatching, and that `--exclude` takes its patterns the same way, in one flag.
- `scripts/check_repo.py`: new structural check the repository can run on itself. It reports a skill folder with no `SKILL.md`, a skill folder missing from `skills.json` or listed there and not in the tree, a relative markdown link that does not resolve, and a vendored folder without `ORIGIN.md` and `LICENSE-UPSTREAM`. It runs clean here, with no errors.
- `README.md`, `SOURCES.md`, `upstream.lock` and `skills.json` now name core commit `5d2103f` (`5d2103f352596a5cafe91886802c20c6b7b75a2b`).
- The field skills, `CREDITS.md` and the field entries in `skills.json` are unchanged.

## v1.0.0 - 2026-12-28

First release of this repository as its own area.

- Shared lifecycle pipeline at core commit `d67fd6b` (d67fd6b866dce621627515ed32f5d143d8ca2208): the entry interview and project branch, the doer/checker pairs, and the nine-seat review panel.
- 20 field skills vendored byte-for-byte from `Lambenthan/mixed-methods-instrument-design` at `4da17b48e6ab`; `brycewang-stanford/AER-Skills` at `99e1672550a3`; `keemanxp/thematic-analysis-skill` at `b4f30e32bdd5`; `pedrohcgs/claude-code-my-workflow` at `fe7077463c06`; `questionpunk/research-skills` at `668a5d0755ad`; `smirik/psy-qm-skills` at `fb1474734255`; `sshtomar/claude-code-skills-social-science` at `cedc827e2ade`, each with `ORIGIN.md` and `LICENSE-UPSTREAM`.
- `CREDITS.md` and `upstream.lock` cover every vendored skill, including the field layer.
- `skills.json`: one machine-readable entry per skill, with stage, input, hand-off and boundary.
- MIT for the pipeline and everything written here.

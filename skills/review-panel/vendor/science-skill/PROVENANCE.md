# Vendored upstream: OIerYangJZ/Science-Skill

Everything in this directory is a byte-for-byte copy of files from one upstream
repository. Nothing here has been edited. The only files added by this
repository are this PROVENANCE.md and the copies of the upstream LICENSE.

| | |
|---|---|
| Repository | https://github.com/OIerYangJZ/Science-Skill |
| Commit | `2c18a80efc42adfaa77341da6735c379950b2c2e` (2026-11-04) |
| Licence | MIT, full text in `LICENSE` (upstream file, unmodified) |
| Vendored on | 2026-12-28 |
| Copied | `lib/` (11 modules), and four skill directories in full |

## What was copied and why

| Path here | Upstream path | Files | Used by |
|---|---|---|---|
| `lib/` | `lib/` | 11 | the engines below; they import it from `../../../lib` |
| `skills/mock-review/` | `skills/mock-review/` | 4 | `01-panel` uses `scripts/review_pack.py` (isolation and version pinning) and `scripts/review_report.py` (verified-findings report) |
| `skills/novelty-audit/` | `skills/novelty-audit/` | 3 | `04-novelty-reviewer` uses `scripts/lit_graph.py` |
| `skills/cite-verify/` | `skills/cite-verify/` | 3 | `07-citation-reviewer` uses `scripts/refcheck.py` |
| `skills/experiment-integrity/` | `skills/experiment-integrity/` | 4 | `05-reproducibility-reviewer` uses `scripts/integrity_scan.py` and `scripts/integrity_report.py` |

## Two things to know

1. **The directory layout is load-bearing.** The engines locate the shared
   library with `sys.path.insert(0, <scripts>/../../../lib)`. That resolves to
   `vendor/science-skill/lib` only while the tree keeps the shape
   `vendor/science-skill/skills/<name>/scripts/`. Moving a skill directory up to
   the repository root breaks it. If the panel is flattened, move `lib/` too and
   keep the same depth.
2. **`skills/mock-review/SKILL.md` is upstream's own procedure, and this
   repository does not follow it.** The panel has its own orchestrator
   (`01-panel`) with its own roles and its own decision step. The mock-review
   directory is here for its two scripts. Read its SKILL.md only as upstream
   documentation for `review_pack.py` and `review_report.py`.

## What is not vendored

`number-audit`, `proof-audit`, `paper-polish`, `venue-fit`, `dead-end-ledger`,
`group-meeting-deck`, `research-poster` and `FAILURE_MODES.md` are in the same
upstream repository and are not copied here. Number and proof checking belong to
this repository's checker layer; `FAILURE_MODES.md` is worth reading upstream
and is not needed to run the panel.

## What is here, and what is not

Only the parts the panel runs are kept:

- `skills/mock-review/` — the run discipline used by the panel seat (packing, isolation, report format).
- `skills/experiment-integrity/` — the reproducibility seat's scan.
- `skills/novelty-audit/` — the novelty seat's literature graph.
- `lib/` — the four modules those three import (`findings`, `scholarly`, `texutil`, `docxutil`) and the upstream README.

Left out on purpose: `skills/cite-verify/` (the panel's citation seat now runs `skills/citation-audit/`, the repository's single citation verifier) and the `lib/` modules only it used. Nothing in this repository imports them, and dead code is worse than a missing file. The rest of the upstream repository was never vendored.

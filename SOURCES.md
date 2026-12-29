# Source list and stage mapping

> Numbering note: this document was written while the repo was smaller, so the stage numbers here are superseded. `README.md` and `skills/` are the current order; `CREDITS.md` and `upstream.lock` are the current pins.

Prepared 28 December 2026. This is the curation plan: which existing open-source skills the repo will contain, where each comes from, and under what licence. Nothing has been vendored yet.

## How the search was done

- Started from the community index `neverbiasu/awesome-research-skills` (CC0), which lists 158 individual `SKILL.md` directories across the research lifecycle and records licence, last commit, required capabilities and an audit verdict per entry.
- Checked star counts, licence and last push date through the GitHub API for every candidate source.
- Opened the actual `SKILL.md` of every skill chosen below to confirm it exists, is a real workflow, and states its own licence.
- Read the licence files directly: `LICENSE.md` for K-Dense, `LICENSE` for the others, and `skills/pptx/LICENSE.txt` for Anthropic's document skills.

## Ranked sources

| # | Source | Stars | Licence | Last push | What it is | Role here |
|---|---|---|---|---|---|---|
| 1 | `K-Dense-AI/scientific-agent-skills` | 59,806 | MIT (verified, LICENSE.md, (c) 2025 K-Dense Inc.) | 2026-10-01 | 177 validated science skills, one directory each, versioned and reviewed | Primary source: 11 of 15 stages |
| 2 | `Yuan1z0825/nature-skills` | 56,411 | Apache-2.0 | 2026-11-26 | Journal-grade figure, citation and paper-card skills built around high-impact journal practice | Paper reading, figure alternative |
| 3 | `anthropics/skills` | 212,914 | Apache-2.0 for docx, pdf, pptx, xlsx (verified per-skill LICENSE.txt) | 2026-12-22 | Production document skills | Manuscript, slide and poster file handling |
| 4 | `wanshuiyin/Auto-claude-code-research` | 20,524 | MIT | 2026-11-24 | Theory-heavy: derivations, proof writing | Optional, for theory papers |
| 5 | `Orchestra-Research/AI-Research-SKILLs` | 15,069 | MIT | 2026-02-19 | Ideation frameworks, research ideation | Alternative for ideation |
| 6 | `huggingface/skills` | 11,482 | Apache-2.0 | 2026-11-26 | Training and fine-tuning skills tied to real libraries | Alternative for training code |
| 7 | `pedrohcgs/claude-code-my-workflow` | 1,766 | MIT | 2026-09-27 | Preregistration, power analysis, AEA replication package | Social-science route |
| 8 | `fcakyon/phd-skills` | 499 | MIT | 2026-11-18 | launch, debug, compare, reproduce, paper-check: the practical ML run loop | Launch and reproduce stages |
| 9 | `ShaishavMaisuria/research-paper-lifecycle-skills` | small | Apache-2.0 (verified, LICENSE) | 2026 | Artifact evaluation, verify-results, test-research-code | Reproducibility stage |
| 10 | `chgagne/claude-skills-research` | 7 | MIT (verified, LICENSE) | 2026-12-07 | Slurm campaign planning, literature surveying, proof verification | Cluster runs |
| 11 | `Imbad0202/academic-research-skills` | small | CC BY-NC 4.0 (verified, LICENSE) | 2026 | Five-seat peer-review panel with role separation | Review alternative, non-commercial only |
| 12 | `neverbiasu/awesome-research-skills` | index | CC0 | 2026-12-07 | The audited index used for discovery | Discovery, not content |

## Stage to skill mapping

| # | Stage | Chosen skill | Source | Licence |
|---|---|---|---|---|
| 1 | Ideas and hypotheses | `hypothesis-generation` | K-Dense-AI/scientific-agent-skills | MIT |
| 2 | Literature review | `literature-review` | K-Dense-AI/scientific-agent-skills | MIT |
| 3 | Reading one paper | `nature-paper-card` | Yuan1z0825/nature-skills | Apache-2.0 |
| 4 | Experiment design | `experimental-design` | K-Dense-AI/scientific-agent-skills | MIT |
| 5 | Training code | `pytorch-lightning` | K-Dense-AI/scientific-agent-skills | MIT |
| 6 | Launching runs | `launch` | fcakyon/phd-skills | MIT |
| 7 | Reproducing a baseline | `reproduce` | fcakyon/phd-skills | MIT |
| 8 | Statistics and results | `statistical-analysis` | K-Dense-AI/scientific-agent-skills | MIT |
| 9 | Figures | `scientific-visualization` | K-Dense-AI/scientific-agent-skills | MIT |
| 10 | Writing the paper | `scientific-writing` | K-Dense-AI/scientific-agent-skills | MIT |
| 11 | Citations | `citation-management` | K-Dense-AI/scientific-agent-skills | MIT |
| 12 | Self-review | `peer-review` | K-Dense-AI/scientific-agent-skills | MIT |
| 13 | Slides | `scientific-slides` | K-Dense-AI/scientific-agent-skills | MIT |
| 14 | Poster | `latex-posters` | K-Dense-AI/scientific-agent-skills | MIT |
| 15 | Artifact and badges | `prepare-artifacts` | ShaishavMaisuria/research-paper-lifecycle-skills | Apache-2.0 |

Document handling for the paper, slides and poster deliverables: `docx`, `pdf`, `pptx`, `xlsx` from `anthropics/skills`, Apache-2.0.

## Licence rules applied

- MIT, Apache-2.0 and CC0 are vendorable with attribution. Each vendored directory keeps its own licence file and header, and `CREDITS.md` records the source repo, path, commit and licence.
- CC BY-NC 4.0 (the review panel) is usable for personal and academic work but forbids commercial use. It stays out of the default set; it is listed as an alternative only.
- Anything whose licence the index marked `unverified` and which I could not confirm from a licence file is excluded, however good it looks.

## Runtime notes worth knowing before assembly

- K-Dense skills declare their own dependencies. Several need Python 3.11+, `uv`, and network access; `scientific-slides` and `scientific-schematics` want an `OPENROUTER_API_KEY` for generated imagery, and work without it for structure and layout.
- `latex-posters` needs a TeX distribution with beamerposter or tikzposter. The local TeX install here has neither, so poster compilation has to be checked on a full TeX Live.
- `statistical-analysis` wants Python 3.12 and a scientific stack.
- `nature-paper-card` is written for Chinese-language prompts in its description but the body is English; check before shipping.
- `prepare-artifacts` targets artifact-evaluation badging, which is CS-conference shaped. For social science the MIT `replication-package` from `pedrohcgs` is the better fit.

## Assembly plan, once approved

1. Vendor each chosen skill directory verbatim into `skills/<NN>-<stage>/`, keeping `SKILL.md` and every script and reference file intact.
2. Keep each skill's own licence file next to it; add `CREDITS.md` at the root with source repo, path, commit SHA, licence and date checked.
3. Write a root `README.md` that indexes the 15 stages in order and says plainly that the content is vendored open-source work, with the source named per skill.
4. Record the upstream commit SHA per skill in `upstream.lock`, so a later update is a diff against a known commit rather than a guess.
5. Add one thing that is ours: an orchestration `SKILL.md` at the root that tells an agent which stage to enter, in what order, and what each stage hands to the next.

## What this replaces

A hand-written set of 15 skills was started before this correction (6 of them with working scripts). It is parked at `skills-draft-handwritten/` and is not part of the plan. It can be deleted, or kept only where no open-source skill exists. On this mapping, no stage is missing, so the recommendation is to delete it.

---

# Coverage map, as shipped

The line-by-line coverage is now the pipeline table in `README.md` and the supporting table beneath it. Every line of the map is covered by at least one skill, and the six that had no good licensed source are marked `ours` there and in `CREDITS.md`: metric choice, interpreting a result, the review panel, the plain-language version, the project timeline, and collaboration and version control.

Two sources named in the planning below did not ship: `borghei/Claude-Skills` for patents and prior art (Commons Clause on top of MIT, which restricts commercial use) and `Imbad0202/academic-research-skills` (CC BY-NC 4.0, non-commercial, held out). Both are recorded in `CREDITS.md`.


## Field layer added for this area

This repository also vendors 28 field skills from `K-Dense-AI/scientific-agent-skills` at `e4e38c16181e688f379e7fbe287a9fae882b447d` (MIT), listed in `CREDITS.md` and pinned in `upstream.lock`. The lifecycle pins above are the shared pipeline at core commit `5d2103f`.

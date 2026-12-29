# lord-research-social-science

Twenty agent skills for an empirical social-science project, on top of the 128-skill research pipeline: causal design, randomised experiments, surveys and measurement, qualitative coding, and the replication package a journal now asks for.

It is for work with human subjects or human data: an economics or political-science paper, a psychology experiment, a survey study, an education or management thesis, a qualitative interview study. The design carries the paper in this field, so the pipeline is weighted towards identification, pre-analysis plans and the replication package rather than towards new estimators.

The twenty field skills are vendored from public repositories, unchanged, with their upstream commits in `CREDITS.md`. The 128 lifecycle skills are the shared pipeline at core commit `5d2103f` (5d2103f352596a5cafe91886802c20c6b7b75a2b).

## Start

```bash
git clone https://github.com/LORDOOLAA/lord-research-social-science
cd lord-research-social-science
python3 skills/capability-profile/scripts/profile.py --init        # writes capabilities.yaml
python3 skills/capability-profile/scripts/profile.py --interview   # the entry interview, eleven questions
python3 skills/capability-profile/scripts/profile.py --check       # blocks on anything unanswered
python3 skills/capability-profile/scripts/profile.py --route       # which journey, and how deep the study can go
```

Then follow the route it prints. If you already have a research question, ideation is skipped and you start at the prior-art check; if you only have an area, ideation runs first. The weeks to your deadline set the depth tier, and the tier caps how many experiments, baselines and ablations the plan may contain.

## What this area covers

- Causal design: `difference-in-differences`, `aer-identification`, `aer-robustness`, plus the core's `design-of-experiments`, `power-analysis` and `preregister`.
- Experiments: `rct-core-design`, `rct-randomization`, `rct-power-calculations`, `rct-data-analysis`, `rct-ethics-registration`.
- Surveys and measurement: `survey-weighting`, `survey-sample-size`, `survey-bias-check`, `likert-analysis`, `maxdiff-design`.
- Qualitative work: `thematic-analysis`, `codebook-construct`, `irr-report`, `saturation-assess`, `mixed-methods-instrument-design`, plus the core's `open-ended-coding` and `generate-codebook`.
- Replication: `replication-package` and `aer-replication`.

## Field skills in this repository (20)

| Skill | What it does |
|---|---|
| `aer-identification` | Chooses and stress-tests the causal identification strategy for an empirical economics paper, from difference-in-differences to instrumental variables and regression discontinuity. |
| `aer-replication` | Use when assembling the AEA Data and Code Availability deposit for an AER, AER:Insights, or AEJ acceptance, writing the README, or auditing a replication package before the AEA Data Editor review. |
| `aer-robustness` | Use when the main empirical results exist but the manuscript lacks the robustness, heterogeneity, mechanism, and placebo checks that AER referees will demand. |
| `codebook-construct` | Drafts or normalizes a qualitative-research codebook for content analysis, in any of three modes. |
| `difference-in-differences` | Causal inference with treatment/control groups over time. |
| `irr-report` | Computes inter-rater reliability from two or more coders' CSV files and reports where the coders disagreed. |
| `likert-analysis` | Analyses Likert and other rating-scale items from a CSV: distributions, box percentages with intervals, medians and means, reverse-coded items and internal consistency. |
| `maxdiff-design` | Builds or checks a balanced MaxDiff design, with the item, set and version counts and the balance checks that make it analysable. |
| `mixed-methods-instrument-design` | Designs a questionnaire and an interview guide together, aligned to the same research question, framework and population. The skill's own instructions are written in Chinese. |
| `rct-core-design` | Design randomized controlled trials for causal inference. |
| `rct-data-analysis` | Analyze data from randomized controlled trials. |
| `rct-ethics-registration` | Handle ethical requirements, IRB approval, trial registration, and pre-analysis plans for RCTs. |
| `rct-power-calculations` | Calculate statistical power and sample sizes for RCTs. |
| `rct-randomization` | Implement randomization methods for RCTs. |
| `replication-package` | Assembles a replication package that meets the AEA Data and Code Availability Standard: README, dataset manifest, computational requirements and the table and figure map. |
| `saturation-assess` | Assesses whether a declared stopping rule was actually met, against real coded data. |
| `survey-bias-check` | Reviews a survey for question-writing faults: leading, loaded, double-barrelled, assumptive and hypothetical questions, unbalanced scales and missing options. |
| `survey-sample-size` | Calculates how many responses a survey needs for a margin of error, a two-group comparison, a subgroup analysis or a MaxDiff and conjoint design. |
| `survey-weighting` | Weights a survey sample to known population totals by raking or cell weighting, and reports the design effect and effective sample size. |
| `thematic-analysis` | Conduct rigorous thematic analysis (TA) of qualitative data following Braun and Clarke's (2006) six-phase framework. |

## What this repository does not cover

- No conjoint, Kano, MaxDiff-beyond-design or Van Westendorp analysis suite: `maxdiff-design` designs the study, but the wider product-research toolkit was not vendored.
- No survey instrument drafting skill beyond `survey-bias-check`, and no IRB protocol writer: `rct-ethics-registration` covers trial registration, not ethics-board paperwork.
- No topic modelling or text classification, and no Stata or R language course; `stata-replication` and `simulation-study` in the core cover the run.
- No clinical or biomedical methods; those live in the medicine and public-health repos.

## How this pipeline changes for this field

Social science changes three things in the shared pipeline. The prior-art stage has to include a pre-analysis plan, not only a literature review, because the credibility of the design depends on the plan being fixed before the data arrive. The design stage turns on identification rather than on experiments alone: `aer-identification` and `difference-in-differences` sit where an ML project would put `metric-choice`. And the run stage is usually secondary data, so the reproducibility work shifts from seeds and configs to the replication package, codebook and disclosure of exclusions. The checkers that matter most are `number-audit` and `consistency-audit`, because the failure mode is a table that does not match the specification it claims to report.

## Licence and credits

MIT for the 21 skills written for the pipeline and for everything written for this repository (`LICENSE`, Copyright 2026 Adel Abbas). The vendored skills keep their own licences, MIT for all 20 field skills here and MIT or Apache-2.0 across the lifecycle layer; each one is recorded with its upstream commit in `CREDITS.md` and `upstream.lock`, and every vendored folder carries `ORIGIN.md` and `LICENSE-UPSTREAM`. Nothing vendored has been modified.

Changes to this repository are listed in `CHANGELOG.md`.

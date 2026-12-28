# lord-research-social-science

The full research lifecycle plus the skills an empirical social-science project runs on: causal design, experiments and surveys, qualitative coding, and the replication package a journal now asks for.

For A project with human subjects or human data: an economics or political-science paper, a psychology experiment, a survey study, an education or management thesis, a qualitative interview study.

This repository is self-contained: 20 field skills plus 128 lifecycle skills, all in `skills/`. It carries the shared pipeline at core commit `d67fd6b` (d67fd6b866dce621627515ed32f5d143d8ca2208).

## Start

```bash
git clone https://github.com/LORDOOLAA/lord-research-social-science
cd lord-research-social-science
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
| `aer-identification` | Use when selecting, implementing, or stress-testing the causal identification strategy for an empirical economics manuscript —... |
| `aer-replication` | Use when assembling the AEA Data and Code Availability deposit for an AER, AER:Insights, or AEJ acceptance, writing the README, or auditing a... |
| `aer-robustness` | Use when the main empirical results exist but the manuscript lacks the robustness, heterogeneity, mechanism, and placebo checks that AER referees... |
| `codebook-construct` | Drafts or normalizes a qualitative-research codebook for content analysis, in any of three modes. Use deductive mode to derive codes from a... |
| `difference-in-differences` | Causal inference with treatment/control groups over time. Use when user mentions: treatment effects, policy evaluation, pre/post comparison, parallel... |
| `irr-report` | Computes inter-rater reliability metrics (percent agreement, Cohen's κ, Krippendorff's α with bootstrap CI) from two or more coders' coding CSVs and... |
| `likert-analysis` | Analyzes Likert and other rating-scale items from a CSV: full distributions, top-2 and bottom-2 box with Wilson intervals, medians and means with... |
| `maxdiff-design` | Builds or checks a balanced MaxDiff (best-worst scaling) experimental design: items per set, sets per respondent and versions, exact BIBDs from... |
| `mixed-methods-instrument-design` | 基于同一项研究的研究目的、研究问题、理论框架与人群设计，协同产出彼此对齐的量化问卷/调查表和质性访谈提纲时使用；也可在用户明确要求时把经审核的问卷创建为问卷星未发布草稿并继续管理。触发信号包括“问卷和访谈一起设计”“根据研究思路同步出调查问卷与访谈提纲”“混合方法研究工具”“不同人群分别做问卷和访谈... |
| `rct-core-design` | Design randomized controlled trials for causal inference. Use when user mentions: randomized evaluation, RCT, field experiment, randomized... |
| `rct-data-analysis` | Analyze data from randomized controlled trials. Use when user mentions: treatment effects, ITT analysis, LATE, TOT, compliance analysis, attrition,... |
| `rct-ethics-registration` | Handle ethical requirements, IRB approval, trial registration, and pre-analysis plans for RCTs. Use when user mentions: research ethics, IRB,... |
| `rct-power-calculations` | Calculate statistical power and sample sizes for RCTs. Use when user mentions: power analysis, sample size calculation, minimum detectable effect,... |
| `rct-randomization` | Implement randomization methods for RCTs. Use when user mentions: random assignment, treatment allocation, stratification, blocking, permutation... |
| `replication-package` | Assemble a submission-ready replication package to the AEA Data and Code Availability Standard (DCAS) / openICPSR / Social Science Reproduction... |
| `saturation-assess` | Assesses whether a declared stopping rule was actually met, against real coded data. Use this skill after codebook-apply has produced codings and a... |
| `survey-bias-check` | Reviews a survey or questionnaire for question wording and design problems: leading, loaded, double-barreled, assumptive and hypothetical questions,... |
| `survey-sample-size` | Calculates survey sample size: how many responses are needed for a margin of error and confidence level, a power analysis to compare two groups... |
| `survey-weighting` | Weights a survey sample to known population totals by raking (iterative proportional fitting) or cell weighting: reads target margins, rakes to a... |
| `thematic-analysis` | Conduct rigorous thematic analysis (TA) of qualitative data following Braun and Clarke's (2006) six-phase framework. Use whenever the user mentions... |

## What this repository does not cover

- No conjoint, Kano, MaxDiff-beyond-design or Van Westendorp analysis suite: `maxdiff-design` designs the study, but the wider product-research toolkit was not vendored.
- No survey instrument drafting skill beyond `survey-bias-check`, and no IRB protocol writer: `rct-ethics-registration` covers trial registration, not ethics-board paperwork.
- No topic modelling or text classification, and no Stata or R language course; `stata-replication` and `simulation-study` in the core cover the run.
- No clinical or biomedical methods; those live in the medicine and public-health repos.

## How this pipeline changes for this field

Social science changes three things in the shared pipeline. The prior-art stage has to include a pre-analysis plan, not only a literature review, because the credibility of the design depends on the plan being fixed before the data arrive. The design stage turns on identification rather than on experiments alone: `aer-identification` and `difference-in-differences` sit where an ML project would put `metric-choice`. And the run stage is usually secondary data, so the reproducibility work shifts from seeds and configs to the replication package, codebook and disclosure of exclusions. The checkers that matter most are `number-audit` and `consistency-audit`, because the failure mode is a table that does not match the specification it claims to report.

## Licence

MIT for the pipeline and for everything written for this repository (`LICENSE`, Copyright 2026 Adel Abbas). The vendored skills keep their own licences: 20 MIT for the 20 field skills, and MIT or Apache-2.0 for the lifecycle skills, each recorded in `CREDITS.md` and `upstream.lock`, with `ORIGIN.md` and `LICENSE-UPSTREAM` in every vendored folder. Nothing vendored has been modified.

Changes to this repository are listed in `CHANGELOG.md`.

---
name: capability-profile
description: "Write down what the researcher actually has before anything is planned: compute (which GPUs, how much VRAM, how many, how many bookable hours, cloud budget), instruments and lab equipment by name, software and licences, datasets they can legally access, people and their hours, money, and time. Also runs the entry interview that shapes the project: the field, whether they arrive with a research question or only an area (which decides whether ideation runs at all), the time budget that sets the depth of the study, the purpose, the team, whether data exists or must be collected, the deliverable, the citation style the target requires (the venue's own, APA 7, MLA 9, Chicago, IEEE, Vancouver, a .bst file, or not yet fixed), and what done looks like. Use at the start of a project, before a design, a proposal or a grant, when an advisor asks whether something is feasible, or when a plan needs checking against reality. Builds the profile by asking, routes the project onto the right pipeline, checks any plan against it and names the specific item that does not exist, and cuts a study down to the smallest version that still answers the question with what is on hand."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: before the question
---

# Capability profile

> Original work. This skill is not vendored from another repository. Everything else in `skills/` is credited in `CREDITS.md`; this one is ours.

Every plan is a claim about resources, and most of them are wrong in the same way: eight A100s that turn out to be two 3090s shared with another group, a dataset that needs a data-use agreement nobody has signed, an instrument that exists in a different building, a collaborator with four hours a week. The project does not fail at the experiment. It fails at the first sentence of the design, and nobody notices for two months.

This skill asks what the project is first, because that decides which envelope matters, then writes the envelope down, then makes every later plan fit inside it or say plainly what it is assuming.

## Procedure

1. **Frame the project, before you inventory it.**

   Equipment answers "can I run it". These answers decide "what should I run", so they come first.

   ```bash
   python3 scripts/profile.py --init --dir .      # creates capabilities.yaml if you have not yet
   python3 scripts/profile.py --interview
   ```

   It prints the questions in order; the answers go under `frame:` in `capabilities.yaml`. The ones that matter:

   - **Field.** The niche in their words: mechanistic interpretability, health economics, synthetic biology. It decides which of the rest are worth asking at all.
   - **Question or area.** This is the branch. If they arrive with a research question, ideation is skipped and the pipeline starts at the novelty and prior-art check. If they arrive with an area and a vague itch, ideation runs first and the question comes out of it. Ask it plainly. "Sort of" is not a question: a question has a failure condition, and if they cannot say what result would prove them wrong, they have an area.
   - **Time.** The deadline is already under `time:`; this asks what the deadline means for the study. The tier below is what makes the answer matter.
   - **Purpose.** A course, a competition, a journal, a thesis, a preprint. A course project is graded on method and does not need a novel claim. A journal paper needs a claim a referee can attack. A thesis needs a line of work, not one result.
   - **Solo or team.** And if a team, who does what. Roles and ownership go here; hours go under `people:`.
   - **Data exists or has to be collected.** Collection is a stage with its own weeks, its own approval and its own way of failing. A plan that assumes data exists when it has to be collected is wrong by months, not by days.
   - **Deliverable.** Paper only, or code and artefacts released too. Artefacts change the work: seeds, pinned environments, a README that runs, an artifact evaluation checklist.
   - **Citation style.** The style the target requires, written as `citation_style`: `venue` (or `venue:NAME`) when the venue has its own and that overrides any general choice, because it is the thing that decides; `apa7`, `mla9`, `chicago-author-date`, `chicago-notes`, `ieee`, `vancouver`; or `bst:PATH` for a LaTeX style file. When no venue is chosen yet, the answer is `unset`, and that is a real answer rather than a default. It is legitimate while the project is finding its question and not legitimate at submission, so `--check` warns on it and `--plan` blocks a plan at the writing or submission stage while it is still unset. A reference list cannot be checked against a style nobody picked.
   - **What done looks like.** One sentence in their words. Every later stage is measured against it, and it is what stops a project drifting into a second, unplanned paper.
   - **Continuing something.** If yes, what already exists: a draft, a dataset, code, a rejected submission with its reviews. A rejected paper with three reviews is a different starting point from a blank page.

   **The time budget sets the depth, not just the date.** `--route` reads the weeks between today and the deadline and prints the tier:

   | Weeks left | Tier | What it buys |
   |---|---|---|
   | 6 or fewer | sprint | One claim, one dataset, one reproducible baseline, one comparison. Three seeds if the metric is noisy, one if it is deterministic. One ablation, the one the claim depends on. No second dataset, no parameter sweep, no collection unless the collection is the study. |
   | 7 to 13 | paper | Up to three experiments, two baselines, two ablations. Everything else goes in the limitations section, named as future work. |
   | 14 to 26 | full paper | The baseline suite, one ablation per component of the claim, a sensitivity analysis, and a second dataset only if it is already legally usable. |
   | More than 26 | extended | The above, plus a secondary question and cross-dataset generalisation. Thesis shape. |

   The tier is a cap, not a target. `--plan` blocks a plan that asks for more baselines or ablations than its tier allows, and names the tier it was measured against: `scope/baselines: the plan asks for 5; a paper project allows 2 (tier: paper, 9 weeks left)`. A month of work with five baselines in it is not ambitious, it is unfinished.

2. **Build the profile by asking.**

   ```bash
   python3 scripts/profile.py --init --dir .
   ```

   Fill the rest of `capabilities.yaml` in by asking the person who knows, one section at a time. The questions that actually get answers:

   - **Compute.** Which machines, by name? What card, and how much VRAM? How many of each? How many hours a week can you book, not how many it exists? Who else books them? Is there cloud credit, and how much?
   - **Equipment.** Which instruments, by name and location? Owned, shared, booked through someone, or external? How many hours a week do you actually get?
   - **Software.** What is installed, which version, and under what licence? Site licence, single seat, or nothing? When does it expire?
   - **Data.** Which datasets, and under what access: owned, licensed, public, restricted? For restricted, what is the condition: a DUA, IRB approval, an embargo, a citation requirement? How big, and where does it live?
   - **People.** Who is on this, in what role, how many hours a week, for how many weeks? The advisor's reading time is one of these numbers.
   - **Money.** What is the total, and what is already committed? Travel and fees count.
   - **Time.** The start date, the deadline, and your own hours per week. This is the constraint that decides the rest.

   Do not guess any of it. `unknown` is a value: the checker treats it as a blocker, never as zero. A blank is a question you have not asked yet.

3. **Check the profile.**

   ```bash
   python3 scripts/profile.py --check
   ```

   It reports blockers, not opinions: a device with no VRAM, hours with no weeks, a licence nobody checked, a budget already overdrawn, a deadline that does not parse. Fix those before anything is planned on top of them.

4. **Test a plan against it.**

   ```bash
   python3 scripts/profile.py --template-plan     # writes plan.yaml
   python3 scripts/profile.py --plan plan.yaml
   ```

   Every requirement is matched against the profile, and anything unmet is named specifically: not "insufficient compute" but `needs 2400 GPU-hours; 0 are available in 20 weeks on nothing`, and not "data access issue" but `dataset 'MIMIC-IV' is restricted: credentialed access, DUA not signed yet`. A plan that cannot run should fail here, in one line, before anyone writes code.

   The plan also declares its `scope:` (experiments, baselines, ablations, seeds). That is what the time tier caps, so a plan written for a six-month project is rejected when the deadline is nine weeks away, and the rejection says which number is over.

5. **Cut to the smallest study that still answers the question.**

   ```bash
   python3 scripts/profile.py --minimal
   ```

   It prints the envelope in numbers, then the tier the time budget allows, then the reduction ladder in that tier's numbers: one dataset from the legally usable list, a reproducible baseline and one comparison, seeds to the tier, the smallest model that fits the VRAM, the ablations the claim depends on, and half the estimated GPU-hours because the other half is debugging.

   If the reduced study still does not fit, the claim shrinks, not the honesty. A narrower question answered inside the envelope is a paper. A wide one that cannot run is a proposal.

6. **Hand the envelope on.** Every skill that plans something records what it assumed, in its own output:

   ```yaml
   assumes:
     - lab-3090-1 x2, 30 h/week, 12 weeks      # from capabilities.yaml
     - "field photos 2025" only                # MIMIC-IV is restricted, DUA unsigned
   ```

   The assumption list is what a reviewer reads when the numbers look too good, and what the next person reads when the GPUs are taken away.

`profile.py --self-test` runs the rules that matter against fixtures, so a change to the
script is caught rather than trusted: a blank style and an unset style are different answers,
unset blocks only at the writing stage, and a talk is not blocked by it at all.

## What the checker catches

- A frame with no field, no purpose, no deliverable, no citation style, or no answer to what done looks like.
- A `citation_style` that is not one of the allowed values, so nobody downstream can act on it.
- A plan at the writing or submission stage whose citation style is still `unset`: the form cannot be checked, so it is refused there rather than at review.
- `starting_point: question` with no question written down. The pipeline would skip ideation and arrive at the novelty check with nothing to check.
- `starting_point` anything other than `question` or `area`, and a team with no roles.
- A device with no name, no model, no VRAM, or no bookable hours. Hours a machine exists are not hours you can use.
- Equipment that is listed but has `access: none`, or access with no hours.
- Software whose licence nobody checked, or zero seats.
- Data marked `restricted` or `none` with no condition written down. The condition is the thing you will be asked for.
- People with hours but no weeks, or weeks but no hours.
- A budget whose committed total already exceeds its total.
- No deadline, a deadline that does not parse, or a start after it.
- On a plan: a named device, instrument, package or dataset that is not in the profile; more GPU-hours, VRAM, person-hours, money or weeks than the envelope holds; more baselines, ablations, experiments or seeds than the time tier allows.

## Rules

- **The branch is decided at the door.** A question skips ideation. An area does not. Getting this wrong costs either a month of brainstorming over a question that was already sharp, or a novelty check on a question that does not exist yet.
- **The time budget changes the study.** A month buys fewer experiments done properly; six months buys the baseline suite and the ablations. The tier is written down so nobody has to guess which one they are in.
- **Unknown is not zero.** A blank field blocks the plan; it does not silently become a small number.
- **Bookable hours, not installed capacity.** A machine shared with two other students at 30 hours a week is a 30-hour machine.
- **Legal access is a hard constraint.** A dataset you cannot legally use does not exist for this project, however public its download page looks.
- **The style is decided by what the target requires.** A venue's own style beats any general choice, and an unset style is a question still open, not a default to be assumed.
- **Name the item.** "Not enough compute" is not a finding. "Needs 80 GB of VRAM; the largest device is lab-3090-1 with 24 GB" is.
- **The envelope is dated.** It changes: someone graduates, a grant ends, a machine dies. Re-run the check when a plan slips, and put `updated:` on the profile when you do.
- **Write the assumption, not the hope.** Every downstream plan says which entries of the profile it relies on, so a wrong envelope is a one-line fix instead of a rewrite.

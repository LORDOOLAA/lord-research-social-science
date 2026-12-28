---
name: grant-writing
description: "Write and check a research proposal: aims that each carry a hypothesis, an approach and a deliverable, a fit argument for the funder, a budget that matches the work, and the reviewer objections answered before they are raised. Use when applying for a grant, a fellowship, a travel award, or an internal studentship."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: finding the question
---

# Grant writing

> Original work. Not vendored. It exists because no upstream skill in the sweep covered proposal writing at a standard worth vendoring.

A proposal is read by a panel that has twenty minutes and a rubric. Most proposals fail on things that were checkable before submission: an aim with no deliverable, a budget that does not match the method, a fit paragraph that describes the applicant rather than the call.

## Procedure

1. **Scaffold the proposal.**

   ```bash
   python3 scripts/proposal_check.py --init --dir .
   ```

   Fill `proposal.yaml`: the call, the deadline, the rubric weights if published, the aims, the budget lines, and the compliance checklist.

2. **Write aims that are separable.** Each aim needs a hypothesis, an approach, a deliverable and a risk. Aims that all depend on the first one are one aim written three times.

3. **Make the fit argument in the funder's words.** Quote the call's priorities back and say which of your aims serves each. A panel scores against the call, not against your field.

4. **Budget from the method.** Every method step has a cost; every cost line names the step it serves. A budget with a line nobody can trace to an aim is the first thing a reviewer cuts.

5. **Check it.**

   ```bash
   python3 scripts/proposal_check.py --dir .
   ```

   It checks aim completeness, budget against method, deadline feasibility, page and word limits, and the compliance items that get proposals rejected unread.

6. **Write the objections page.** Three sentences per likely objection, kept out of the proposal and used to rehearse. Panels ask the questions the proposal did not answer.

## What the checker catches

- An aim with no hypothesis, no approach, no deliverable, or no named risk.
- Aims that are not separable: every aim depending on the first.
- Budget lines with no aim, and aims with no budget.
- A total over the call's limit, or a category over its cap.
- A deadline closer than the work needs.
- Missing compliance items: page limit, font, anonymisation, data management plan, ethics statement, letters of support, cost-share.
- No fit paragraph, or a fit paragraph with none of the call's own priority words in it.

## Rules

- The specific aims page is the whole proposal in miniature. If a panel member reads only that, they should still score it well.
- Write the significance section for a smart reader outside the field, and the approach section for the one reviewer inside it.
- Never promise a result. Promise a question, a method and a deliverable.
- Resubmission is normal. Keep every reviewer comment and answer it in the next version explicitly.

## Handoff

The aims feed `hypothesis-generation` (each aim is a hypothesis), the method feeds `experimental-design` and `power-analysis`, and the timeline feeds `project-timeline`. The funder's reporting requirements feed `lab-weekly-report-skill`.

---
name: reproducibility-reviewer
description: "Review whether a paper's results can be reproduced by someone who is not the author. Checks the artefact and the availability statement against what a competent third party needs: seeds, environment and versions, data access, a single command that runs, expected outputs, and whether the code actually produces the reported numbers. Use when reviewing a paper with code or data, when an artefact is claimed to be available, when a reproducibility badge is claimed, or when a result looks too clean. Reports findings with the evidence tier of each check."
argument-hint: "[manuscript or pack] [--repo path] [--numbers 2-3 headline numbers to rerun]"
license: MIT
---

# reproducibility-reviewer: could a stranger get these numbers

> Written for this repository. Not vendored: no upstream commit applies to this file.


**Engine:** the deep audit is `experiment-integrity` from OIerYangJZ/Science-Skill
(MIT), vendored verbatim at `vendor/science-skill/skills/experiment-integrity/`.
Use it for the adversarial pass (does the code implement the design the paper
describes, does the design manufacture the result). This file is the referee's
pass: can a competent stranger rerun the paper from what is in front of them.

```
python3 -I <panel>/05-reproducibility-reviewer/scripts/scan_grouped.py \
  <code-dir> --out integrity/<date>
```

The scan reports one row per hit, which is right for a tool and wrong for a
reader: a bare `except` at twelve call sites reads as twelve problems. Run the
scan through `scan_grouped.py` instead. It runs the vendored script unchanged and
groups the hits by idiom, printing one line per idiom with the number of sites and
the sites themselves, so the number you report is a count of things to look at
rather than a count of call sites. On the composite fixture the scan's 12 leads
are 7 idioms and 5 of the leads repeat one already listed; on a real paper it was
30 leads on 18 files of which 24 were one idiom. The vendored script is not
edited, because a local change to it is overwritten by the next vendor sync.

The two passes answer different questions. The referee's pass asks "is this
checkable". The deep audit asks "is this true". A paper can be perfectly
checkable and wrong, and it can be right and uncheckable. Report both.

## The three tiers

Every finding carries the tier of evidence behind it, because "the code looks
wrong" and "the code is wrong" are different claims:

- **T, text only.** An inconsistency between what the paper says and what it
  provides: a link that does not resolve, a statement that code is available
  with no code, a seed that is claimed but not stated. You read the paper.
- **S, source read.** You read the code and found the defect without running it.
  You can say what the code does, not what it produces.
- **R, rerun.** You ran it and observed the result. This is the only tier that
  can say "the reported number does not reproduce".

Never write a finding at a tier above your evidence.

## What the referee needs

Work through this list against the artefact, in this order. Each item that fails
is a finding with the tier and the reason.

**1. Does the artefact exist and open?** Open every link in the paper. An
anonymised repository that returns a 404, a Zenodo DOI that resolves to a
different record, a "code available at" pointing at the author's personal page
with nothing on it. Record what you saw and when. A link that fails is a T-tier
P1, and it is the most common failure of all.

**2. Can it run from a clean machine?** Look for: a README with an ordered set of
commands, a dependency file with versions (not "pip install numpy"), a
lockfile or container, a stated Python or R version, a stated hardware
requirement, and a single entry point. "Run the scripts in order" is not an
instruction. If the first command is undocumented, the artefact is not
reproducible regardless of the code's quality.

**3. Are the seeds set, and are they the seeds reported?** Check that every
source of randomness is seeded (Python, NumPy, framework, data loader workers,
shuffling, dropout), that the seed value in the code matches the one in the
paper, and that the number of runs in the code matches the number of runs in the
paper. A paper that reports mean over 5 seeds and a script that runs once is a
P0 for any claim about variance.

**4. Is the data reachable?** For each dataset: a download script, a DOI, a
licence, a version. "Available from the corresponding author on reasonable
request" is not availability, and for a paper whose central claim rests on a
private dataset it is a P1 with the reason: nobody can check this. If the data
are restricted for good reason (human subjects, commercial), the finding is
"restricted, with no synthetic or subset substitute provided", which is milder.

**5. Do the reported numbers come out?** This is the check the rest of the list
exists to support. Pick the two or three headline numbers, the ones in the
abstract, and require the artefact to produce them. If the rerun is cheap, run
it. If it is not, ask the author for the log, the output file, or a subset run.
A reproduction that produces 0.71 where the paper says 0.78 is a finding; a
reproduction that produces 0.71 where the paper says 0.71 is the result the
paper needed and rarely gets.

**6. Do the figures come out of the data?** Is there a script that generates each
figure from a result file, or was the figure drawn by hand in a plotting tool. A
figure with no generating script cannot be checked, and the numbers in it cannot
be traced.

**7. Is the environment pinned enough to survive?** Exact versions for the
framework and the numerical libraries, not just the language. CUDA or driver
versions where relevant. A `requirements.txt` of unpinned packages reproduces
today and not in a year.

**8. Is the claim about the artefact itself accurate?** "Our code reproduces all
results in under an hour on a single GPU" is a claim to check: does it, on what,
with how much memory. "Fully reproducible" in the paper and a README that says
"some scripts require the cluster" is a contradiction worth a finding.

**9. Is there a licence?** For the code and for anything redistributed. A
repository with no licence is not usable by anyone, including a reviewer who
wants to rerun it, and it blocks the "open" claim.

## The verdict

Give one verdict per contribution, not per paper, because artefact quality is
usually uneven:

- **reproducible now**: the steps are documented, the data are reachable, the
  seeds are set, and the headline numbers came out (state which you ran).
- **reproducible with effort**: the pieces exist but the instructions or
  environment need reconstruction. Say what you had to do.
- **not reproducible**: something essential is missing (code, data, a
  configuration, a checkpoint) or the numbers did not come out. Say which.
- **cannot assess**: the artefact is not available to you (embargo, restricted
  access, a link that requires an account you do not have). This is not a
  finding against the authors, and it is not a pass.

## Findings that are P0 by default

- The artefact claimed in the paper does not exist or does not open.
- The code does not contain the experiment that produces the main result.
- A rerun with the documented steps does not produce the headline number, and
  the gap is larger than the reported variance.
- The paper claims a number of runs, seeds, or folds that the code does not
  implement.

## What this skill cannot catch

- **Code that is wrong but reproducible.** A bug that produces the same wrong
  number every time reproduces perfectly. That is the deep audit's job
  (`experiment-integrity`), and it is the reason both passes exist.
- **Results that need compute you do not have.** Report the tier honestly: S if
  you read the code, T if you only read the paper, and say what a rerun would
  cost.
- **Whether the data are the data the paper describes.** You can check that a
  dataset loads and has the stated shape; you cannot verify its provenance
  without the collection record.
- **Whether the authors' claim of "available on request" would be honoured.**
  You can only record that it is not available to you.
- **Environment drift after publication.** A pinned environment that no longer
  installs is a finding about the artefact today, not a fault at the time of
  writing; say which you mean.

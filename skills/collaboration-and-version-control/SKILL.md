---
name: collaboration-and-version-control
description: "Set up and audit a research repository so a collaborator, a reviewer or your future self can pick it up: what is tracked, what is ignored, what is secret, who commits, and how the data is versioned. Use when starting a project, before inviting a collaborator, and before any artifact or code release."
license: MIT
metadata:
  origin: original
  written-by: this repository
stage: running it
---

# Collaboration and version control

> Original work. Not vendored. Every other skill in `skills/` is credited in `CREDITS.md`; this one is ours.

Research repos rot in predictable ways: a 2 GB checkpoint gets committed and the clone takes an hour, a `.env` with an API key goes public, the data is on someone's laptop, and the commit history says "update" forty times. Each of those is cheap to prevent and expensive to fix.

## Procedure

1. **Audit what is there now.**

   ```bash
   python3 scripts/repo_audit.py --repo . --report audit.md
   ```

   It reads the actual repository, not the intention: tracked file sizes, data files, secrets patterns, ignore coverage, branch and remote state, commit hygiene, and whether the data has any versioning at all.

2. **Fix in this order.** Secrets first, because a leaked key is a leak from the moment it is pushed and rewriting history does not un-leak it. Then large and data files, because they make the repo unusable for everyone else. Then the ignore file, then the history.

3. **Version the data separately from the code.** A dataset belongs in a data repository with a DOI (Zenodo, figshare, the domain archive), and the code repo holds a manifest: file name, size, SHA-256, where to get it. The audit writes that manifest for you.

4. **Write the two files collaborators actually need.** `README.md` with the run instructions that work from a clean clone, and `DATA.md` with the manifest, licence, and access route. The script drafts both from what it finds.

5. **Agree the rules before the second person arrives.** Who commits to main, whether work happens on branches, how a run is named, where results live. Put it in `CONTRIBUTING.md`. The script writes a starting version.

6. **Re-audit before any release.** `prepare-artifacts` and `prepare-camera-ready` should not pass while the audit reports a secret or an unversioned dataset.

## What the audit checks

- Tracked files over 5 MB, and tracked data extensions (`.csv`, `.parquet`, `.h5`, `.npy`, images) with no LFS or manifest.
- Secret-shaped strings in tracked files: API keys, tokens, private key headers, passwords in configs, `.env` files.
- A `.gitignore` that does not cover the obvious outputs: runs, checkpoints, caches, virtualenvs, editor files.
- Uncommitted or untracked work, which is work that does not exist yet.
- No remote, no branch other than the default, or a default branch named `master` in a new repo.
- Commit messages: share under 15 characters, share of one-word messages, and the longest gap between commits.
- A `README.md` with no run instructions, and no `DATA.md` while data files are present.

## Rules

- Never commit a secret, and if one is committed, rotate it. Deleting the file is not a fix.
- Large files belong in a release or a data repository, not in git history. History is permanent and clones are everybody's problem.
- The repo must run from a clean clone with the documented commands. If it needs a file that is not documented, it does not run.
- One commit, one change. A commit that renames files and changes the model is a commit nobody can review or revert.
- Tag the exact commit used for each submitted paper. "The code is on GitHub" is not a reproducibility statement; a tag plus a DOI is.

## Handoff

A clean audit is the precondition for `prepare-artifacts`, and the tag it recommends is the one the paper cites. `reproduce` and `verify-results` both assume the repo runs from a clean clone.

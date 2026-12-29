# Origin

**Sourced.** This folder is vendored from another project, in part.

- Upstream: `OIerYangJZ/Science-Skill`
- Commit: `2c18a80efc42adfaa77341da6735c379950b2c2e`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Taken: `skills/mock-review`, `skills/experiment-integrity`, `skills/novelty-audit`, and from `lib/` the modules `findings.py`, `scholarly.py`, `texutil.py`, `docxutil.py` and `README.md`
- Vendored: 2026-12-28
- Modifications: none

Every file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md`, `LICENSE-UPSTREAM` and `PROVENANCE.md`, which were added here. Files
upstream that this repository does not use are not here: `skills/cite-verify` (the
panel's citation seat runs `skills/citation-audit` instead) and the `lib/` modules only
it imported. `PROVENANCE.md` says which and why.

To check the copy against upstream:

```bash
git clone https://github.com/OIerYangJZ/Science-Skill /tmp/up && cd /tmp/up && git checkout 2c18a80efc42adfaa77341da6735c379950b2c2e
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM --exclude=PROVENANCE.md \
  /tmp/up/skills/mock-review skills/review-panel/vendor/science-skill/skills/mock-review
```

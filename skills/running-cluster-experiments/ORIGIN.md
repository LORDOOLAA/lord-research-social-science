# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `chgagne/claude-skills-research`
- Commit: `da3972b13db5581080e92208597268782bbea68d`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `running-cluster-experiments`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/chgagne/claude-skills-research /tmp/up && cd /tmp/up && git checkout da3972b13db5581080e92208597268782bbea68d
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/running-cluster-experiments skills/running-cluster-experiments
```

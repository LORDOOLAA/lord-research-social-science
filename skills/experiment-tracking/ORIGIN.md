# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `wandb/skills`
- Commit: `064b014443828a75dd52f90f441e7731d3519252`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/wandb-primary`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/wandb/skills /tmp/up && cd /tmp/up && git checkout 064b014443828a75dd52f90f441e7731d3519252
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/wandb-primary skills/experiment-tracking
```

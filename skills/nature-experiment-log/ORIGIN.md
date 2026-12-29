# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `Yuan1z0825/nature-skills`
- Commit: `ac2fb6a7c7c537ce9e06688393b1fe8b2e3b00ca`
- Licence: Apache-2.0 (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/nature-experiment-log`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/Yuan1z0825/nature-skills /tmp/up && cd /tmp/up && git checkout ac2fb6a7c7c537ce9e06688393b1fe8b2e3b00ca
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/nature-experiment-log skills/nature-experiment-log
```

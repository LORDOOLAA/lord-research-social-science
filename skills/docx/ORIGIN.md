# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `anthropics/skills`
- Commit: `719bc4d770751e89b8937629f83a2f87bcdef070`
- Licence: Apache-2.0 (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/docx`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/anthropics/skills /tmp/up && cd /tmp/up && git checkout 719bc4d770751e89b8937629f83a2f87bcdef070
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/docx skills/docx
```

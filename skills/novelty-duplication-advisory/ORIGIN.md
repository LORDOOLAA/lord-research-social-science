# Origin

**Sourced.** This folder is vendored verbatim from another project.

- Upstream: `wanshuiyin/Anti-Autoresearch`
- Commit: `af7f6d24372ba8be93d2c535d45145e649697e92`
- Licence: MIT (full text in `LICENSE-UPSTREAM`)
- Path in that repo: `skills/novelty-duplication-advisory`
- Vendored: 2026-12-28
- Modifications: none

Every upstream file below this folder is byte-for-byte as upstream at that commit, apart from
`ORIGIN.md` and `LICENSE-UPSTREAM`, which were added here. Nothing in this folder is original to
this repository, and nothing in it should be edited in place: send fixes upstream, or record a patch
and say so here.

To check the copy against upstream:

```bash
git clone https://github.com/wanshuiyin/Anti-Autoresearch /tmp/up && cd /tmp/up && git checkout af7f6d24372ba8be93d2c535d45145e649697e92
diff -r --exclude=.git --exclude=ORIGIN.md --exclude=LICENSE-UPSTREAM /tmp/up/skills/novelty-duplication-advisory skills/novelty-duplication-advisory
```

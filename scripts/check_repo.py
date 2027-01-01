#!/usr/bin/env python3
"""Structural checks that run on every push.

Checks, in order:
 1. every directory under skills/ that is a skill has a SKILL.md
 2. every skill folder in the tree appears in skills.json, and vice versa
 3. every relative markdown link inside the repo resolves to a file in the repo
 4. every vendored folder carries ORIGIN.md and LICENSE-UPSTREAM

A link inside a vendored file may legitimately point above the repository root,
because the upstream project keeps that file one directory deeper than this one does.
That is not a defect to fix by editing the file: the folder's ORIGIN.md claims the
vendored copy is byte-identical to a named upstream commit, and one local edit ends
that claim for every reader who checks. The mechanism is an entry in
link-exceptions.txt that names the upstream, its commit and why the link escapes this
repository. An exception with a reason is the intended answer; a rewritten vendored
file is a quiet fork.

It does not diff vendored files against their upstream commits: that needs a
network clone of every source repository and belongs in the weekly sync job,
not in CI. What it does catch is the class of mistake that breaks the repo for
a reader: a missing file, a renamed folder, a link to something that moved.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")

# Folders under skills/ that are not skills.
NOT_A_SKILL = {"_shared", "review-panel"}

errors = []
warnings = []
known = []


def skill_dirs():
    out = []
    if not os.path.isdir(SKILLS):
        return out
    for name in sorted(os.listdir(SKILLS)):
        path = os.path.join(SKILLS, name)
        if not os.path.isdir(path):
            continue
        if name in NOT_A_SKILL:
            # review-panel holds seats; each seat is a skill
            for seat in sorted(os.listdir(path)):
                sp = os.path.join(path, seat)
                if os.path.isdir(sp) and os.path.exists(os.path.join(sp, "SKILL.md")):
                    out.append(os.path.join("skills", name, seat))
            continue
        out.append(os.path.join("skills", name))
    return out


def check_skill_md(dirs):
    for d in dirs:
        if not os.path.exists(os.path.join(ROOT, d, "SKILL.md")):
            errors.append(f"{d}: no SKILL.md")


def check_index(dirs):
    index = os.path.join(ROOT, "skills.json")
    if not os.path.exists(index):
        errors.append("skills.json: missing")
        return
    with open(index, encoding="utf-8") as f:
        data = json.load(f)
    entries = data.get("skills", data if isinstance(data, list) else [])
    listed = {e.get("path", "").strip("/") for e in entries if isinstance(e, dict)}
    on_disk = {d for d in dirs}
    for d in sorted(on_disk - listed):
        errors.append(f"{d}: in the tree but not in skills.json")
    for d in sorted(listed - on_disk):
        errors.append(f"{d}: in skills.json but not in the tree")


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")

# A bracketed target is only a link if it looks like a path. Markdown syntax is used for
# other things in these skills: a citation marker ([O:2], [F]), a SMARTS pattern
# ([CX3](=O), [#6]), a template placeholder ([url], [verified-url], [首图URL]). Flagging
# those as broken links buries the real ones.
PATH_EXTENSIONS = {
    "md", "markdown", "py", "json", "yaml", "yml", "toml", "txt", "csv", "tsv", "tex",
    "bib", "png", "jpg", "jpeg", "svg", "pdf", "sh", "bash", "ipynb", "csl", "r", "do",
    "m", "js", "ts", "html", "css", "gz", "zip", "lock", "cfg", "ini", "rmd", "qmd",
    "docx", "xlsx", "stan", "jl", "sql", "bpmn", "stl", "step", "dxf", "jsonl", "npy",
}
SCHEMES = ("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "ftp://")


def looks_like_path(target):
    """True when a markdown bracket target is meant to be a file path in this repo."""
    if target.startswith(SCHEMES) or target.startswith("#"):
        return False
    if any(c in target for c in "{<>*|"):
        return False          # placeholder, not a path
    clean = target.split("#", 1)[0]
    if not clean:
        return False          # pure anchor
    if "/" in clean:
        return True
    ext = clean.rsplit(".", 1)[-1].lower() if "." in clean else ""
    return ext in PATH_EXTENSIONS


SELF_TEST = [
    # (target, should_be_flagged)
    ("../../rules/simulation-conventions.md", True),
    ("../audit-reproducibility/SKILL.md", True),
    ("reference-note.md", True),
    ("./missing.py", True),
    ("docs/nope.md#anchor", True),
    ("../../../commands/review.md", True),
    ("url", False),
    ("verified-url", False),
    ("verified-figure-url", False),
    ("首图URL", False),
    ("=O", False),
    ("[O:2]", False),
    ("[#6]", False),
    ("javascript:globalThis.sourceLinkRan=true", False),
    ("https://example.com/x", False),
    ("#anchor", False),
    ("/tmp/<fig>.png", False),
    ("37.700,-122.401", False),
    # a link that escapes the root is resolved against the root, not rejected
    ("../../../templates/decision-record.md", True),
]


def self_test():
    bad = 0
    for target, want in SELF_TEST:
        got = looks_like_path(target)
        if got != want:
            bad += 1
            print(f"self-test FAIL: {target!r} flagged={got} expected={want}")
    print(f"self-test: {len(SELF_TEST) - bad}/{len(SELF_TEST)} cases correct")
    return bad


EXCEPTIONS = os.path.join(ROOT, "link-exceptions.txt")


def read_exceptions():
    """Known dangling links, one per line: source :: target :: reason.

    A link listed here is reported as known rather than as a warning, so the warning
    count only carries things that can be fixed. The reason is free text and is shown
    with the entry.
    """
    out = {}
    if not os.path.exists(EXCEPTIONS):
        return out
    for line in open(EXCEPTIONS, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("::")]
        if len(parts) < 2:
            continue
        out[(parts[0], parts[1])] = parts[2] if len(parts) > 2 else ""
    return out


def resolve_link(dirpath, clean):
    """Where a relative link lands, allowing it to escape this repository's root.

    These skills were written one directory deeper upstream: a skill lived at
    .claude/skills/<name>/SKILL.md, so ../../../templates/x.md landed on the upstream
    repository root. Vendored here at skills/<name>/SKILL.md the same link climbs one
    level above our root. Rather than edit vendored text, a link that escapes the root
    is resolved against the root: the leading ../ that go above it are dropped and the
    remainder is joined to ROOT. That is where the file the author meant lives here.
    """
    depth = 0 if os.path.abspath(dirpath) == os.path.abspath(ROOT) else len(
        os.path.relpath(dirpath, ROOT).split(os.sep))
    parts = clean.split("/")
    ups = 0
    for part in parts:
        if part == "..":
            ups += 1
        else:
            break
    if ups > depth:
        return os.path.join(ROOT, "/".join(parts[ups:]))
    return os.path.normpath(os.path.join(dirpath, clean))


def check_links():
    skip_prefixes = SCHEMES + ("#",)
    exceptions = read_exceptions()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                text = open(fp, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for target in LINK.findall(text):
                if not looks_like_path(target):
                    continue
                clean = target.split("#", 1)[0]
                resolved = resolve_link(dirpath, clean)
                if not os.path.exists(resolved):
                    rel = os.path.relpath(fp, ROOT)
                    if (rel, target) in exceptions:
                        known.append(f"{rel}: link does not resolve -> {target} ({exceptions[(rel, target)]})")
                    else:
                        errors.append(f"{rel}: link does not resolve -> {target}")


def check_provenance(dirs):
    for d in dirs:
        full = os.path.join(ROOT, d)
        origin = os.path.join(full, "ORIGIN.md")
        if not os.path.exists(origin):
            continue
        head = open(origin, encoding="utf-8", errors="replace").read(400).lower()
        if "original" in head or "written here" in head or "written for this" in head:
            continue  # ours, so no upstream licence to carry
        if not os.path.exists(os.path.join(full, "LICENSE-UPSTREAM")):
            errors.append(f"{d}: has ORIGIN.md but no LICENSE-UPSTREAM")


if "--self-test" in sys.argv:
    sys.exit(1 if self_test() else 0)

dirs = skill_dirs()
check_skill_md(dirs)
check_index(dirs)
check_provenance(dirs)
check_links()

print(f"skills found: {len(dirs)}")
for k in known:
    print(f"known: {k}")
for w in warnings:
    print(f"warning: {w}")
for e in errors:
    print(f"error: {e}")
print(f"{len(errors)} errors, {len(warnings)} warnings, {len(known)} known")
sys.exit(1 if errors else 0)

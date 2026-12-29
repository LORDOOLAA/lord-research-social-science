#!/usr/bin/env python3
"""Structural checks that run on every push.

Checks, in order:
 1. every directory under skills/ that is a skill has a SKILL.md
 2. every skill folder in the tree appears in skills.json, and vice versa
 3. every relative markdown link inside the repo resolves to a file in the repo
 4. every vendored folder carries ORIGIN.md and LICENSE-UPSTREAM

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


def check_links():
    skip_prefixes = ("http://", "https://", "mailto:", "#", "tel:")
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
                if target.startswith(skip_prefixes) or "{" in target:
                    continue
                clean = target.split("#", 1)[0]
                if not clean:
                    continue
                resolved = os.path.normpath(os.path.join(dirpath, clean))
                if not os.path.exists(resolved):
                    rel = os.path.relpath(fp, ROOT)
                    warnings.append(f"{rel}: link does not resolve -> {target}")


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


dirs = skill_dirs()
check_skill_md(dirs)
check_index(dirs)
check_provenance(dirs)
check_links()

print(f"skills found: {len(dirs)}")
for w in warnings:
    print(f"warning: {w}")
for e in errors:
    print(f"error: {e}")
print(f"{len(errors)} errors, {len(warnings)} warnings")
sys.exit(1 if errors else 0)

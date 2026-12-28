#!/usr/bin/env python3
"""Check a plain-language summary for readability, jargon and hedging.

Usage:
  plain_language.py --init [--out summary.md]
  plain_language.py --check FILE [--terms terms.txt] [--json]

Exit codes: 0 passes, 1 needs work, 2 bad usage.
"""
import argparse, json, os, re, sys

TEMPLATE = """\
# <Title a non-specialist would click>

**The question.** One sentence. No jargon, no acronyms.

**What we did.** Two or three sentences. What was measured, in what, how many.

**What we found.** One number a person can picture, with its comparison.

**What it does not mean.** The overclaim you expect, named and refused.

**Why it matters.** Who would act differently, and how.

---

Written from `results/claims.md`. Checked with:

    python3 scripts/plain_language.py --check summary.md --terms terms.txt
"""

PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+(\w+ed|written|shown|found|made|done|given|taken|known)\b", re.I)
NOMINAL = re.compile(r"\b\w{4,}(?:tion|ment|ance|ence|ity|isation|ization)\b", re.I)
HEDGE = ["may", "might", "could", "suggests", "suggest", "appears", "seems", "possibly", "potentially"]
BOOST = ["clearly", "proves", "prove", "undoubtedly", "certainly", "definitively", "obviously", "always", "never"]


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def sentences(text):
    body = re.sub(r"^#.*$", "", text, flags=re.M)
    body = re.sub(r"\*\*.*?\*\*", " ", body)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if len(s.split()) > 2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--out", default="summary.md")
    ap.add_argument("--check", metavar="FILE")
    ap.add_argument("--terms", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.init:
        if os.path.exists(a.out):
            print(f"refusing to overwrite {a.out}", file=sys.stderr)
            return 1
        open(a.out, "w").write(TEMPLATE)
        print(f"wrote {a.out}")
        return 0
    if not a.check:
        ap.print_help()
        return 2
    if not os.path.exists(a.check):
        print(f"no such file: {a.check}", file=sys.stderr)
        return 2

    text = open(a.check, errors="ignore").read()
    sents = sentences(text)
    words = re.findall(r"\b[\w'-]+\b", re.sub(r"^#.*$", "", text, flags=re.M))
    if not words:
        print("empty summary", file=sys.stderr)
        return 2
    nsyl = sum(syllables(w) for w in words)
    nw, ns = len(words), len(sents) or 1
    flesch = 206.835 - 1.015 * (nw / ns) - 84.6 * (nsyl / nw)
    grade = 0.39 * (nw / ns) + 11.8 * (nsyl / nw) - 15.59

    long25 = [s for s in sents if len(s.split()) > 25]
    long35 = [s for s in sents if len(s.split()) > 35]
    passive = PASSIVE.findall(text)
    nominal = [m.group(0) for m in NOMINAL.finditer(text)]
    acronyms = sorted(set(re.findall(r"\b[A-Z]{2,6}\b", text)))
    unexpanded = []
    for ac in acronyms:
        if not re.search(rf"\({ac}\)", text) and not re.search(rf"{ac}\s*\(", text):
            unexpanded.append(ac)
    hedges = [w for w in re.findall(r"\b\w+\b", text.lower()) if w in HEDGE]
    boosts = [w for w in re.findall(r"\b\w+\b", text.lower()) if w in BOOST]
    jargon = []
    if a.terms and os.path.exists(a.terms):
        terms = [t.strip().lower() for t in open(a.terms) if t.strip() and not t.startswith("#")]
        jargon = sorted({t for t in terms if re.search(rf"\b{re.escape(t)}\b", text.lower())})
    missing_parts = [p for p in ("question", "what we did", "what we found", "does not mean", "why it matters")
                     if p not in text.lower()]

    problems, warnings = [], []
    if flesch < 30:
        problems.append(f"reading ease {flesch:.0f}: too dense for a general reader, target 50 or higher")
    elif flesch < 50:
        warnings.append(f"reading ease {flesch:.0f}: readable but heavy, target 50 or higher")
    if long35:
        problems.append(f"{len(long35)} sentence(s) over 35 words: split them")
    elif long25:
        warnings.append(f"{len(long25)} sentence(s) over 25 words")
    if len(passive) > max(2, nw // 60):
        warnings.append(f"{len(passive)} passive constructions: prefer 'we found' to 'it was found'")
    if unexpanded:
        warnings.append("acronyms never expanded: " + ", ".join(unexpanded[:6]))
    if jargon:
        problems.append("jargon from the project list survived: " + ", ".join(jargon[:8]))
    if missing_parts:
        problems.append("missing section(s): " + ", ".join(missing_parts))
    if boosts:
        warnings.append("boosters that overclaim: " + ", ".join(sorted(set(boosts))))
    if len(hedges) > max(3, nw // 40):
        warnings.append(f"{len(hedges)} hedges: the finding sounds weaker than it is")

    report = {"flesch": round(flesch, 1), "grade": round(grade, 1), "words": nw, "sentences": ns,
              "avg_sentence_words": round(nw / ns, 1), "passive": len(passive),
              "nominalisations": len(nominal), "acronyms_unexpanded": unexpanded,
              "jargon": jargon, "hedges": len(hedges), "boosters": sorted(set(boosts)),
              "problems": problems, "warnings": warnings}
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Flesch reading ease {flesch:.0f} (grade {grade:.1f}), {nw} words, "
              f"{ns} sentences, {nw/ns:.1f} words per sentence")
        for p in problems:
            print(f"ERROR   {p}")
        for w in warnings:
            print(f"WARNING {w}")
        if long35:
            print("\nLongest sentences:")
            for s in sorted(long35, key=lambda x: -len(x.split()))[:3]:
                print(f"  ({len(s.split())} words) {s[:120]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Turn a LaTeX `thebibliography` block into a .bib the citation engine can read.

The citation engine (`skills/citation-audit/scripts/cv.py`) reads .bib, .ris,
.json, .docx, .pdf, .txt and .md. Handed a .tex it does not fail: it reads the
whole document as one reference list and returns the preamble as author names.
A LaTeX paper keeps its bibliography inline, so this converts that block first.

Usage:
  tex_bib.py main.tex --out work/refs.bib          # write the .bib, print a summary
  tex_bib.py main.tex --out work/refs.bib --json   # the same summary, machine-readable
  tex_bib.py main.tex --check work/refs.bib        # keys in the .tex against keys in the .bib
  tex_bib.py --self-test                           # the author parser, on the shapes it meets

Exit codes: 0 ok, 1 no bibliography found or the check failed, 2 bad usage.
"""
import argparse
import json
import os
import re
import sys

BIBITEM = re.compile(r"\\bibitem\s*(?:\[(?P<label>[^\]]*)\])?\s*\{(?P<key>[^}]*)\}")
ARXIV = re.compile(r"arXiv:\s*(\d{4}\.\d{4,5})(v\d+)?", re.I)
DOI = re.compile(r"\b(10\.\d{4,9}/[^\s,}]+)")
YEAR = re.compile(r"\((19|20)\d\d[a-z]?\)")
NAME = re.compile(r"([^,]+?),\s*((?:[A-Z]\.\s*)+)")
CONFERENCE = re.compile(
    r"conference|proceedings|workshop|symposium|ICLR|ICML|NeurIPS|NIPS|ACL|EMNLP|CVPR|ICCV|AAAI|KDD",
    re.I,
)


def strip_block(text):
    """The bibliography block, or the whole text when it is only a reference list."""
    start = text.find("\\begin{thebibliography}")
    if start >= 0:
        end = text.find("\\end{thebibliography}", start)
        text = text[start:end if end > start else len(text)]
    return text


def one_line(s):
    return re.sub(r"\s+", " ", s).strip()


def bib_escape(value):
    """Protect what BibTeX reads as syntax and keep the LaTeX it can carry."""
    value = value.replace("%", "\\%")
    return one_line(value)


def parse_authors(before_year):
    names = []
    for family, given in NAME.findall(before_year):
        # "Doe, A. and Roe, R." splits into "Doe" and "and Roe": the separator is not a
        # surname, and joining it again with " and " produced "and and" in the .bib.
        family = re.sub(r"^(?:and|&)\s+", "", family.strip().rstrip(",")).strip()
        given = one_line(given)
        if family:
            names.append(f"{family}, {given}".strip().rstrip(","))
    if names:
        return " and ".join(names)
    return one_line(before_year).rstrip(",")


def split_title(rest):
    """Title, then the remainder. A title ends at the first sentence break."""
    m = re.search(r"\.\s+", rest)
    if not m:
        return one_line(rest), ""
    return one_line(rest[: m.start()]), rest[m.end():]


def entry_from(key, label, raw):
    raw = one_line(raw)
    fields = {}
    warnings = []

    year_match = YEAR.search(raw)
    if year_match:
        year = year_match.group(0)[1:-1]
        fields["author"] = parse_authors(raw[: year_match.start()])
        rest = raw[year_match.end():].lstrip(" .")
    else:
        year = None
        rest = raw
        warnings.append("no (year) found, so authors and title could not be split")

    title, rest = split_title(rest)
    if title:
        fields["title"] = bib_escape(title)
    else:
        warnings.append("no title found")

    venue = ""
    vm = re.search(r"\\emph\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", rest)
    if vm:
        venue = vm.group(1)
        rest = rest[: vm.start()] + rest[vm.end():]

    acronym = ""
    am = re.search(r"\(([A-Z][A-Za-z]{2,10})\)", rest)
    if am:
        acronym = am.group(1)
        rest = rest[: am.start()] + rest[am.end():]

    # Volume(issue) and pages. A journal entry carries them whether or not the journal name
    # is emphasised, and they are the fields a citation audit checks hardest.
    vol = num = pages = ""
    pm = re.search(
        r"(?<![\w.])(?P<vol>\d{1,4})\s*(?:\((?P<num>[^)]{1,12})\))?\s*,\s*"
        r"(?P<pages>[A-Za-z]?\d{1,6}(?:\s*[-\u2013]\s*[A-Za-z]?\d{1,6})?|e\d{3,7})",
        rest,
    )
    if pm:
        vol = pm.group("vol")
        num = (pm.group("num") or "").strip()
        pages = pm.group("pages")
        rest = (rest[: pm.start()] + rest[pm.end():]).strip(" .,;")

    arxiv = ARXIV.search(raw)
    doi = DOI.search(raw)
    if arxiv:
        fields["eprint"] = arxiv.group(1)
        fields["archivePrefix"] = "arXiv"
    if doi:
        fields["doi"] = doi.group(1).rstrip(".")
    if year:
        fields["year"] = year

    # Identifiers are not part of the venue name, and a plain-text journal line usually ends
    # with one: "Journal of Things, 12(3), 45-67. doi:10.1000/xyz".
    rest = re.sub(r"\bdoi:\s*\S+", " ", rest, flags=re.I)
    rest = re.sub(r"https?://\S+", " ", rest)
    rest = re.sub(r"\barXiv:\s*\S+", " ", rest, flags=re.I)
    plain = re.sub(r"[,\s]+$", "", re.sub(r"\s+", " ", one_line(rest))).strip(" .,;")
    # A page range with no volume, which is how a conference paper is written.
    pp = re.search(r",\s*([A-Za-z]?\d{1,6}(?:\s*[-\u2013]\s*[A-Za-z]?\d{1,6})?)\s*\.?$", plain)
    if pp and not pages:
        pages = pp.group(1)
        plain = plain[: pp.start()].strip(" .,;")

    if CONFERENCE.search(venue) or (acronym and not venue):
        kind = "inproceedings"
        if venue:
            fields["booktitle"] = bib_escape(venue)
    elif venue:
        kind = "article"
        fields["journal"] = bib_escape(venue)
    elif plain and CONFERENCE.search(plain):
        kind = "inproceedings"
        fields["booktitle"] = bib_escape(re.sub(r"^In\s+", "", plain))
    elif plain and (vol or pages) and re.search(r"[A-Za-z]", plain):
        # No emphasis, but a volume or a page range: this is a journal reference written in
        # plain text. Without that evidence the name alone could be a publisher or a series,
        # so it stays misc rather than becoming an article with the wrong journal.
        kind = "article"
        fields["journal"] = bib_escape(plain)
    else:
        kind = "misc"
        if plain:
            warnings.append("no venue: %r was not recognised as a journal or a conference" % plain[:60])
    if vol:
        fields["volume"] = vol
    if num:
        fields["number"] = num
    if pages:
        fields["pages"] = pages
    if acronym and acronym not in fields.get("booktitle", ""):
        fields["note"] = acronym
    if label and not fields.get("author"):
        fields["author"] = bib_escape(label)

    return kind, fields, warnings


def to_bib(entries):
    out = []
    for kind, key, fields in entries:
        lines = [f"@{kind}{{{key},"]
        for name in ("author", "title", "journal", "booktitle", "volume", "number", "pages",
                     "year", "eprint", "archivePrefix", "doi", "note"):
            if fields.get(name):
                lines.append(f"  {name} = {{{fields[name]}}},")
        lines.append("}")
        out.append("\n".join(lines))
    return "\n\n".join(out) + "\n"


def parse(tex):
    body = strip_block(tex)
    marks = list(BIBITEM.finditer(body))
    entries = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        raw = body[m.end(): end]
        raw = raw.replace("\\end{thebibliography}", "")
        kind, fields, warnings = entry_from(m.group("key"), m.group("label"), raw)
        entries.append((kind, m.group("key"), fields, warnings))
    return entries


SELF_TEST = [
    ("two authors joined by and", "Doe, A. and Roe, R. ", "Doe, A. and Roe, R."),
    ("two authors separated by a comma", "Doe, A., Roe, R. ", "Doe, A. and Roe, R."),
    ("one author", "Smith, J. ", "Smith, J."),
    ("three authors joined by and", "Doe, A. and Roe, R. and Poe, E. ", "Doe, A. and Roe, R. and Poe, E."),
    ("no author of that shape is kept as written", "The Committee ", "The Committee"),
]

ENTRY_TEST = [
    ("a plain-text journal reference becomes an article",
     "Doe, A. (2019). A result. Journal of Things, 12(3), 45-67.",
     ("article", {"journal": "Journal of Things", "volume": "12", "number": "3", "pages": "45-67"})),
    ("an emphasised journal reference becomes an article",
     "Doe, A. (2019). A result. \\emph{Journal of Things}, 12(3), 45-67.",
     ("article", {"journal": "Journal of Things", "volume": "12", "number": "3", "pages": "45-67"})),
    ("a conference reference stays a conference paper",
     "Roe, R. (2018). Another result. In Proceedings of the 12th Conference, 1-9.",
     ("inproceedings", {"booktitle": "Proceedings of the 12th Conference", "pages": "1-9"})),
    ("a book with no volume or pages stays misc",
     "Poe, E. (2017). A book. MIT Press.",
     ("misc", {})),
]

def self_test():
    failed = 0
    for name, raw, (kind_want, fields_want) in ENTRY_TEST:
        kind, fields, _ = entry_from("k", "", raw)
        if kind != kind_want:
            failed += 1
            print("FAIL %s: kind %r, wanted %r" % (name, kind, kind_want))
        for k, v in fields_want.items():
            if fields.get(k) != v:
                failed += 1
                print("FAIL %s: %s is %r, wanted %r" % (name, k, fields.get(k), v))
    for name, given, want in SELF_TEST:
        got = parse_authors(given)
        if got != want:
            failed += 1
            print("FAIL %s: %r -> %r, wanted %r" % (name, given, got, want))
        if "and and" in got:
            failed += 1
            print("FAIL %s: doubled separator in %r" % (name, got))
    total = len(SELF_TEST) + len(ENTRY_TEST)
    print("%d/%d passed" % (total - failed, total))
    return 1 if failed else 0

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex", nargs="?")
    ap.add_argument("--out", help="write the .bib here")
    ap.add_argument("--check", help="a .bib to compare keys against the .tex")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    if a.self_test:
        return self_test()
    if not a.out and not a.check:
        print("give --out to write a .bib, or --check to compare one", file=sys.stderr)
        return 2
    if not os.path.exists(a.tex):
        print(f"no such file: {a.tex}", file=sys.stderr)
        return 2
    tex = open(a.tex, encoding="utf-8", errors="replace").read()
    parsed = parse(tex)
    if not parsed:
        print(f"{a.tex}: no \\bibitem found and no thebibliography block. "
              f"If the bibliography is in a separate .bib, hand that file to the engine instead.",
              file=sys.stderr)
        return 1

    if a.check:
        if not os.path.exists(a.check):
            print(f"no such file: {a.check}", file=sys.stderr)
            return 2
        bib_keys = set(re.findall(r"@\w+\{([^,]+),", open(a.check, encoding="utf-8").read()))
        tex_keys = {key for _k, key, _f, _w in parsed}
        missing = sorted(tex_keys - bib_keys)
        extra = sorted(bib_keys - tex_keys)
        for k in missing:
            print(f"MISSING  {k} is in the .tex and not in {a.check}")
        for k in extra:
            print(f"EXTRA    {k} is in {a.check} and not in the .tex")
        print(f"{len(tex_keys)} keys in the .tex, {len(bib_keys)} in {a.check}, "
              f"{len(missing)} missing, {len(extra)} extra")
        return 0 if not missing and not extra else 1

    entries = [(kind, key, fields) for kind, key, fields, _w in parsed]
    text = to_bib(entries)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(text)

    summary = [{"key": key, "type": kind,
                "title": fields.get("title", ""),
                "venue": fields.get("booktitle") or fields.get("journal") or "",
                "eprint": fields.get("eprint", ""),
                "warnings": w}
               for kind, key, fields, w in parsed]
    if a.json:
        print(json.dumps({"out": a.out, "count": len(summary), "entries": summary}, indent=2))
    else:
        print(f"wrote {a.out}: {len(summary)} entries")
        for row in summary:
            where = row["venue"] or (f"arXiv:{row['eprint']}" if row["eprint"] else "no venue")
            flag = f"  [{'; '.join(row['warnings'])}]" if row["warnings"] else ""
            print(f"  {row['key']:22} {row['type']:14} {where}{flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

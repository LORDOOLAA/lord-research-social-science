#!/usr/bin/env python3
"""figure-check: check a figure and its caption against a JSON card.

Reads the image for size and resolution, the source table for traceability,
and the caption for claims the data does not support.

Usage:
  python3 figcheck.py fig.card.json
  python3 figcheck.py fig.card.json --json
  python3 figcheck.py --blank > fig.card.json

Exit codes: 0 pass, 1 findings, 2 bad card.
"""
import argparse
import csv
import json
import math
import os
import re
import struct
import sys

RASTER = (".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".bmp")
VECTOR = (".svg", ".pdf", ".eps")
ERR_TYPES = ("none", "sd", "se", "sem", "ci95", "iqr", "range")
BAR_KINDS = ("bar", "column", "stacked")

BLANK = {
    "figure": "fig.png",
    "placed_width_in": 3.3,
    "kind": "bar",
    "axes": {"x": {"label": "", "unit": ""}, "y": {"label": "", "unit": ""}},
    "scale": {"y_min": 0, "y_max": None, "log_y": False, "twin_axis": False, "axis_break": False},
    "error_bars": {"type": "none", "definition": "", "n": None},
    "significance": {"test": "", "correction": "", "alpha": None},
    "caption": "",
    "source": {"file": "", "x": "", "y": "", "group": ""},
    "palette": [],
    "plotted": [],
}


# --------------------------------------------------------------- images ----

def png_info(path):
    with open(path, "rb") as fh:
        head = fh.read(8)
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w = h = dpi = None
        while True:
            raw = fh.read(8)
            if len(raw) < 8:
                break
            length, ctype = struct.unpack(">I4s", raw)
            data = fh.read(length)
            fh.read(4)
            if ctype == b"IHDR":
                w, h = struct.unpack(">II", data[:8])
            elif ctype == b"pHYs" and len(data) >= 9:
                px, py, unit = struct.unpack(">IIB", data[:9])
                if unit == 1 and px:
                    dpi = px * 0.0254
            elif ctype == b"IEND":
                break
    return {"width": w, "height": h, "dpi": dpi, "vector": False}


def jpeg_info(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        return None
    i, w, h, dpi = 2, None, None, None
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0xD9):
            i += 2
            continue
        seglen = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker == 0xE0 and data[i + 4:i + 9] == b"JFIF\x00":
            units = data[i + 11]
            xd = struct.unpack(">H", data[i + 12:i + 14])[0]
            if units == 1:
                dpi = float(xd)
            elif units == 2:
                dpi = xd * 2.54
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
        i += 2 + seglen
    return {"width": w, "height": h, "dpi": dpi, "vector": False}


def gif_info(path):
    with open(path, "rb") as fh:
        data = fh.read(10)
    if data[:3] != b"GIF":
        return None
    w, h = struct.unpack("<HH", data[6:10])
    return {"width": w, "height": h, "dpi": None, "vector": False}


def svg_info(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    w = h = None
    m = re.search(r"<svg[^>]*", text)
    tag = m.group(0) if m else ""
    wm = re.search(r'\bwidth\s*=\s*"([\d.]+)\s*(px|pt|in|mm|cm)?"', tag)
    hm = re.search(r'\bheight\s*=\s*"([\d.]+)\s*(px|pt|in|mm|cm)?"', tag)
    vb = re.search(r'viewBox\s*=\s*"([-\d.\s,]+)"', tag)
    def to_px(v, unit):
        v = float(v)
        return {"px": v, "pt": v * 96 / 72, "in": v * 96, "mm": v * 96 / 25.4, "cm": v * 96 / 2.54}.get(unit or "px", v)
    if wm:
        w = to_px(wm.group(1), wm.group(2))
    elif vb:
        parts = re.split(r"[\s,]+", vb.group(1).strip())
        if len(parts) == 4:
            w = float(parts[2])
    if hm:
        h = to_px(hm.group(1), hm.group(2))
    elif vb:
        parts = re.split(r"[\s,]+", vb.group(1).strip())
        if len(parts) == 4:
            h = float(parts[3])
    sizes = []
    for m in re.finditer(r'font-size\s*[:=]\s*"?([\d.]+)\s*(px|pt)?', text):
        val, unit = float(m.group(1)), (m.group(2) or "px")
        sizes.append(val * (0.75 if unit == "px" else 1.0))
    return {"width": w, "height": h, "dpi": None, "vector": True,
            "min_font_pt": min(sizes) if sizes else None, "has_text": "<text" in text}


def image_info(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".png":
            return png_info(path)
        if ext in (".jpg", ".jpeg"):
            return jpeg_info(path)
        if ext == ".gif":
            return gif_info(path)
        if ext == ".svg":
            return svg_info(path)
        if ext in VECTOR:
            return {"width": None, "height": None, "dpi": None, "vector": True}
    except (OSError, struct.error, ValueError):
        return None
    return None


# --------------------------------------------------------------- colour ----

CVD = {
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_to_xyz(rgb):
    r, g, b = (srgb_to_lin(c) for c in rgb)
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    return x, y, z


def lab(rgb):
    x, y, z = lin_to_xyz(rgb)
    xn, yn, zn = 0.95047, 1.0, 1.08883
    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x / xn), f(y / yn), f(z / zn)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def simulate(rgb, kind):
    r, g, b = (srgb_to_lin(c) for c in rgb)
    m = CVD[kind]
    out = []
    for row in m:
        v = row[0] * r + row[1] * g + row[2] * b
        v = max(0.0, min(1.0, v))
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        out.append(round(max(0.0, min(1.0, v)) * 255))
    return tuple(out)


def delta_e(a, b):
    la, lb = lab(a), lab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(la, lb)))


def lightness(rgb):
    return lab(rgb)[0]


# --------------------------------------------------------------- source ----

def load_source(path):
    """Return (header, rows) from a csv or tsv, or (None, numbers) from json."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".json":
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            nums = []
            def walk(n):
                if isinstance(n, dict):
                    for v in n.values():
                        walk(v)
                elif isinstance(n, list):
                    for v in n:
                        walk(v)
                elif isinstance(n, (int, float)) and not isinstance(n, bool):
                    nums.append(float(n))
            walk(data)
            return None, nums
        delim = "\t" if ext in (".tsv", ".tab") else ","
        with open(path, newline="", encoding="utf-8", errors="replace") as fh:
            rows = list(csv.reader(fh, delimiter=delim))
        if not rows:
            return None, []
        return [h.strip() for h in rows[0]], rows[1:]
    except (OSError, ValueError, csv.Error):
        return None, []


CONDITION_NOUNS = re.compile(r"^\s*(?:epochs?|steps?|seeds?|runs?|folds?|layers?|heads?|samples?|subjects?|participants?|patients?|images?|tokens?|batches?|iterations?|minutes?|hours?|seconds?|ms|s|days?|weeks?|months?|years?|times|shots|classes|bins)\b", re.I)


def numbers_in(text):
    out = []
    for m in re.finditer(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(%?)", text):
        out.append((float(m.group(1)), len(m.group(1).split(".")[1]) if "." in m.group(1) else 0,
                    bool(m.group(2)), m.start()))
    return out


def rounds_to(value, decimals, candidates, allow_ratio=False):
    eps = 0.5 * 10 ** (-decimals) + 1e-9
    for c in candidates:
        if abs(c - value) <= eps:
            return True
        if allow_ratio and abs(c - value / 100.0) <= eps / 100.0:
            return True
    return False


# --------------------------------------------------------------- checks ----

def check(card, base, opts):
    findings, notes = [], []

    def add(cid, sev, msg, fix):
        findings.append({"id": cid, "severity": sev, "message": msg, "fix": fix})

    axes = card.get("axes") or {}
    xax, yax = axes.get("x") or {}, axes.get("y") or {}
    scale = card.get("scale") or {}
    err = card.get("error_bars") or {}
    sig = card.get("significance") or {}
    cap = (card.get("caption") or "").strip()
    src = card.get("source") or {}
    kind = (card.get("kind") or "").lower()
    width_in = card.get("placed_width_in") or 3.3
    if not card.get("placed_width_in"):
        notes.append("placed_width_in not declared; assuming 3.3 in (single column)")

    # F01 axis labels
    missing = [n for n, ax in (("x", xax), ("y", yax)) if not (ax.get("label") or "").strip()]
    if missing:
        add("F01", "FIX", f"{', '.join(missing)} axis has no label",
            "label the axis with the quantity, then the unit: \"Accuracy (%)\"")

    # F02 units
    unit = (yax.get("unit") or "").strip()
    if not unit:
        add("F02", "FIX", "y axis has no unit",
            "state the unit in the axis label, or set \"unit\": \"dimensionless\" if it truly has none")
    elif unit.lower() in ("dimensionless", "1", "none", "-"):
        notes.append("y axis declared dimensionless")

    # F03 truncated baseline
    ymin = scale.get("y_min")
    if kind in BAR_KINDS and isinstance(ymin, (int, float)) and ymin > 0 and not scale.get("axis_break"):
        add("F03", "HOLD", f"y axis starts at {ymin:g} on a {kind} chart; bar length then encodes a ratio the data does not have",
            "start at zero, switch to a dot plot, or set axis_break and mark the break on the axis")

    # F04 log scale
    if scale.get("log_y") and "log" not in ((yax.get("label") or "") + " " + cap).lower():
        add("F04", "FIX", "log scale not labelled as log",
            "write \"log\" in the axis label or the caption")

    # F05 twin axis
    if scale.get("twin_axis"):
        add("F05", "FIX", "two value axes on one plot; the reader cannot tell which series follows which axis",
            "split into two panels, or normalise both series to one axis and say so")

    # F06 / F07 error bars
    etype = (err.get("type") or "none").lower()
    if etype not in ERR_TYPES:
        add("F06", "HOLD", f"error bar type '{etype}' is not one of {', '.join(ERR_TYPES)}",
            "declare the type: sd, se, sem, ci95, iqr or range")
    elif etype != "none":
        if not (err.get("definition") or "").strip():
            add("F06", "HOLD", f"error bars are drawn as {etype} with no definition",
                "say what the bar is in the caption: \"error bars are s.e.m. over 5 seeds\"")
        if not err.get("n"):
            add("F07", "FIX", "error bars drawn but n is not stated",
                "give n per point or per group in the caption")

    # F08 replicates with no dispersion
    header, rows = (None, [])
    if src.get("file"):
        path = os.path.join(base, src["file"])
        if os.path.exists(path):
            header, rows = load_source(path)
    if header and rows and etype == "none":
        gcol = src.get("group") or src.get("x")
        counts = {}
        if gcol and gcol in header:
            gi = header.index(gcol)
            for r in rows:
                if gi < len(r):
                    counts[r[gi]] = counts.get(r[gi], 0) + 1
            if counts and max(counts.values()) > 1:
                add("F08", "FIX",
                    f"source data has up to {max(counts.values())} rows per group but no dispersion is shown",
                    "plot the spread (s.d. or s.e.m.) or state in the caption that each point is a single run")
        else:
            notes.append("source has no group column; F08 skipped")

    # F09 significance
    if re.search(r"significant|p\s*[<=]\s*0?\.\d|\*{1,3}\s*$", cap, re.I) and not (sig.get("test") or "").strip():
        add("F09", "FIX", "significance is claimed but no test is named",
            "name the test and the correction in the caption, or drop the significance claim")

    # F10 resolution
    fig_path = os.path.join(base, card.get("figure") or "")
    info = image_info(fig_path) if card.get("figure") and os.path.exists(fig_path) else None
    if not card.get("figure"):
        add("F14", "FIX", "no figure file named in the card", "set \"figure\" to the image path")
    elif not os.path.exists(fig_path):
        add("F14", "HOLD", f"figure file not found: {card['figure']}", "fix the path in the card")
    elif info and not info["vector"]:
        if info.get("width"):
            dpi = info["width"] / float(width_in)
            if dpi < opts.min_dpi_hold:
                add("F10", "HOLD", f"{info['width']} px at {width_in:g} in is {dpi:.0f} dpi, below {opts.min_dpi_hold:.0f}",
                    "export at 600 dpi, or place it narrower")
            elif dpi < opts.min_dpi:
                add("F10", "FIX", f"{info['width']} px at {width_in:g} in is {dpi:.0f} dpi, below {opts.min_dpi:.0f}",
                    "export at 600 dpi, or place it narrower")
            if info.get("dpi") and info["dpi"] < opts.min_dpi * 0.75:
                notes.append(f"image metadata says {info['dpi']:.0f} dpi; effective resolution at placed width is {dpi:.0f} dpi")
        if info.get("min_font_pt") is None:
            notes.append("font size cannot be checked in a raster image; export SVG or PDF for F11")

    # F11 font size (vector only)
    if info and info.get("vector") and info.get("min_font_pt") is not None:
        if info["min_font_pt"] < opts.min_font_hold:
            add("F11", "HOLD", f"smallest text is {info['min_font_pt']:.1f} pt, below {opts.min_font_hold:g} pt",
                "raise the smallest label to at least 7 pt")
        elif info["min_font_pt"] < opts.min_font_pt:
            add("F11", "FIX", f"smallest text is {info['min_font_pt']:.1f} pt, below {opts.min_font_pt:g} pt",
                "raise the smallest label to at least 7 pt")

    # F12 colour
    pal = [p for p in (card.get("palette") or []) if re.fullmatch(r"#?[0-9a-fA-F]{3,6}", str(p).strip())]
    if len(pal) >= 2:
        worst = None
        for i in range(len(pal)):
            for j in range(i + 1, len(pal)):
                a, b = hex_to_rgb(pal[i]), hex_to_rgb(pal[j])
                normal = delta_e(a, b)
                for sim in CVD:
                    d = delta_e(simulate(a, sim), simulate(b, sim))
                    if worst is None or d < worst[0]:
                        worst = (d, pal[i], pal[j], sim)
                if normal < opts.min_delta_e and (worst is None or normal < worst[0]):
                    worst = (normal, pal[i], pal[j], "normal vision")
        if worst and worst[0] < opts.min_delta_e:
            add("F12", "FIX",
                f"{worst[1]} and {worst[2]} are {worst[0]:.1f} dE apart under {worst[3]} (threshold {opts.min_delta_e:g})",
                "separate the pair in lightness as well as hue, or use a colour-blind safe palette")
        lums = sorted((lightness(hex_to_rgb(p)), p) for p in pal)
        for k in range(len(lums) - 1):
            if lums[k + 1][0] - lums[k][0] < 10:
                add("F12", "FIX",
                    f"{lums[k][1]} and {lums[k + 1][1]} have nearly the same lightness (L* differs by {lums[k + 1][0] - lums[k][0]:.1f}); they merge in greyscale",
                    "vary lightness between series, not only hue")
                break
    elif not pal:
        notes.append("no palette declared; colour checks skipped")

    # F13 caption numbers
    if cap:
        nums = numbers_in(cap)
        candidates = []
        if header is not None:
            for r in rows:
                for cell in r:
                    try:
                        candidates.append(float(str(cell).replace(",", "")))
                    except ValueError:
                        pass
        else:
            candidates.extend(rows if isinstance(rows, list) else [])
        for p in card.get("plotted") or []:
            for key in ("y", "err"):
                for v in p.get(key) or []:
                    try:
                        candidates.append(float(v))
                    except (TypeError, ValueError):
                        pass
        group_counts = set()
        if header and rows and (src.get("group") or src.get("x")):
            gcol = src.get("group") or src.get("x")
            if gcol in header:
                gi = header.index(gcol)
                counts = {}
                for r in rows:
                    if gi < len(r):
                        counts[r[gi]] = counts.get(r[gi], 0) + 1
                group_counts = set(counts.values())
        skip_until = 0
        m = re.match(r"(?:Figure|Fig\.?)\s*(\d+)", cap)
        if m:
            skip_until = m.end()
        for val, dec, pct, off in nums:
            if off < skip_until:
                continue
            if not pct and 1900 <= val <= 2099 and dec == 0:
                continue
            if rounds_to(val, dec, candidates, allow_ratio=pct) or val in group_counts:
                continue
            if re.search(r"n\s*=\s*$", cap[max(0, off - 6):off]):
                continue
            if CONDITION_NOUNS.match(cap[off:].lstrip("0123456789.")[:18]):
                continue
            add("F13", "HOLD", f"caption says {val:g} but no such value is in the source data or the plotted values",
                "correct the caption, or add the value to the source table")

    # F14 traceability
    if not src.get("file"):
        add("F14", "FIX", "no source table named; a reader cannot trace the numbers to anything",
            "set source.file to the csv or json the figure was plotted from")
    elif not os.path.exists(os.path.join(base, src["file"])):
        add("F14", "HOLD", f"source file not found: {src['file']}", "fix the path, or ship the data with the paper")
    elif header is not None:
        for key in ("x", "y", "group"):
            col = src.get(key)
            if col and col not in header:
                add("F14", "HOLD", f"source column '{col}' ({key}) is not in {src['file']}",
                    "point the card at the right column")
        ycol = src.get("y")
        if ycol and ycol in header and card.get("plotted"):
            yi = header.index(ycol)
            vals = []
            for r in rows:
                if yi < len(r):
                    try:
                        vals.append(float(str(r[yi]).replace(",", "")))
                    except ValueError:
                        pass
            for p in card.get("plotted") or []:
                for v in p.get("y") or []:
                    try:
                        fv = float(v)
                    except (TypeError, ValueError):
                        continue
                    if vals and not any(abs(fv - x) <= 0.05 for x in vals):
                        add("F14", "HOLD",
                            f"plotted value {fv:g} for '{p.get('label', '?')}' is not in {src['file']} column {ycol}",
                            "replot from the current table, or correct the table")
                        break

    # F15 caption quality
    if not cap:
        add("F15", "FIX", "no caption", "write one sentence saying what the figure shows and over what")
    else:
        bare = re.fullmatch(r"(?:Figure|Fig\.?)\s*\d+[.:]?\s*(?:bar|line|scatter|box|pie|chart|graph|plot|histogram)?\s*(?:chart|graph|plot)?\s*\.?", cap, re.I)
        if bare:
            add("F15", "FIX", "caption names the figure type and nothing else",
                "state the finding: what the reader should see in this figure")
        elif len(cap) < 40:
            add("F15", "FIX", f"caption is {len(cap)} characters, too short to carry a finding and the conditions",
                "say what is shown, on what data, with what dispersion")

    return findings, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a figure and caption against a JSON card.")
    ap.add_argument("card", nargs="?")
    ap.add_argument("--blank", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-dpi", type=float, default=300)
    ap.add_argument("--min-dpi-hold", type=float, default=150)
    ap.add_argument("--min-font-pt", type=float, default=7)
    ap.add_argument("--min-font-hold", type=float, default=5)
    ap.add_argument("--min-delta-e", type=float, default=20)
    args = ap.parse_args(argv)

    if args.blank:
        print(json.dumps(BLANK, indent=2))
        return 0
    if not args.card:
        ap.error("give a card path, or --blank")

    try:
        with open(args.card, encoding="utf-8") as fh:
            card = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"cannot read card: {exc}", file=sys.stderr)
        return 2

    base = os.path.dirname(os.path.abspath(args.card))
    findings, notes = check(card, base, args)
    holds = [f for f in findings if f["severity"] == "HOLD"]
    fixes = [f for f in findings if f["severity"] == "FIX"]
    gate = "HOLD" if holds else ("FIX" if fixes else "PASS")

    if args.json:
        print(json.dumps({"card": args.card, "gate": gate, "findings": findings, "notes": notes}, indent=2))
    else:
        print(f"{args.card}")
        for f in sorted(findings, key=lambda x: (x["severity"] != "HOLD", x["id"])):
            print(f"  {f['severity']:<4} {f['id']}  {f['message']}")
            print(f"            Fix: {f['fix']}")
        for n in notes:
            print(f"  note: {n}")
        print(f"gate: {gate} ({len(holds)} hold, {len(fixes)} fix)")
    return 0 if gate == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

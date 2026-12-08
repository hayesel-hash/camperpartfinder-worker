"""Cummins Onan "GENERATOR GREEN LABEL PARTS REFERENCE GUIDE" (bulletin 5544159 / F-1061, Rev. 9/20, 2 pages).

Table: Brand / Model | Spec | Oil Filter | Oil Capacity | Air Filter | Fuel Filter | Glow/Spark Plug | Maintenance Kit,
with family heading lines ("Onan QG 2800 Series, ...") between groups of model rows.  Most numbers carry a superscript
service-interval letter (140-2105^C: A = 50 h ... I = 500 h).  Larry's rule (8 Dec 2026): the letter is stripped by
FONT SIZE only (number spans are 8 pt, letters 4.7 pt); a cell whose letter is printed at full size ("147-0860I" + "I")
is held, never trimmed.  Numbers must have an Onan shape (NNN-NNNN, NNN-NNNN-NN, A0NNXNNN); other shapes are held
("122-08004", which may be 122-0800 with note 4 run on - never corrected).  Generator models are description /
fitment only.  A number printed in two different columns is held.

Pass A: pymupdf dict spans.  Pass B: pdfplumber chars (size, x, baseline) joined into runs of one size.  Cells go to
the column whose header centre is nearest; rows are baselines.  Only (number, column, model) triples both passes give
are kept.
usage: python3 -I onan_green_label.py <pdf> <out.json>
"""
import collections
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

COLS = ["Brand / Model", "Spec", "Oil Filter", "Oil Capacity", "Air Filter", "Fuel Filter", "Glow/Spark Plug", "Maintenance Kit"]
NAMES = {"Oil Filter": "Oil filter", "Air Filter": "Air filter", "Fuel Filter": "Fuel filter",
         "Glow/Spark Plug": "Glow / spark plug", "Maintenance Kit": "Maintenance kit"}
ONAN = re.compile(r"^(\d{3}-\d{4}(-\d{2})?|A0\d{2}[A-Z]\d{3})$")
NUMLIKE = re.compile(r"^(\d{3}-\d{3,}|A0\d{2}[A-Z]\d{3})")
BIG, SMALL = 7.0, 6.0


def header_centres(cells):
    """cells: list of (x0, x1, y, text) of full-size text.  The header row is the line holding 'Brand / Model'."""
    hy = next(c[2] for c in cells if c[3].startswith("Brand / Model"))
    hdr = [c for c in cells if -6 <= c[2] - hy <= 6]
    cen = {}
    for name in COLS:
        first = name.split()[0].rstrip("/")
        cand = [c for c in hdr if c[3].startswith(name) or (name == "Maintenance Kit" and c[3].startswith("Maintenance"))
                or (name == "Glow/Spark Plug" and c[3].startswith("Glow")) or c[3] == first]
        c = min(cand, key=lambda c: c[2])
        cen[name] = (c[0] + c[1]) / 2
    return hy, cen


def table_rows(cells, sups):
    """cells: full-size runs (x0, x1, y, text); sups: superscript runs (x0, x1, y, text).
    Returns list of dicts {model, spec, family, cells: {col: (text, sup_after)}} in page order."""
    hy, cen = header_centres(cells)
    stop = min([c[2] for c in cells if c[3].startswith(("OIL AND SERVICE", "NOTES"))] + [10 ** 6])
    body = [c for c in cells if hy + 12 < c[2] < stop]
    lines = collections.defaultdict(list)
    for c in body:
        lines[round(c[2] / 3)].append(c)
    out, family = [], None
    for key in sorted(lines):
        cs = sorted(lines[key], key=lambda c: c[0])
        if len(cs) == 1 and cs[0][1] - cs[0][0] > 150:
            family = cs[0][3].strip()
            continue
        row = {}
        for x0, x1, y, t in cs:
            col = min(COLS, key=lambda n: abs((x0 + x1) / 2 - cen[n]))
            sup = "".join(s[3] for s in sups if abs(s[2] - y) < 3 and 0 <= s[0] - x1 < 2.5)
            row.setdefault(col, []).append((t.strip(), sup.strip()))
        out.append({"family": family, "row": row, "y": round(cs[0][2], 1)})
    # a model name printed on two lines ("NH Power Drawer" / "9000") leaves model-only lines around a row with no model
    keep = []
    for r in out:
        if r["row"] and set(r["row"]) == {"Brand / Model"}:
            continue
        if "Brand / Model" not in r["row"]:
            parts = sorted([o for o in out if set(o["row"]) == {"Brand / Model"} and abs(o["y"] - r["y"]) < 9],
                           key=lambda o: o["y"])
            if parts:
                r["row"]["Brand / Model"] = [(" ".join(t for o in parts for t, _ in o["row"]["Brand / Model"]), "")]
        keep.append(r)
    return keep


def pass_a(page):
    cells, sups = [], []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if not s["text"].strip():
                    continue
                x0, y0, x1, y1 = s["bbox"]
                (cells if s["size"] >= BIG else sups).append((x0, x1, y1 - 2 if s["size"] >= BIG else y1 - 1, s["text"]))
    # pymupdf gives a superscript a slightly different baseline: compare by line bottom of the 8 pt run
    return cells, sups


def pass_b(ppage):
    chars = sorted(ppage.chars, key=lambda c: (round(c["bottom"]), c["x0"]))
    runs = []
    for c in chars:
        big = c["size"] >= BIG
        if runs and runs[-1]["big"] == big and abs(runs[-1]["bottom"] - c["bottom"]) < 1.5 and c["x0"] - runs[-1]["x1"] < 6:
            r = runs[-1]
            if c["x0"] - r["x1"] > 1.2 and c["text"] != " ":
                r["text"] += " "
            r["text"] += c["text"]; r["x1"] = c["x1"]
        else:
            runs.append({"big": big, "x0": c["x0"], "x1": c["x1"], "bottom": c["bottom"], "text": c["text"]})
    cells = [(r["x0"], r["x1"], r["bottom"] - 2, " ".join(r["text"].split())) for r in runs if r["big"] and r["text"].strip()]
    sups = [(r["x0"], r["x1"], r["bottom"] - 1, r["text"].strip()) for r in runs if not r["big"] and r["text"].strip()]
    return cells, sups


def triples(rows):
    """(number, column, model label) for every number-like cell; holds for cells that are not clean."""
    got, holds = [], []
    for r in rows:
        row = r["row"]
        model = " ".join(t for t, _ in row.get("Brand / Model", []))
        spec = " ".join(t for t, _ in row.get("Spec", []))
        label = f"{model} spec {spec}".strip()
        for col in NAMES:
            for t, sup in row.get(col, []):
                if t in ("-", "") or not NUMLIKE.match(t):
                    continue
                if not ONAN.match(t):
                    holds.append((t, col, label, f"not an Onan number shape as printed (superscript '{sup}')"))
                    continue
                if sup and not re.match(r"^[A-I]{1,2}$", sup):
                    holds.append((t, col, label, f"unexpected superscript '{sup}'"))
                    continue
                if col == "Fuel Filter" and t.startswith("167-"):
                    # NH RV rows print 167-0241 / 167-0272 (spark-plug numbers elsewhere in the guide) under Fuel Filter:
                    # possibly a shifted column - held, never moved
                    holds.append((t, col, label, "167- number printed in the Fuel Filter column (glow / spark plug numbers elsewhere)"))
                    continue
                got.append((t, col, label, r["family"] or ""))
    return got, holds


def read(pdf):
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    A, B, holds = [], [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            ca, sa = pass_a(page)
            ga, ha = triples(table_rows(ca, sa))
            cb, sb = pass_b(pl.pages[i])
            gb, hb = triples(table_rows(cb, sb))
            A += [(i + 1,) + g for g in ga]
            B += [(i + 1,) + g for g in gb]
            holds += [(i + 1,) + h for h in ha if (h[0], h[1]) in {(x[0], x[1]) for x in hb}]
            holds += [(i + 1,) + h for h in hb if (h[0], h[1]) not in {(x[0], x[1]) for x in ha}]
    sa_, sb_ = set(A), set(B)
    agree = sorted(sa_ & sb_)
    diffs = {"a_only": sorted(sa_ - sb_), "b_only": sorted(sb_ - sa_)}
    return doc.page_count, agree, diffs, holds


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    pages, agree, diffs, holds = read(pdf)
    by = collections.defaultdict(lambda: {"cols": set(), "models": [], "pages": set()})
    for pg, num, col, label, fam in agree:
        e = by[num]; e["cols"].add(col); e["pages"].add(pg)
        short = label.replace(" spec ", " ")
        if short not in e["models"]:
            e["models"].append(short)
    lines, held = [], [list(h) for h in holds]
    for num in sorted(by, key=lambda n: (min(by[n]["pages"]), n)):
        e = by[num]
        if len(e["cols"]) > 1:
            held.append([min(e["pages"]), num, "/".join(sorted(e["cols"])), "", "printed in two columns"])
            continue
        col = next(iter(e["cols"]))
        models = ", ".join(e["models"])
        d = f"{NAMES[col]} (Onan Green Label; used on generator models: {models})"
        if len(d) > 200:
            d = d[:196].rsplit(",", 1)[0] + " ...)"
        lines.append(f"{min(e['pages'])}|{len(lines) + 1}|{num}|{d}|0")
    out = {"doc": sha, "pages": pages, "agree": not diffs["a_only"] and not diffs["b_only"] and bool(lines),
           "diffs": diffs, "held": held, "numbers": len(lines),
           "sections": {"0": "Onan generator Green Label parts reference guide (Cummins bulletin 5544159, Rev. 9/20): oil / air / fuel filters, glow / spark plugs, maintenance kits by generator model and spec"},
           "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "numbers": len(lines), "held": held,
                      "a_only": diffs["a_only"][:5], "b_only": diffs["b_only"][:5]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])

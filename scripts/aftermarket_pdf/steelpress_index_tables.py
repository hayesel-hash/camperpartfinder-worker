"""Steelpress (SPP) "Numbered Coupling Heads Catalogue" INDEX tables (2016 edition, printed pp 22-33).

Each product page is a ruled table: PARAMETRY / PARAMETERS (rotated "D=.. kN S=.. kg DMC=.. kg") |
KORPUS / HOUSING (rotated "STAL / STEEL" or "ODLEW / CAST") | WYMIARY / DIMENSIONS (A, B, ØD1, ØD2, C, L in mm) |
INDEX / INDEX (one column per lever type, header "dźwignia stalowa" ...) | RYSUNEK / DRAWING.
Dimension and parameter cells are often merged over several rows, so every value is read from the cell band
between the horizontal rules above and below the row in that column.

Pass A: pymupdf words + drawing rules. Pass B: pdfplumber words (rotated words come back reversed and are
turned round) + pdfplumber lines / rect edges. A square-profile drawbar is printed with a drawn square-slash
glyph (vector, not text) in the A cell; it is written "□". Only rows on which both passes give the same
number and description are kept.

Usage: steelpress_index_tables.py <pdf> [--pages 6-16] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^(?:ZSK|BC)-[0-9A-Z.]+-\d\d-\d\d$")
DIMS = ["A", "B", "ØD1", "ØD2", "C", "L"]
LEVERS = {
    "dźwignia stalowa": "steel lever",
    "dźwignia stalowa z wbudowanym zamkiem": "steel lever with built-in lock",
    "dźwignia odlewana z nakładką": "cast lever with cover",
    "dźwignia odlewana": "cast lever",
}
HOUSING = {"STAL / STEEL": "steel housing", "ODLEW / CAST": "cast housing"}


# ---------------------------------------------------------------- page extraction (two independent passes)
def page_a(page) -> dict:
    words = []
    for b in page.get_text("rawdict")["blocks"]:
        for ln in b.get("lines", []):
            up = abs(ln["dir"][0]) > 0.5
            cur = []
            chars = [c for sp in ln["spans"] for c in sp["chars"]] + [None]
            for c in chars:
                if c is None or not c["c"].strip():
                    if cur:
                        xs = [q["bbox"] for q in cur]
                        words.append({"x0": min(q[0] for q in xs), "y0": min(q[1] for q in xs),
                                      "x1": max(q[2] for q in xs), "y1": max(q[3] for q in xs),
                                      "t": "".join(q["c"] for q in cur), "up": up})
                    cur = []
                else:
                    cur.append(c)
    hl, squares = [], []
    for d in page.get_drawings():
        r = d["rect"]
        for it in d["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.6 and abs(it[1].x - it[2].x) > 10:
                hl.append((min(it[1].x, it[2].x), max(it[1].x, it[2].x), it[1].y))
            elif it[0] == "re":
                rr = it[1]
                if rr.width > 10:
                    hl.append((rr.x0, rr.x1, rr.y0))
                    hl.append((rr.x0, rr.x1, rr.y1))
        if 3.5 < r.width < 6.5 and 3.5 < r.height < 6.5:
            squares.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return {"words": words, "hl": hl, "squares": squares, "rot_order": "a"}


def page_b(page) -> dict:
    words = []
    for w in page.extract_words(extra_attrs=["upright"]):
        t = w["text"] if w["upright"] else w["text"][::-1]
        words.append({"x0": w["x0"], "y0": w["top"], "x1": w["x1"], "y1": w["bottom"], "t": t, "up": w["upright"]})
    hl = []
    for ln in page.lines + page.curves:
        if abs(ln["top"] - ln["bottom"]) < 0.6 and ln["x1"] - ln["x0"] > 10:
            hl.append((ln["x0"], ln["x1"], ln["top"]))
    for rc in page.rects:
        if rc["x1"] - rc["x0"] > 10:
            hl.append((rc["x0"], rc["x1"], rc["top"]))
            hl.append((rc["x0"], rc["x1"], rc["bottom"]))
    squares = []
    for c in page.curves + page.rects:
        w, h = c["x1"] - c["x0"], c["bottom"] - c["top"]
        if 3.5 < w < 6.5 and 3.5 < h < 6.5:
            squares.append(((c["x0"] + c["x1"]) / 2, (c["top"] + c["bottom"]) / 2))
    # diagonal-plus-square glyph: pdfplumber reports the square sides as lines; collect 4-6 pt boxes from lines
    segs = [ln for ln in page.lines if max(ln["x1"] - ln["x0"], ln["bottom"] - ln["top"]) < 7]
    for ln in segs:
        if 3.5 < ln["x1"] - ln["x0"] < 6.5 and 3.5 < ln["bottom"] - ln["top"] < 6.5:  # the slash
            squares.append(((ln["x0"] + ln["x1"]) / 2, (ln["top"] + ln["bottom"]) / 2))
    return {"words": words, "hl": hl, "squares": squares, "rot_order": "b"}


# ---------------------------------------------------------------- shared assembly
def cx(w):
    return (w["x0"] + w["x1"]) / 2


def cy(w):
    return (w["y0"] + w["y1"]) / 2


def band(hl, x, y, top_limit):
    above = [r[2] for r in hl if r[0] - 0.5 <= x <= r[1] + 0.5 and top_limit < r[2] < y - 1]
    below = [r[2] for r in hl if r[0] - 0.5 <= x <= r[1] + 0.5 and r[2] > y + 1]
    return (max(above) if above else top_limit, min(below) if below else 1e9)


def rotated_text(words, x0, x1, ylo, yhi):
    ws = [w for w in words if not w["up"] and x0 <= cx(w) <= x1 and ylo <= cy(w) <= yhi]
    ws.sort(key=lambda w: -cy(w))  # rotated 90° anticlockwise: read bottom to top
    return " ".join(w["t"] for w in ws)


def assemble(pg: dict, pno: int) -> list[dict]:
    for w in pg["words"]:
        w["t"] = w["t"].replace("\uf0b8", "÷")  # Symbol-font divide sign (PUA U+F0B8), printed "47÷54"
    words = pg["words"]
    up = [w for w in words if w["up"]]
    title_ws = sorted([w for w in up if w["y1"] < 35], key=lambda w: w["x0"])
    title = " ".join(w["t"] for w in title_ws)
    family = re.split(r"\s*/?\s*GŁOWICE", title)[0].strip(" /") if "GŁOWICE" in title else ""
    hdr = {w["t"]: w for w in up if w["t"] in DIMS and 85 < cy(w) < 100}
    if not family or not all(d in hdr for d in ("A", "L")):
        return []
    header_bottom = max(w["y1"] for w in hdr.values()) + 6
    # lever columns from the first header line ("dźwignia ...") right of L
    lx = hdr["L"]["x1"] + 3
    hband = [w for w in up if 60 < cy(w) < 90 and w["x0"] > lx and w["t"] not in ("RYSUNEK", "/", "DRAWING")]
    first_y = min((cy(w) for w in hband if w["t"] == "dźwignia"), default=None)
    if first_y is None:
        return []
    line1 = sorted([w for w in hband if abs(cy(w) - first_y) < 2], key=lambda w: w["x0"])
    cols, cur = [], [line1[0]]
    for w in line1[1:]:
        if w["x0"] - cur[-1]["x1"] > 8:
            cols.append(cur)
            cur = [w]
        else:
            cur.append(w)
    cols.append(cur)
    spans = [(c[0]["x0"], c[-1]["x1"]) for c in cols]
    labels = []
    for a, b in spans:
        ws = sorted([w for w in hband if a - 10 <= cx(w) <= b + 10], key=lambda w: (round(cy(w)), w["x0"]))
        labels.append(" ".join(w["t"] for w in ws))
    a_x = cx(hdr["A"])
    par_x = (min((w["x0"] for w in words if not w["up"] and w["x1"] < a_x - 12), default=40))
    rows = []
    for w in up:
        if not CODE.match(w["t"]):
            continue
        c = cx(w)
        k = min(range(len(spans)), key=lambda i: abs((spans[i][0] + spans[i][1]) / 2 - c))
        if abs((spans[k][0] + spans[k][1]) / 2 - c) > 30:
            continue  # caption ("... + ZESTAW 2") outside the INDEX columns
        y = cy(w)
        # extras printed in the same index cell (e.g. "+ SD")
        lo, hi = band(pg["hl"], c, y, header_bottom)
        extra = sorted([v for v in up if v is not w and spans[k][0] - 12 <= cx(v) <= spans[k][1] + 12
                        and lo < cy(v) < hi], key=lambda v: (round(cy(v)), v["x0"]))
        if any(CODE.match(v["t"]) for v in extra):
            continue
        dims = []
        for d in DIMS:
            if d not in hdr:
                continue
            x = cx(hdr[d])
            lo, hi = band(pg["hl"], x, y, header_bottom)
            cell = sorted([v for v in up if abs(cx(v) - x) < 9 and lo < cy(v) < hi],
                          key=lambda v: (round(cy(v)), v["x0"]))
            val = "".join(v["t"] for v in cell)
            if d == "A" and val and not val.startswith("Ø") and val != "V":
                if any(abs(sx - x) < 6 and lo < sy < hi for sx, sy in pg["squares"]):
                    val = "□" + val
            if val:
                dims.append(f"{d} {val}" + (" mm" if re.search(r"\d", val) else ""))
        lo, hi = band(pg["hl"], par_x + 4, y, header_bottom)
        params = rotated_text(words, par_x - 2, par_x + 12, lo, hi)
        hx = (par_x + 12 + a_x - 8) / 2
        lo2, hi2 = band(pg["hl"], hx, y, header_bottom)
        housing = rotated_text(words, par_x + 14, a_x - 8, lo2, hi2)
        lever = labels[k]
        desc = "Coupling head " + family + ", " + LEVERS.get(lever, lever) + f" ({lever})"
        desc += ", " + HOUSING.get(housing, housing or "housing not printed")
        if dims:
            desc += "; " + ", ".join(dims)
        if params:
            desc += "; " + re.sub(r"\s+", " ", params)
        if extra:
            desc += "; printed with " + " ".join(v["t"] for v in extra)
        rows.append({"page": pno, "number": w["t"], "description": desc, "section": family + " coupling heads",
                     "y": round(y, 1)})
    rows.sort(key=lambda r: (r["y"], r["number"]))
    return rows


def read(pdf: str, pages: set[int] | None = None) -> dict:
    da = pymupdf.open(pdf)
    out_a, out_b = [], []
    with pdfplumber.open(pdf) as db:
        for i in range(da.page_count):
            if pages and i + 1 not in pages:
                continue
            out_a += assemble(page_a(da[i]), i + 1)
            out_b += assemble(page_b(db.pages[i]), i + 1)
    return compare(out_a, out_b)


def _keyed(rows):
    seen, out = {}, {}
    for r in sorted(rows, key=lambda r: (r["page"], r["y"])):
        k = (r["page"], r["number"])
        seen[k] = seen.get(k, 0) + 1
        out[k + (seen[k],)] = r
    return out


def compare(a, b) -> dict:
    """Rows are keyed by page, number and occurrence on the page (a code printed twice, e.g. once
    "+ AD-01", is two rows). A number is loadable only if every occurrence agrees in both passes;
    of several agreeing occurrences the one printed without an extra ("+ AD-01") is kept."""
    ka, kb = _keyed(a), _keyed(b)
    agree, differ = [], []
    for k in sorted(set(ka) | set(kb)):
        ra, rb = ka.get(k), kb.get(k)
        if ra and rb and ra["description"] == rb["description"]:
            agree.append({kk: ra[kk] for kk in ("page", "number", "description", "section")})
        else:
            differ.append({"key": list(k), "a": ra and ra["description"], "b": rb and rb["description"]})
    bad = {d["key"][1] for d in differ}
    load, held = {}, []
    for r in agree:
        if "[in]" in r["description"]:
            held.append({"number": r["number"], "reason": "inch-dimension table (header units are not mm)"})
            continue
        if r["number"] in bad:
            held.append({"number": r["number"], "reason": "another printed occurrence not read the same by both passes"})
            continue
        load.setdefault(r["number"], []).append(r)
    rows = []
    for num, rs in load.items():
        plain = [r for r in rs if "printed with" not in r["description"]]
        if len(rs) == 1:
            rows.append(rs[0])
        elif len(plain) == 1:
            rows.append(plain[0])
        else:
            held.append({"number": num, "reason": f"printed {len(rs)} times with no single plain row"})
    return {"agree": agree, "differ": differ, "load": rows, "held": held, "n_a": len(a), "n_b": len(b)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pages")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    pages = None
    if args.pages:
        lo, hi = args.pages.split("-")
        pages = set(range(int(lo), int(hi) + 1))
    res = read(args.pdf, pages)
    if args.json:
        with open(args.json, "w") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"pass A {res['n_a']} pass B {res['n_b']} agree {len(res['agree'])} differ {len(res['differ'])} "
          f"load {len(res['load'])} held {len(res['held'])}")
    for d in res["differ"][:40]:
        print("DIFF", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())


def render_check(pdf: str, rows: list[dict], dpi: int = 400) -> list[dict]:
    """Re-read every loaded number by tesseract from a 400 dpi crop of its page; returns mismatches."""
    import io
    import os

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tess_cli
    from PIL import Image

    tess = tess_cli.load()
    doc = pymupdf.open(pdf)
    bad = []
    for r in rows:
        page = doc[r["page"] - 1]
        got = []
        for rect in page.search_for(r["number"]):
            clip = pymupdf.Rect(rect.x0 - 2, rect.y0 - 2, rect.x1 + 2, rect.y1 + 2)
            img = Image.open(io.BytesIO(page.get_pixmap(dpi=dpi, clip=clip).tobytes("png")))
            got.append(tess.image_to_string(
                img, config="--psm 7 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-").strip())
        r["ocr"] = got
        if r["number"] not in got:
            bad.append(r)
    return bad

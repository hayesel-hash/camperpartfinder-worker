"""Valterra RV Electrical & Lighting catalogue 2020 ("Diamond, Division of Valterra Products"): product-tile pages
(LED bulbs, fixtures). Companion of valterra_diamond_lists.py, which reads the list pages.

A tile row sits under a blue band (filled rectangle, white text, e.g. "LED 1004, 1076"); each tile has a title
(Futura-CondensedBold ~10 pt), attribute lines (Futura-CondensedMedium, "215 Lumen / .09 Amps") and boxes of

  Daylight 5500K      <- colour label (Futura-CondensedExtraBold), straight above
  2 Pack              <- pack label (Futura-BoldOblique "<n> Pack"), straight above
  DG72623VP           <- number

Name = "<band text> - <tile title> - <attributes> - <colour> - <pack>" as printed. The band text is cut before
"Also use for ..." (lamp-base fitment, not identity; never a link). Red "NEW SMD Technology" lines are left out.
A number is held when its pack or colour label is not straight above it, when no blue band covers it, or when no
tile title sits between the band and its colour label in its column.

Pass A: pymupdf spans + get_drawings() band rectangles. Pass B: pdfplumber words merged into phrases by font and
text-matrix baseline + pdfplumber rects. Rows are kept only when both passes give the same name.

usage: python3 -I valterra_diamond_tiles.py <pdf> [first_page last_page]   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^DG[A-Z0-9]{2,}$")
PACK = re.compile(r"^\d+\s*Pack$")
BAND_RGB = (0.0, 0.479, 0.756)
BAND_CMYK_2021 = (0.9, 0.45, 0.0, 0.0)   # RV Aftermarket Catalogue 2021 Diamond pages: pdfplumber sees the band as CMYK


def norm(s: str) -> str:
    return " ".join(s.replace("\xad", "").replace("\t", " ").split())


def kind_of(font: str, size: float, red: bool, text: str) -> str:
    t = text.strip()
    if NUM.match(t):
        return "num"
    if red:
        return "red"
    if "BoldOblique" in font and PACK.match(t):
        return "pack"
    if "CondensedExtraBol" in font:
        return "colour"
    if "CondensedBold" in font and 9.5 <= size <= 10.6:
        return "title"
    if "CondensedMedium" in font:
        return "attr"
    return "other"


def cols_from(xs: list[float]) -> list[float]:
    cols = []
    for x in sorted(xs):
        if not cols or x - cols[-1] > 60:
            cols.append(x)
    return cols


def col_range(x: float, cols: list[float]) -> tuple[float, float]:
    k = max((i for i, c in enumerate(cols) if x + 8 >= c), default=0)
    return cols[k] - 8, (cols[k + 1] - 8 if k + 1 < len(cols) else 1e9)


def assemble(ph: list[dict], bands: list[tuple], page: int) -> dict:
    """ph: {x, x1, y (baseline), kind, text}; bands: (x0, y0, x1, y1, text)."""
    out = {}
    cols = cols_from([p["x"] for p in ph if p["kind"] == "title"])
    if not cols:
        return out
    for n in (p for p in ph if p["kind"] == "num"):
        num = n["text"].strip()
        pk = [p for p in ph if p["kind"] == "pack" and abs(p["x"] - n["x"]) <= 6 and 0 < n["y"] - p["y"] <= 16]
        if not pk:
            out[num] = {"hold": "no pack label straight above"}
            continue
        pack = max(pk, key=lambda p: p["y"])
        cl = [p for p in ph if p["kind"] == "colour" and abs(p["x"] - n["x"]) <= 6 and 0 < pack["y"] - p["y"] <= 70]
        if not cl:
            out[num] = {"hold": "no colour label straight above"}
            continue
        colour = max(cl, key=lambda p: p["y"])
        bd = [b for b in bands if b[0] - 4 <= n["x"] <= b[2] and b[3] <= colour["y"]]
        if not bd:
            out[num] = {"hold": "no blue band above"}
            continue
        band = max(bd, key=lambda b: b[3])
        lo, hi = col_range(n["x"], cols)
        mine = [p for p in ph if lo <= p["x"] < hi and band[3] < p["y"] < colour["y"]]
        titles = sorted((p for p in mine if p["kind"] == "title"), key=lambda p: p["y"])
        if not titles:
            out[num] = {"hold": "no tile title between band and colour label"}
            continue
        # nearest title above the colour label, plus title lines stacked directly above it
        group = [titles[-1]]
        for t in reversed(titles[:-1]):
            if group[0]["y"] - t["y"] <= 12:
                group.insert(0, t)
            else:
                break
        boxes_after = [p for p in mine if p["kind"] in ("num", "pack", "colour") and p["y"] > group[-1]["y"]
                       and lo <= p["x"] < hi]
        attr_end = min([p["y"] for p in boxes_after] + [colour["y"]])
        attrs = [p["text"] for p in sorted(mine, key=lambda p: (p["y"], p["x"]))
                 if p["kind"] == "attr" and group[-1]["y"] < p["y"] < attr_end]
        # pdfplumber splits the letter-spaced band text into single letters: allow spaces inside "Also use for"
        band_text = re.split(r"\s*-?\s*" + r"\s*".join("Alsousefor"), band[4])[0].strip(" -")
        title = norm(" ".join(t["text"] for t in group))
        attr = norm(" ".join(attrs))
        parts = [band_text, title] + ([attr] if attr else []) + [norm(colour["text"]), norm(pack["text"])]
        name = " - ".join(norm(x) for x in parts)
        if num in out and out[num].get("description") not in (None, name):
            out[num] = {"hold": "printed with two names"}
        else:
            out[num] = {"page": page, "number": num, "section": band_text, "description": name}
    return out


def near_rgb(c, ref, tol=0.03) -> bool:
    return isinstance(c, (tuple, list)) and len(c) == 3 and all(abs(a - b) <= tol for a, b in zip(c, ref))


def pass_a(page, pno: int) -> dict:
    bands = []
    for dr in page.get_drawings():
        r = dr["rect"]
        if near_rgb(dr.get("fill"), BAND_RGB) and 8 < r.height < 30 and r.width > 60:
            bands.append([r.x0, r.y0, r.x1, r.y1])
    ph = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if not s["text"].strip():
                    continue
                x0, y0, x1, y1 = s["bbox"]
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                band = next((bd for bd in bands if bd[0] <= cx <= bd[2] and bd[1] <= cy <= bd[3]), None)
                if band is not None:
                    band.append((x0, norm(s["text"])))
                    continue
                red = s["color"] in (0xED1D24, 0xE4173E)   # 2020 / 2021 red
                ph.append({"x": x0, "x1": x1, "y": s["origin"][1], "text": norm(s["text"]),
                           "kind": kind_of(s["font"], s["size"], red, s["text"])})
    bt = [(b[0], b[1], b[2], b[3], norm(" ".join(t for _, t in sorted(b[4:])))) for b in bands]
    return assemble(ph, [b for b in bt if b[4]], pno)


def pass_b(ppage, pno: int) -> dict:
    bands = []
    for r in list(ppage.rects) + list(ppage.curves):     # some bands are drawn as closed paths (curves)
        c = r.get("non_stroking_color")
        is_band = near_rgb(c, BAND_RGB) or (isinstance(c, (tuple, list)) and len(c) == 4 and
                                            all(abs(a - b) <= 0.03 for a, b in zip(c, BAND_CMYK_2021)))
        if r.get("fill") and is_band and 8 < r["height"] < 30 and r["width"] > 60:
            bands.append([r["x0"], r["top"], r["x1"], r["bottom"]])
    words = ppage.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], x_tolerance=1.5,
                                return_chars=True)
    for w in words:
        w["_base"] = ppage.height - w["chars"][0]["matrix"][5]
    words.sort(key=lambda w: (round(w["_base"]), w["x0"]))
    phrases: list[list[dict]] = []
    for w in words:
        last = phrases[-1][-1] if phrases else None
        if last is not None and last["fontname"] == w["fontname"] and abs(last["_base"] - w["_base"]) <= 1.0 \
                and 0 <= w["x0"] - last["x1"] <= 6 and not NUM.match(w["text"]) and not NUM.match(last["text"]):
            phrases[-1].append(w)
        else:
            phrases.append([w])
    ph = []
    for g in phrases:
        text = norm(" ".join(w["text"] for w in g))
        x0, x1 = g[0]["x0"], g[-1]["x1"]
        cy = (g[0]["top"] + g[0]["bottom"]) / 2
        cx = (x0 + x1) / 2
        band = next((bd for bd in bands if bd[0] <= cx <= bd[2] and bd[1] <= cy <= bd[3]), None)
        if band is not None:
            band.append((x0, text))
            continue
        c = g[0]["non_stroking_color"]
        red = near_rgb(c, (0.929, 0.114, 0.141), 0.05) or (
            isinstance(c, (tuple, list)) and len(c) == 4 and all(abs(a - b) <= 0.03 for a, b in zip(c, (0.0, 1.0, 0.75, 0.04))))
        ph.append({"x": x0, "x1": x1, "y": g[0]["_base"], "text": text,
                   "kind": kind_of(g[0]["fontname"], g[0]["size"], red, text)})
    bt = [(b[0], b[1], b[2], b[3], norm(" ".join(t for _, t in sorted(b[4:])))) for b in bands]
    return assemble(ph, [b for b in bt if b[4]], pno)


def read(path: str, first: int = 1, last: int = 0) -> dict:
    doc = pymupdf.open(path)
    pl = pdfplumber.open(path)
    last = last or doc.page_count
    rows, held, disagree, seen = [], [], [], {}
    for i in range(first - 1, last):
        a = pass_a(doc[i], i + 1)
        b = pass_b(pl.pages[i], i + 1)
        for n in sorted(set(a) | set(b)):
            ra, rb = a.get(n), b.get(n)
            if ra and "hold" in ra and (rb is None or "hold" in rb):
                held.append({"page": i + 1, "number": n, "reason": ra["hold"]})
            elif ra is None or rb is None or "hold" in ra or "hold" in rb or \
                    re.sub(r"\s", "", ra["description"]) != re.sub(r"\s", "", rb["description"]):
                # compared without spaces (letter-spaced band text in pdfplumber); pass A's spacing is stored
                disagree.append({"page": i + 1, "number": n, "a": ra, "b": rb})
            elif n in seen and seen[n]["description"] != ra["description"]:
                held.append({"page": i + 1, "number": n, "reason": "printed with two names on different pages"})
                seen[n]["two_names"] = True
            elif n not in seen:
                seen[n] = ra
                rows.append(ra)
    rows = [r for r in rows if not r.get("two_names")]
    # two numbers with the same name differ by something the reader does not read (e.g. lumen lines inside the box)
    by_name: dict = {}
    for r in rows:
        by_name.setdefault(r["description"], []).append(r["number"])
    same = {n for ns in by_name.values() if len(ns) > 1 for n in ns}
    held += [{"page": r["page"], "number": r["number"], "reason": "same name as another number"} for r in rows
             if r["number"] in same]
    rows = [r for r in rows if r["number"] not in same]
    return {"rows": rows, "held": held, "disagree": disagree}


if __name__ == "__main__":
    args = sys.argv[1:]
    print(json.dumps(read(args[0], *(int(a) for a in args[1:3])), indent=1, ensure_ascii=False))

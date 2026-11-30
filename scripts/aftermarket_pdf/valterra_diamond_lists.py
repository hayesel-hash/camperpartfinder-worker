"""Valterra RV Electrical & Lighting catalogue 2020 ("Diamond, Division of Valterra Products", InDesign, 18 pp):
list pages (switches, wall plates, wiring harnesses ...) laid out in columns as

  CONTOURED ON/OFF SWITCHES            <- section heading, blue (0x00539b) Futura-Heavy ~10 pt, may wrap to 2 lines
  <spec paragraph>                     <- not read
  Single Size: 2.84" x 1.84"           <- optional sub-heading, black Futura-Heavy ~9 pt (stacked lines are joined)
  DG3101VP      White                  <- row: number (first word of its column line) + description on the same baseline

Each row's name is "<heading> - <sub-heading> - <description>" as printed (pack sizes such as "1/card" / "3/bag" kept:
VP and PB numbers differ only by pack).

The product-tile pages (bulbs and fixtures: "Daylight 5500K / 2 Pack / DG72602VP" boxes) print the number on a line of
its own; those numbers have no same-baseline description and are reported in `numbers_not_read`, never guessed.

Pass A: pymupdf spans (colour / font / origin). Pass B: pdfplumber words (fontname / size / non_stroking_color, own
line grouping). pdfplumber decodes the heading font's small capitals as mixed case ("inDicAtOr LiGhts"), so headings
are compared case-insensitively and stored in capitals as rendered. Rows are kept only when both passes give the same
number, heading, sub-heading and description; a number read twice with different names is held.

usage: python3 -I valterra_diamond_lists.py <pdf>   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^DG[A-Z0-9]{2,}$")
NUM_ANY = re.compile(r"\bDG[A-Z0-9]{2,}\b")
BLUE_RGB = (0.0, 0.325, 0.608)
# RV Aftermarket Catalogue 2021 (Diamond pages, catalogue pp 112-127): the same layout with the heading blue set as
# CMYK (pdfplumber) / sRGB 0x01558A (pymupdf) and rich-black (0x231F20) sub-headings instead of pure black.
BLUE_CMYK_2021 = (1.0, 0.707, 0.223, 0.054)
HEAD_COLOURS = (0x00539B, 0x01558A)
SUB_COLOURS = (0x000000, 0x231F20)


def norm(s: str) -> str:
    s = s.replace("\xad", "").replace("\t", " ")
    s = re.sub(r"(?:\.\s*){4,}", " ", s)          # dotted leaders ". . . . . Black" (p17)
    return " ".join(s.split())


def columns(starts: list[float]) -> list[float]:
    cols = []
    for x in sorted(starts):
        if not cols or x - cols[-1] > 25:
            cols.append(x)
    return cols


def col_of(x: float, cols: list[float]) -> int:
    k = -1
    for i, c in enumerate(cols):
        if x + 8 >= c:
            k = i
    return k


def assemble(items: list[dict], cols: list[float], page: int) -> dict:
    """items: {kind: head|sub|line, x, y (baseline), text, words:[(x, text, is_num)]}; returns number -> row."""
    out: dict = {}
    for ci in range(len(cols)):
        lo = cols[ci] - 8
        hi = cols[ci + 1] - 8 if ci + 1 < len(cols) else 1e9
        mine = sorted((it for it in items if lo <= it["x"] < hi), key=lambda it: (it["y"], it["x"]))
        num_ys = [it["y"] for it in mine if it["kind"] == "line" and
                  [w for w in it["words"] if lo <= w[0] < hi][:1] and [w for w in it["words"] if lo <= w[0] < hi][0][2]]
        head, sub, last_kind, last_y = None, [], None, -1e9
        for j, it in enumerate(mine):
            if it["kind"] == "head":
                if last_kind == "head" and it["y"] - last_y < 15:
                    head = head + " " + it["text"]
                else:
                    head, sub = it["text"], []
            elif it["kind"] == "sub":
                if last_kind == "sub" and it["y"] - last_y < 13:
                    sub.append(it["text"])
                else:
                    sub = [it["text"]]
            else:
                ws = [w for w in it["words"] if lo <= w[0] < hi]
                if not ws or not ws[0][2]:
                    last_kind, last_y = "other", it["y"]
                    continue
                num = ws[0][1]
                desc = norm(" ".join(w[1] for w in ws[1:]))
                if head is None or not desc or NUM_ANY.search(desc):
                    out.setdefault(num, {"hold": "no heading above in its column" if head is None
                                         else "no description on the number's line" if not desc
                                         else "another number on the line"})
                    last_kind, last_y = "line", it["y"]
                    continue
                desc_x = ws[1][0]
                wraps = any(nx["kind"] == "line" and it["y"] + 2 < nx["y"] <= it["y"] + 13 and nx["x"] >= desc_x - 3
                            and not nx["words"][0][2] and not any(abs(nx["y"] - y) <= 1.5 for y in num_ys)
                            for nx in mine[j + 1:j + 8])
                if wraps:   # the description continues on the next line: not read as a truncated name
                    out.setdefault(num, {"hold": "description wraps onto the next line"})
                    last_kind, last_y = "line", it["y"]
                    continue
                name = " - ".join([norm(head).upper()] + [norm(" ".join(sub))] * bool(sub) + [desc])
                row = {"page": page, "number": num, "section": norm(head).upper(), "description": name}
                if num in out and out[num].get("description") not in (None, name):
                    out[num] = {"hold": "printed with two names"}
                else:
                    out[num] = row
            last_kind, last_y = it["kind"], it["y"]
    return out


TOUCH = 1.2   # pt: a fragment starting this close to a heading's right edge on its baseline is part of the heading


def pass_a(page, pno: int) -> dict:
    items, heads = [], []
    lines: dict = {}
    spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]
             if s["text"].strip()]
    head_items: list[tuple[dict, list]] = []
    for s in spans:
        if s["color"] in HEAD_COLOURS and "Heavy" in s["font"] and s["size"] >= 9.6:
            it = {"kind": "head", "x": s["bbox"][0], "y": round(s["origin"][1], 1), "text": norm(s["text"])}
            head_items.append((it, [s["bbox"][2]]))
    for s in spans:
        t = s["text"]
        y = round(s["origin"][1], 1)
        x = s["bbox"][0]
        is_head = s["color"] in HEAD_COLOURS and "Heavy" in s["font"] and s["size"] >= 9.6
        if not is_head:
            # a letter set in another font right against a heading ("CONTOUR ROCKER SPD" + "T", 2021 p120)
            hit = next((h for h in head_items if abs(h[0]["y"] - y) <= 1.0 and abs(x - h[1][-1]) <= TOUCH), None)
            if hit:
                hit[0]["text"] = norm(hit[0]["text"] + t)
                hit[1].append(s["bbox"][2])
                continue
        is_sub = s["color"] in SUB_COLOURS and sub_font(s["font"], s["size"]) and not NUM.match(t.strip())
        if is_head:
            items.append(next(h[0] for h in head_items if h[0]["x"] == x and h[0]["y"] == y))
            heads.append(x)
        elif is_sub:
            items.append({"kind": "sub", "x": x, "y": y, "text": norm(t)})
        else:
            key = next((k for k in lines if abs(k - y) <= 1.5), y)
            lines.setdefault(key, []).append((x, norm(t), bool(NUM.match(t.strip())), s["bbox"][2]))
    for y, ws in lines.items():
        ws.sort()
        # split each line at every number span and at every gap wider than 25 pt (possible column start) so that
        # side-by-side columns stay apart; the column filter in assemble() does the rest
        for k in range(len(ws)):
            if k == 0 or ws[k][2] or ws[k][0] - ws[k - 1][3] > 25:
                items.append({"kind": "line", "x": ws[k][0], "y": y, "words": [w[:3] for w in ws[k:]]})
    return assemble(items, columns(heads), pno)


def sub_font(font: str, size: float) -> bool:
    """Sub-headings: black Futura-Heavy ~9 pt or Futura-CondensedBold ~10 pt (rows use Futura-Bold / Futura 9 pt)."""
    return ("Heavy" in font and size < 9.6) or ("CondensedBold" in font and size <= 10.5)


def is_blue(c) -> bool:
    if not isinstance(c, (tuple, list)):
        return False
    ref = BLUE_RGB if len(c) == 3 else BLUE_CMYK_2021 if len(c) == 4 else None
    return ref is not None and all(abs(a - b) < 0.02 for a, b in zip(c, ref))


def pass_b(ppage, pno: int) -> dict:
    words = ppage.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], x_tolerance=1.5,
                                return_chars=True)
    items, heads = [], []
    rows: list[list[dict]] = []
    for w in words:
        # baseline from the text matrix: 'bottom' depends on each font's descent (bold numbers sit ~0.7 pt lower)
        w["_base"] = ppage.height - w["chars"][0]["matrix"][5]
    for w in sorted(words, key=lambda w: (w["_base"], w["x0"])):
        if is_blue(w["non_stroking_color"]) and "Heavy" in w["fontname"] and w["size"] >= 9.6:
            kind = "head"
        elif sub_font(w["fontname"], w["size"]) and not is_blue(w["non_stroking_color"]) and not NUM.match(w["text"]):
            kind = "sub"
        else:
            kind = "line"
        if kind != "head":
            # a letter set in another font right against a heading word ("SPD" + "T", 2021 p120) joins the heading
            if any(h["_kind"] == "head" and abs(h["_base"] - w["_base"]) <= 1.0 and abs(w["x0"] - h["x1"]) <= TOUCH
                   for h in words if "_kind" in h):
                kind, w["_glue"] = "head", True
        w["_kind"] = kind
        near = [r for r in rows if r[0]["_kind"] == kind and abs(r[0]["_base"] - w["_base"]) <= 1.0]
        if near:
            min(near, key=lambda r: abs(r[0]["_base"] - w["_base"])).append(w)
        else:
            rows.append([w])
    for r in rows:
        r.sort(key=lambda w: w["x0"])
        kind = r[0]["_kind"]
        y = round(r[0]["_base"], 1)
        # split on gaps > 25 pt: separate columns / cells on one baseline
        groups, cur = [], [r[0]]
        for w in r[1:]:
            if w["x0"] - cur[-1]["x1"] > 25 and kind != "line":
                groups.append(cur)
                cur = [w]
            else:
                cur.append(w)
        groups.append(cur)
        for g in groups:
            if kind in ("head", "sub"):
                text = "".join(("" if w.get("_glue") else " ") * (k > 0) + w["text"] for k, w in enumerate(g))
                items.append({"kind": kind, "x": g[0]["x0"], "y": y, "text": norm(text)})
                if kind == "head":
                    heads.append(g[0]["x0"])
            else:
                ws = [(w["x0"], w["text"], bool(NUM.match(w["text"]))) for w in g]
                for k in range(len(ws)):
                    if k == 0 or ws[k][2] or g[k]["x0"] - g[k - 1]["x1"] > 25:
                        items.append({"kind": "line", "x": ws[k][0], "y": y, "words": ws[k:]})
    return assemble(items, columns(heads), pno)


def read(path: str) -> dict:
    doc = pymupdf.open(path)
    pl = pdfplumber.open(path)
    rows, held, disagree = [], [], []
    seen: dict = {}
    for i, page in enumerate(doc):
        a = pass_a(page, i + 1)
        b = pass_b(pl.pages[i], i + 1)
        for n in sorted(set(a) | set(b)):
            ra, rb = a.get(n), b.get(n)
            if ra and "hold" in ra and (rb is None or "hold" in rb):
                held.append({"page": i + 1, "number": n, "reason": ra["hold"]})
                continue
            if ra is None or rb is None or "hold" in (ra or {}) or "hold" in (rb or {}) or \
                    ra["description"].upper() != rb["description"].upper():
                disagree.append({"page": i + 1, "number": n, "a": ra, "b": rb})
                continue
            if n in seen and seen[n]["description"] != ra["description"]:
                held.append({"page": i + 1, "number": n, "reason": "printed with two names on different pages"})
                seen[n]["two_names"] = True
                continue
            if n not in seen:
                seen[n] = ra
                rows.append(ra)
    rows = [r for r in rows if not r.get("two_names")]
    tokens = {t for p in doc for t in NUM_ANY.findall(p.get_text())}
    return {"pages": doc.page_count, "rows": rows, "held": held, "disagree": disagree,
            "numbers_not_read": sorted(tokens - {r["number"] for r in rows})}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), indent=1, ensure_ascii=False))

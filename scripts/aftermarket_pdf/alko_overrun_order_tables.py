"""AL-KO overrun-device product catalogues (Cast Overrun Devices 499673 2018; V 161S / 251S / 251G New Generation 499717b 2021):
"Order no. | Type | Total weight in kg | Imposed load in kg | Drawbar installation version | Changeover relay lever |
Can be combined with wheel brake | For jockey wheel | Hitch mounted / Drawbar eye mounted" tables, one AL-KO order number per row.

Each table sits under a caption ("SAP: AE KPL V EH09 DREHB" in 499673, "AE V 251G dead centre HBH with AK 301, without clamp" in
499717b) and the page title ("Cast overrun device EH 09", "OVERRUN DEVICE V - TYPE 161S 700 to 1,600 kg"). The row's printed
values are kept against their header text; the icon columns right of the last header (weight, packaging, delivery days) are
dropped. "Can be combined with wheel brake" (e.g. "Bradley / Knott", "1637 / 2051") is kept in the description as printed
fitment - it is not turned into a part link.

Pass A: pdfplumber words (keep_blank_chars, x_tolerance 1.5) grouped by line. Pass B: pymupdf words, joined into cells when the gap
is under 3 pt. A row is kept when both passes give the same order number and the same header -> value cells.

usage: python -I alko_overrun_order_tables.py <pdf> [--rows]
"""
from __future__ import annotations

import json
import re
import sys

NUM = re.compile(r"^(?:\d \d{3} \d{3}|\d{7})$")
HEAD = re.compile(r"^(Order no\.|Part No\.)\s*$")


def _ws(t: str) -> str:
    return re.sub(r"[\s\u2009\u00a0\u202f]+", " ", t).strip()


def _lines(cells):
    """cells: [(x0, top, text)] -> [[(x0, top, text)]] grouped by top (2.5 pt)."""
    cells = sorted(((c[0], c[1], _ws(c[2])) for c in cells), key=lambda c: (c[1], c[0]))
    out, cur, base = [], [], None
    for c in cells:
        if base is not None and abs(c[1] - base) > 2.5:
            out.append(sorted(cur))
            cur = []
        cur.append(c)
        base = c[1] if base is None or not cur[:-1] else base
    if cur:
        out.append(sorted(cur))
    return out


def _tables(lines, captions):
    rows = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln and HEAD.match(ln[0][2].strip()):
            top, x_num = ln[0][1], ln[0][0]
            # header cells: everything right of the order-number column from 8 pt above the "Order no." line down to the
            # first data row (header labels in the right-hand columns can sit a few points higher)
            first = next((k for k in range(i + 1, len(lines)) if lines[k] and abs(lines[k][0][0] - x_num) < 4
                          and NUM.match(lines[k][0][2])), None)
            if first is None:
                i += 1
                continue
            bottom = lines[first][0][1]
            hcells = sorted((c for k in range(max(0, i - 3), first) for c in lines[k]
                             if top - 8 <= c[1] < bottom - 2 and c[0] >= x_num - 2 and re.search(r"[A-Za-z]", c[2])),
                            key=lambda c: (c[0], c[1]))  # labels only: drawing dimensions are bare numbers
            cols = []
            for c in hcells:
                if cols and abs(cols[-1][0] - c[0]) < 4:
                    cols[-1][1].append(c)
                else:
                    cols.append((c[0], [c]))
            heads = [(x, " ".join(t[2] for t in sorted(cs, key=lambda t: t[1]))) for x, cs in cols]
            cap = [c for c in captions if 0 < top - c[1] < 40]
            caption = max(cap, key=lambda c: c[1])[2] if cap else ""
            j = first
            while j < len(lines) and lines[j] and lines[j][0][1] - bottom < 40:
                if abs(lines[j][0][0] - x_num) >= 4:  # drawing dimensions printed between the rows
                    j += 1
                    continue
                if not NUM.match(lines[j][0][2]):
                    break
                bottom = lines[j][0][1]
                vals = {}
                for c in lines[j]:
                    # labels are left-aligned, values may be indented a few points: nearest header at or left of the cell
                    left = [h for h in heads if h[0] - 2 <= c[0] <= h[0] + 16]
                    if left:
                        vals[max(left)[1]] = c[2].strip()
                rows.append({"number": lines[j][0][2].strip().replace(" ", ""), "printed": lines[j][0][2].strip(),
                             "caption": caption, "cells": vals, "top": round(lines[j][0][1])})
                j += 1
            i = j
        else:
            i += 1
    return rows


def _titles(page):
    big = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]
           if s["size"] >= 18 and s["text"].strip()]
    big.sort(key=lambda s: s["bbox"][1])
    return " ".join(s["text"].strip() for s in big)


def _captions(page):
    """Caption lines left of x=300 per column half: spans on one baseline (1.5 pt) joined, starting with SAP: or AE V."""
    spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]
    out = []
    for s0 in spans:
        t0 = _ws(s0["text"])
        if not (t0.startswith("SAP:") or t0.startswith("AE V")):
            continue
        same = sorted((s for s in spans if abs(s["bbox"][1] - s0["bbox"][1]) < 1.5 and s["bbox"][0] >= s0["bbox"][0] - 0.5
                       and s["bbox"][0] - s0["bbox"][0] < 260), key=lambda s: s["bbox"][0])
        out.append((s0["bbox"][0], s0["bbox"][1], _ws(" ".join(s["text"] for s in same))))
    return out


def read(path: str) -> dict:
    import pdfplumber
    import pymupdf

    doc = pymupdf.open(path)
    a, b = [], []
    with pdfplumber.open(path) as pdf:
        for i, pp in enumerate(pdf.pages):
            page = doc[i]
            caps, title = _captions(page), _titles(page)
            ws = pp.extract_words(keep_blank_chars=True, x_tolerance=1.5)
            for r in _tables(_lines([(w["x0"], w["top"], w["text"]) for w in ws]), caps):
                a.append(dict(r, page=i + 1, title=title))
            cells = []
            words = sorted(page.get_text("words"), key=lambda w: (round(w[1]), w[0]))
            for w in words:
                if cells and abs(cells[-1][1] - w[1]) < 1 and 0 <= w[0] - cells[-1][3] < 3:
                    x0, top, t, _ = cells[-1]
                    cells[-1] = (x0, top, t + " " + w[4], w[2])
                else:
                    cells.append((w[0], w[1], w[4], w[2]))
            for r in _tables(_lines([(c[0], c[1], c[2]) for c in cells]), caps):
                b.append(dict(r, page=i + 1, title=title))
    key = lambda r: (r["page"], r["number"], json.dumps(r["cells"], sort_keys=True, ensure_ascii=False))
    kb = {key(r) for r in b}
    agreed = [r for r in a if key(r) in kb]
    return {"pass_a": len(a), "pass_b": len(b), "agreed": agreed,
            "only_a": [r for r in a if key(r) not in kb], "only_b": [r for r in b if key(r) not in {key(x) for x in a}]}


def description(r: dict) -> str:
    c = dict(r["cells"])
    c.pop("Order no.", None), c.pop("Part No.", None)
    cap = re.sub(r"^SAP:\s*", "", r["caption"])
    parts = [r["title"]]
    if cap:
        parts.append(("SAP " if r["caption"].startswith("SAP") else "") + cap)
    parts += [f"{k}: {v}" for k, v in c.items()]
    return "; ".join(p for p in parts if p)


if __name__ == "__main__":
    res = read(sys.argv[1])
    if "--rows" in sys.argv:
        for r in res["agreed"]:
            print(r["page"], r["number"], "|", description(r))
        print("pass_a", res["pass_a"], "pass_b", res["pass_b"], "agreed", len(res["agreed"]),
              "only_a", [(r["page"], r["number"]) for r in res["only_a"]], "only_b", [(r["page"], r["number"]) for r in res["only_b"]])
    else:
        print(json.dumps(res, ensure_ascii=False, indent=1))

"""Dometic (Duo-Therm, LaGrange) PageMaker roof A/C parts lists with a private-font text layer and a per-model NUMBER
matrix, e.g. "MODEL 59516 SERIES ROOF TOP AIR CONDITIONER" (Brisk Air parts list 3106669.041, 1999, pdf p5):

    Index # | Description | 59516.501 | 59516.506 | 59516.601 | 59516.606
    1       | Screw, shoulder (2 req.) | 3102834.003 | 3102834.003 | 3102834.003 | 3102834.003
    11      | Compressor, asm. (Matsushita ...) | 3104616.002 | 3104616.002 | ----- | -----
            | Compressor, asm. (Tecumseh ...)   | ----- -----  3105610.004 (centred across two columns)
    3       | Decal, Shroud | See NOTE 1 | ...

The text layer is never decoded (private font): the page is rendered and read by two OCR passes (tesseract word
boxes): pass A 300 dpi grey psm 6, pass B 350 dpi thresholded at 200, psm 6 (psm 4 drops the right-aligned
index digits on this layout).
Columns come from the header words that look like model numbers (ddddd.ddd); a cell is the words whose centre lies
within 30 % of the column spacing of a column centre. A number whose centre lies further from every column centre is
a SPANNING cell (printed across two columns): the row is held, never assigned by guesswork. "See NOTE n" cells and
dash runs carry no part number. A trailing "*" (footnote mark) is kept as "(marked *)" in the description.
A row without its own index (e.g. the Tecumseh compressor line under 11) keeps the index above it.
Also reads the Electrolux CAL 61 / CAL 136 list (5/89, pdf p5): the header model words are "61.005" / "136.005" (the line
beside "Index#"; "CAL 61.001" etc. are on the line above), so the column names are given as an optional last argument and
each must contain the model OCR found; descriptions there start under the end of "Index#", so the description column's
left edge is learned from the word after each row's index number.

Output rows (one per distinct number in a row): number, description, models the number is printed under. A number
printed in every model column has no model note; otherwise "[applies to: <models>]". Only rows on which both passes give the
same (index, description, cells) are kept; every kept row must still be checked on the rendered page image.
usage: python3 -I dometic_ocr_number_matrix.py <pdf> <page> <out.json> "<section label>" ["<column 1 name>|<column 2 name>..."]
       (column names for two-line headers, e.g. Dometic Electrolux CAL list pdf p5:
        "CAL 61.001 / CAL 61.005|CAL 136.001 / CAL 136.005"; each must contain the header model OCR found)
       python3 -I dometic_ocr_number_matrix.py --labelled <pdf> <out.json> "<label>" <first n> <page>:<x0>,<y0>,<x1>,<y1> ...
       (note blocks / option boxes: "<text> <number>" lines; 59516 list: 5:30,688,330,756 5:330,688,600,756 4:325,650,602,760)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf  # noqa: E402
from dometic_render_ocr_list import _render, _tsv, _clean  # noqa: E402

NUM = re.compile(r"^\d{6,7}\.\d{3}\*?$")
MODEL = re.compile(r"^\d{2,5}\.\d{3}$")   # 59516.501; CAL 61.005 / CAL 136.005 (the header line beside "Index#")
IDX = re.compile(r"^\d{1,2}$")
DASHY = re.compile(r"^[-–—_~=]+$")


def _rows(words: list[dict], tol: float) -> list[list[dict]]:
    out: list[list[dict]] = []
    for w in sorted(words, key=lambda w: ((w["y0"] + w["y1"]) / 2, w["x0"])):
        yc = (w["y0"] + w["y1"]) / 2
        if out and abs(out[-1][0]["_yc"] - yc) <= tol:
            out[-1].append(dict(w, _yc=out[-1][0]["_yc"]))
        else:
            out.append([dict(w, _yc=yc)])
    return [sorted(r, key=lambda w: w["x0"]) for r in out]


def read_page(page: pymupdf.Page, dpi: int, thresh: int | None, psm: int) -> dict:
    s = dpi / 72.0
    words = _tsv(_render(page, dpi, thresh), psm)
    rows = _rows(words, 3.5 * s)
    hi = next((i for i, r in enumerate(rows) if sum(1 for w in r if MODEL.match(w["t"])) >= 2
               and any(w["t"].startswith("Index") for w in r)), None)
    if hi is None:
        return {"error": "no header"}
    head = rows[hi]
    cols = [((w["x0"] + w["x1"]) / 2, w["t"]) for w in head if MODEL.match(w["t"])]
    sp = min(b[0] - a[0] for a, b in zip(cols, cols[1:]))
    hidx = [w for w in head if w["t"] in ("Index", "#", "Index#")]
    if not hidx:
        return {"error": "no index header"}
    idx_x1 = max(w["x1"] for w in hidx) + 4 * s
    first_col_left = cols[0][0] - sp / 2
    # where the description column starts, learned from the word right after each row's index number; on the
    # Electrolux CAL list the descriptions start under the end of "Index#" and the fixed cut dropped their first word
    starts = []
    for r in rows[hi + 1:]:
        for k, w in enumerate(r[:-1]):
            if w["x1"] <= idx_x1 and IDX.match(w["t"]) and (r[k + 1]["x0"] + r[k + 1]["x1"]) / 2 < first_col_left:
                starts.append(r[k + 1]["x0"])
                break
    starts.sort()
    desc_cut = min(idx_x1, starts[len(starts) // 10] - 6 * s) if starts else idx_x1
    out, held, last_idx = [], [], None
    for r in rows[hi + 1:]:
        text = " ".join(w["t"] for w in r)
        if text.startswith("Customer") or text.startswith("NOTE"):
            break
        idx = [w for w in r if w["x1"] <= idx_x1 and IDX.match(w["t"])]
        dw = [w for w in r if w not in idx and w["x0"] > desc_cut and (w["x0"] + w["x1"]) / 2 < first_col_left]
        cw = [w for w in r if (w["x0"] + w["x1"]) / 2 >= first_col_left]
        if not dw and not cw:
            continue
        index = idx[0]["t"] if idx else last_idx
        if idx:
            last_idx = idx[0]["t"]
        desc = _clean(" ".join(w["t"] for w in dw))
        cells = [[] for _ in cols]
        spanning = []
        for w in cw:
            xc = (w["x0"] + w["x1"]) / 2
            d = [abs(xc - c[0]) for c in cols]
            j = min(range(len(cols)), key=lambda k: d[k])
            if NUM.match(w["t"]) and d[j] > 0.30 * sp:
                spanning.append(w["t"])
            else:
                cells[j].append(w["t"])
        vals = []
        for c in cells:
            t = " ".join(c)
            if not c:
                vals.append("")
            elif all(DASHY.match(x) for x in c):
                vals.append("-")
            elif re.fullmatch(r"See NOTE \d", t):
                vals.append(t)
            elif len(c) == 1 and NUM.match(c[0]):
                vals.append(c[0])
            else:
                vals.append("?" + t)
        rec = {"index": index, "own_index": bool(idx), "description": desc, "cells": vals, "spanning": spanning}
        if spanning or any(v.startswith("?") or v == "" for v in vals) or not desc:
            held.append(rec)
        else:
            out.append(rec)
    return {"models": [c[1] for c in cols], "rows": out, "held": held}


def to_parts(models: list[str], rows: list[dict]) -> list[dict]:
    parts = []
    for r in rows:
        by: dict[str, list[str]] = {}
        for m, v in zip(models, r["cells"]):
            if NUM.match(v):
                by.setdefault(v, []).append(m)
        for v, ms in by.items():
            num = v.rstrip("*")
            desc = r["description"] + (" (number printed with *)" if v.endswith("*") else "")
            if len(ms) != len(models):
                desc += " [applies to: " + ", ".join(ms) + "]"
            parts.append({"index": r["index"], "number": num, "description": desc})
    return parts


def labelled_numbers(page: pymupdf.Page, clip: tuple, dpi: int, thresh: int | None, psm: int) -> list[dict]:
    """Note blocks and option boxes beside the matrix: one "<text> <number>" per line inside `clip` (points).
    description = the text before the number + the next number-less line (unless it starts with NOTE or "*"),
    followed by the nearest number-less line above in parentheses (unless the line itself starts with NOTE)."""
    s = dpi / 72.0
    x0, y0, x1, y1 = clip
    words = [w for w in _tsv(_render(page, dpi, thresh), psm)
             if w["x0"] >= x0 * s and w["x1"] <= x1 * s and w["y0"] >= y0 * s and w["y1"] <= y1 * s]
    ls = [" ".join(w["t"] for w in r) for r in _rows(words, 3.5 * s)]
    out = []
    for i, l in enumerate(ls):
        m = re.match(r"^(.*?)\s*(\d{6,7}\.\d{3})$", l)
        if not m:
            continue
        desc = m.group(1)
        if i + 1 < len(ls) and not re.search(r"\d{6,7}\.\d{3}", ls[i + 1]) and not re.match(r"^(NOTE|\*)", ls[i + 1]):
            desc += " " + ls[i + 1]
        head = next((ls[j] for j in range(i - 1, -1, -1) if not re.search(r"\d{6,7}\.\d{3}", ls[j])), None)
        if head and not desc.startswith("NOTE"):
            desc += " (" + head + ")"
        out.append({"number": m.group(2), "description": _clean(desc)})
    return out


def main(pdf: str, page: str, outp: str, label: str, labels: str = "") -> None:
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    pg = pymupdf.open(pdf)[int(page) - 1]
    a = read_page(pg, 300, None, 6)
    b = read_page(pg, 350, 200, 6)
    key = lambda r: (r["index"], r["description"], tuple(r["cells"]))
    kb = {key(r) for r in b.get("rows", [])}
    ka = {key(r) for r in a.get("rows", [])}
    agree = [r for r in a.get("rows", []) if key(r) in kb]
    diffs = [{"only_a": r} for r in a.get("rows", []) if key(r) not in kb] + \
            [{"only_b": r} for r in b.get("rows", []) if key(r) not in ka]
    models = a.get("models")
    if labels and models == b.get("models"):
        # column names as printed when the header is two lines ("CAL 61.001" over "CAL 61.005"): given on the command
        # line, one per header model found, and checked against the found models (each label must contain it)
        names = labels.split("|")
        if len(names) != len(models) or any(m not in n for m, n in zip(models, names)):
            raise SystemExit(f"labels {names} do not match the header models {models}")
        a["models"] = b["models"] = models = names
    parts = to_parts(models, agree) if models == b.get("models") else []
    names: dict[str, set] = {}
    for p in parts:
        names.setdefault(p["number"], set()).add(p["description"])
    conflicts = sorted(n for n, v in names.items() if len(v) > 1)
    lines, seen = [], set()
    for p in parts:
        if p["number"] in conflicts or p["number"] in seen:
            continue
        seen.add(p["number"])
        lines.append(f"{page}|{len(lines) + 1}|{p['number']}|{p['description'].replace('|', '/')[:200]}|0")
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": not diffs and models == b.get("models"),
           "models_a": models, "models_b": b.get("models"), "diffs": diffs, "held_a": a.get("held"),
           "held_b": b.get("held"), "conflicts": conflicts, "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "agree_rows": len(agree), "parts": len(lines), "diffs": len(diffs),
                      "held_a": len(a.get("held", [])), "held_b": len(b.get("held", [])), "conflicts": conflicts}))


def main_labelled(pdf: str, outp: str, label: str, first_n: str, *regions: str) -> None:
    """Supplement rows from note blocks / option boxes: each region "<page>:<x0>,<y0>,<x1>,<y1>" (points); both passes
    (300 dpi grey / 350 dpi thresholded, psm 6) must give the same (number, description) lists, region by region."""
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d = pymupdf.open(pdf)
    lines, held, n = [], [], int(first_n)
    for reg in regions:
        pg, box = reg.split(":")
        clip = tuple(float(v) for v in box.split(","))
        a = labelled_numbers(d[int(pg) - 1], clip, 300, None, 6)
        b = labelled_numbers(d[int(pg) - 1], clip, 350, 200, 6)
        for r in a:
            if r in b:
                lines.append(f"{pg}|{n}|{r['number']}|{r['description'].replace('|', '/')[:200]}|0")
                n += 1
            else:
                held.append(dict(r, page=int(pg), why="passes differ"))
        held += [dict(r, page=int(pg), why="pass B only") for r in b if r not in a]
    res = {"doc": sha, "pages": d.page_count, "agree": not held, "held": held, "sections": {"0": label},
           "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    if sys.argv[1] == "--labelled":
        main_labelled(*sys.argv[2:])
    else:
        main(*sys.argv[1:])

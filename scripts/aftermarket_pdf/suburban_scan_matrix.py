"""Suburban water-heater service manual parts lists on scanned pages (Acrobat Paper Capture, 2007): an "Item No. |
Description | Part Number" table whose number columns are headed by model names, either a model MATRIX (pdf p22:
"PARTS LIST FOR MODELS SW6P - SW6PR - SW6PE - SW6PER - SW6D - SW6DE (Figure 17)", one column per model, "------"
for not used) or one model printed as two side-by-side halves (pdf p24: "PARTS LIST FOR MODEL SW6DM", Item / Description
/ SW6DM twice across the page).

The Paper Capture text layer has recognition errors ("LlST", dotted leaders read as words) and is ignored. The page is
rendered and cleaned before OCR: dotted leaders and dash cells are runs of small connected components on one baseline;
they are erased from the image and remembered as "leader runs" (x-range, y). A number cell is
  - a part number: exactly one word of six digits inside the column zone,
  - not used ("-"): no word in the zone, and a leader run crosses the zone on that row,
  - uncertain: anything else (no word and no run, or other text) -> the whole row is held, never guessed.
The header model names are bold and OCR reads them loosely ("swep", "SW60M"), so the models are given on the command
line as printed (checked on the page image; the page title repeats them): the header row is the row with a "Description"
word, each "Description" word starts a half, and the words right of it in that half are the model columns - their
count must equal the number of models given and each must resemble its model name (difflib ratio >= 0.6), else the
page is not read. The item column is left of "Description".

Three OCR passes (A = 300 dpi grey with leaders erased, B = 400 dpi thresholded at 185, C = 350 dpi grey; all psm 6;
rows are tesseract's own text lines); a row is kept when at least two passes give the same (item, description, cells).
Systematic OCR misreads survive agreement ("Vaive" for Valve in every pass), so the page-image check decides. "(N Required)" quantity notes are dropped from part names (as in the other parts-list readers); a number
printed with two different names in the document is held. A number printed under only some of a matrix's models gets
"[applies to: <models>]". Rows with a description but no number cell (notes such as "(With any order for Foam Jacket,
also order Banding Kit 520772)") are reported, not loaded. Every kept row must still be checked on the page image.

usage: python3 -I suburban_scan_matrix.py <pdf> <out.json> "<page>=<model>,<model>...=<section label>" [...]
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import csv
import difflib
import sys

import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage

NUM = re.compile(r"^\d{6}$")
MODEL = re.compile(r"^[A-Z]{2}\d[A-Z0-9]{0,4}$")
ITEM = re.compile(r"^\d{1,2}[A-Z]?$")
QTY = re.compile(r"\s*\((?:\d+|One|Two|Three|Four) Required\)", re.I)
PASSES = ((300, 160, True, 6), (400, 185, False, 6), (350, 170, True, 6))


def render_clean(page: pymupdf.Page, dpi: int, thresh: int, grey: bool = False
                 ) -> tuple[Image.Image, list[tuple[float, float, float]]]:
    """Binarised page image with leader / dash runs erased, and the runs (x0, x1, y centre) in pixels."""
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    ink = a < thresh
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    sl = ndimage.find_objects(lab)
    s = dpi / 300.0
    small = []
    for i, o in enumerate(sl):
        if o is None:
            continue
        h, w = o[0].stop - o[0].start, o[1].stop - o[1].start
        if h <= 7 * s and w <= 16 * s:
            small.append((o[1].start, o[1].stop, (o[0].start + o[0].stop) / 2, i + 1, o))
    small.sort(key=lambda c: (round(c[2] / (4 * s)), c[0]))
    # chain small components into runs on one baseline
    used, runs = set(), []
    by_y = sorted(small, key=lambda c: c[2])
    for c in sorted(small, key=lambda c: c[0]):
        if c[3] in used:
            continue
        run = [c]
        used.add(c[3])
        while True:
            last = run[-1]
            nxt = [d for d in by_y if d[3] not in used and abs(d[2] - last[2]) <= 3 * s
                   and 0 <= d[0] - last[1] <= 26 * s]
            if not nxt:
                break
            d = min(nxt, key=lambda d: d[0])
            run.append(d)
            used.add(d[3])
        if len(run) >= 4:
            runs.append(run)
        else:
            for d in run[1:]:
                used.discard(d[3])
    out = a.copy()
    spans = []
    for run in runs:
        for c in run:
            o = c[4]
            m = lab[o] == c[3]
            out[o][m] = 255
        spans.append((run[0][0], run[-1][1], sum(c[2] for c in run) / len(run)))
    img = Image.fromarray(out if grey else np.where(out < thresh, 0, 255).astype(np.uint8))
    return img, spans


def tsv(img: Image.Image, psm: int) -> list[dict]:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm), "tsv"], input=buf.getvalue(),
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    words = []
    for r in csv.DictReader(io.StringIO(out), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r.get("level") == "5" and r["text"].strip():
            x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
            words.append({"t": r["text"].strip(), "x0": x, "x1": x + w, "y0": y, "y1": y + h,
                          "line": (int(r["block_num"]), int(r["par_num"]), int(r["line_num"]))})
    return words


def rows_of(words: list[dict]) -> list[list[dict]]:
    """Tesseract's own text lines (psm 6 reads the table as one block, so a line runs across the page; a word whose
    box sits a few pixels off the baseline stays in its line, which y-banding did not manage on these scans)."""
    by: dict = {}
    for w in words:
        by.setdefault(w["line"], []).append(w)
    out = []
    for ws in by.values():
        yc = sum((w["y0"] + w["y1"]) / 2 for w in ws) / len(ws)
        out.append([dict(w, _yc=yc) for w in sorted(ws, key=lambda w: w["x0"])])
    return sorted(out, key=lambda r: r[0]["_yc"])


def clean(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'").replace("''", '"')
    s = re.sub(r"\.{2,}", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s.strip(" .,:;")


def read_page(page: pymupdf.Page, dpi: int, thresh: int, grey: bool, psm: int, models: list[str]) -> dict:
    s = dpi / 300.0
    img, spans = render_clean(page, dpi, thresh, grey)
    rows = rows_of(tsv(img, psm))
    hi = next((i for i, r in enumerate(rows) if any(w["t"] == "Description" for w in r)
               and sum(1 for w in r if MODEL.match(w["t"].upper())) >= 1), None)
    if hi is None:
        return {"error": "no header"}
    head = rows[hi]
    descs = [w for w in head if w["t"] == "Description"]
    halves = []
    for k, dw in enumerate(descs):
        right = descs[k + 1]["x0"] - 120 * s if k + 1 < len(descs) else 1e9
        left = dw["x0"] - 130 * s
        cols = [w for w in head if dw["x1"] < w["x0"] < right]
        if len(cols) != len(models) or any(difflib.SequenceMatcher(None, w["t"].upper(), m).ratio() < 0.6
                                           for w, m in zip(cols, models)):
            return {"error": "header words " + " ".join(w["t"] for w in cols) + " do not match the models"}
        cx = [(w["x0"] + w["x1"]) / 2 for w in cols]
        if len(cols) > 1:
            sp = min(b - a for a, b in zip(cx, cx[1:]))
            zones = [(c - 0.5 * sp, c + 0.5 * sp) for c in cx]
        else:
            hw = cols[0]["x1"] - cols[0]["x0"]
            zones = [(cols[0]["x0"] - 0.6 * hw, cols[0]["x1"] + 0.4 * hw)]
        halves.append({"left": left, "desc_x0": dw["x0"] - 6 * s, "right": right, "zones": zones})
    out, held = [], []
    for h in halves:
        for r in rows[hi + 1:]:
            ws = [w for w in r if h["left"] <= w["x0"] and w["x1"] <= h["right"] + 200 * s]
            if not ws:
                continue
            yc = r[0]["_yc"]
            item = [w for w in ws if w["x1"] <= h["desc_x0"] and ITEM.match(w["t"])]
            dw = [w for w in ws if w["x0"] >= h["desc_x0"] and w["x1"] <= h["zones"][0][0]]
            vals = []
            for z0, z1 in h["zones"]:
                cw = [w for w in ws if z0 <= (w["x0"] + w["x1"]) / 2 < z1]
                if len(cw) == 1 and NUM.match(cw[0]["t"]):
                    vals.append(cw[0]["t"])
                elif not cw and any(abs(y - yc) <= 10 * s and x0 < z1 and x1 > z0 for x0, x1, y in spans):
                    vals.append("-")
                elif not cw:
                    vals.append("")
                else:
                    vals.append("?" + " ".join(w["t"] for w in cw))
            desc = clean(" ".join(w["t"] for w in dw))
            if not desc and all(v in ("", "-") for v in vals) and not item:
                continue
            rec = {"item": item[0]["t"] if item else None, "description": desc, "cells": vals, "y": round(yc / s)}
            if not desc or any(v == "" or v.startswith("?") for v in vals) or all(v == "-" for v in vals):
                held.append(rec)
            else:
                out.append(rec)
            if re.search(r"\b(Figure|Page)\b", desc):
                break
    return {"models": models, "rows": out, "held": held}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9/]", "", s.lower())


def to_lines(per_page: list[tuple]) -> tuple[list[str], list[str], dict]:
    """per_page: (page, section index, models, agreed rows). One drop line per number and page, named with that page's
    own wording minus "(N Required)"; numbers whose names differ anywhere in the document are held (conflicts)."""
    names: dict[str, set] = {}
    texts: dict[tuple, list] = {}
    for pg, si, models, agree in per_page:
        for r in agree:
            base = clean(QTY.sub("", r["description"]))
            for v in r["cells"]:
                if NUM.match(v):
                    names.setdefault(v, set()).add(norm(base))
                    texts.setdefault((pg, v), []).append(base)
    conflicts = sorted(n for n, v in names.items() if len(v) > 1)
    lines = []
    for pg, si, models, agree in per_page:
        by: dict[str, set] = {}
        order: list[str] = []
        for r in agree:
            for m, v in zip(models, r["cells"]):
                if NUM.match(v):
                    if v not in by:
                        order.append(v)
                    by.setdefault(v, set()).add(m)
        for v in order:
            if v in conflicts:
                continue
            desc = texts[(pg, v)][0]          # this page's own wording ("Screw 10 x 1/4" on p24, "#10" on p22)
            if len(models) > 1 and len(by[v]) < len(models):
                desc += " [applies to: " + ", ".join(m for m in models if m in by[v]) + "]"
            lines.append(f"{pg}|{len(lines) + 1}|{v}|{desc.replace('|', '/')[:200]}|{si}")
    return lines, conflicts, texts


def main(pdf: str, outp: str, *pages: str) -> None:
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    key = lambda r: (r["item"], r["description"], tuple(r["cells"]))
    sections, per_page, diffs, held = {}, [], [], []
    for si, spec in enumerate(pages):
        pg, mods, label = spec.split("=", 2)
        sections[str(si)] = label
        rs = [read_page(doc[int(pg) - 1], *p, mods.split(",")) for p in PASSES]
        if any("error" in r for r in rs):
            diffs.append({"page": int(pg), "error": [r.get("error") for r in rs]})
            continue
        keys = [{key(r) for r in x["rows"]} for x in rs]
        agree, seen = [], set()
        for x in rs:
            for r in x["rows"]:
                k = key(r)
                if k not in seen and sum(k in ks for ks in keys) >= 2:
                    seen.add(k)
                    agree.append(r)
        agree.sort(key=lambda r: r["y"])
        for n, x in zip("ABC", rs):
            diffs += [dict(r, page=int(pg), only=n) for r in x["rows"] if key(r) not in seen]
            held += [dict(r, page=int(pg), why="pass %s held" % n) for r in x["held"]]
        a = rs[0]
        per_page.append((int(pg), si, a["models"], agree))
    lines, conflicts, texts = to_lines(per_page)
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "held": held,
           "conflicts": {n: sorted({t for (p, v), ts in texts.items() if v == n for t in ts}) for n in conflicts}, "sections": sections, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "rows": len(lines), "diffs": len(diffs), "held": len(held),
                      "conflicts": conflicts}))


if __name__ == "__main__":
    main(*sys.argv[1:])

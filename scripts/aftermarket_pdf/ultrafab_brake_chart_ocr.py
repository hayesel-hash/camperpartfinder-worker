"""Ultra-Fab Professional Catalogue (May 2025) p50 "Brake Application Chart" ("Perfect replacement brakes for most popular
manufacturers"). The chart is one embedded JPEG (678 x 405 px, ~90 dpi on the page) with no text layer:

    UF Description | Pkg | Side | UF# | Dexter # | Lippert # | Redneck | Axle Teknology | TRP
    Manual Adjusting, 10" x 2.25" 3,500 lb capacity | Bulk | Left  | 48-979110 | K23-026-00 | 122258 | EB01-100 | B10E-21 | BK-10E-01
                                                    |      | Right | 48-979111 | K23-027-00 | 122450 | ...
                                                    | Boxed| Left  | 48-979150 | (empty) ...

Reading: the grid is found from the image itself (vertical rules = columns where >60 % of body pixels are dark; horizontal
rules crossing the description column = group boundaries). Every column strip is OCR'd twice: pass A enlarged x4 (Lanczos,
grey), tesseract psm 6; pass B enlarged x5 (Lanczos, grey), psm 4 (a thresholded
pass B was tried and misreads the JPEG far more often). A text line is placed in a row slot by its
centre: the row blocks are bounded by the horizontal rules across the table, and each block holds a Left line
(upper half) over a Right line (lower half). A cell is kept only when both passes give the
same text; the image is low resolution, so every cell used for a link must still be checked on the page image.
Header labels are read from the inverted header band (white on blue) by both passes.

Cell re-read (added 9 Dec, :49 run): a number cell (UF#, Dexter #, Lippert # columns) whose two grid passes disagree is
cropped from the image on its own (column rules + row-slot bounds, 1 px inside) and read twice more with fixed settings:
pass C enlarged x6 (Lanczos, grey) psm 7; pass D enlarged x8 (bicubic, grey) inside a 12 px white border, psm 7. The cell is
kept only when C and D give the same text AND that text is one of the two grid readings; it must still be checked on the
page image. The settings were fixed before the re-read was run and are applied to every disagreeing number cell.

usage: python3 -I ultrafab_brake_chart_ocr.py <pdf> <page (1-based)> <out.json>
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys

import numpy as np
import pymupdf
from PIL import Image, ImageOps

def _tsv(img: Image.Image, psm: int) -> list[dict]:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm), "tsv"], input=buf.getvalue(),
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    words = []
    for r in csv.DictReader(io.StringIO(out), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r.get("level") == "5" and r["text"].strip():
            x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
            words.append({"t": r["text"].strip(), "x0": x, "x1": x + w, "yc": y + h / 2,
                          "line": (int(r["block_num"]), int(r["par_num"]), int(r["line_num"]))})
    return words


def _lines(words: list[dict], scale: float, y_off: float) -> list[tuple[float, str]]:
    by: dict = {}
    for w in words:
        by.setdefault(w["line"], []).append(w)
    out = []
    for ws in by.values():
        ws.sort(key=lambda w: w["x0"])
        text = re.sub(r"\s+", " ", " ".join(w["t"] for w in ws)).strip(" |")
        yc = sum(w["yc"] for w in ws) / len(ws) / scale + y_off
        if text:
            out.append((yc, text))
    return out


def _passes(strip: Image.Image, y_off: float) -> tuple[list, list]:
    a = strip.resize((strip.width * 4, strip.height * 4), Image.LANCZOS)
    b = strip.resize((strip.width * 5, strip.height * 5), Image.LANCZOS)
    return _lines(_tsv(a, 6), 4, y_off), _lines(_tsv(b, 4), 5, y_off)


def _cell_text(img: Image.Image, scale: int, resample, psm: int, border: int = 0) -> str:
    big = img.resize((img.width * scale, img.height * scale), resample)
    if border:
        big = ImageOps.expand(big, border=border, fill=255)
    return " ".join(t for _, t in _lines(_tsv(big, psm), scale, 0)).strip()


NUMBER_COLS = ("UF#", "Dexter #", "Lippert #")


def reread_cells(img: Image.Image, bounds: list, slots: list, rows: list, heads: list) -> list[dict]:
    out = []
    for ci, hh in enumerate(heads):
        label = hh["a"] if hh["a"] == hh["b"] else hh["b"]
        if not any(label.startswith(n) for n in NUMBER_COLS):
            continue
        for r in rows:
            c = r["cells"][ci]
            if c["agree"]:
                continue
            y0, y1 = slots[r["slot"]]
            crop = img.crop((bounds[ci] + 2, int(y0) + 1, bounds[ci + 1] - 1, int(y1)))
            tc = _cell_text(crop, 6, Image.LANCZOS, 7)
            td = _cell_text(crop, 8, Image.BICUBIC, 7, border=12)
            c.update({"c": tc, "d": td, "reread_agree": tc == td and tc in (c["a"], c["b"])})
            out.append({"slot": r["slot"], "column": label, "a": c["a"], "b": c["b"], "c": tc, "d": td,
                        "kept": c["reread_agree"]})
    return out


def main(pdf: str, pno: str, outp: str) -> None:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    doc = pymupdf.open(pdf)
    page = doc[int(pno) - 1]
    infos = sorted(page.get_image_info(xrefs=True), key=lambda i: -i["width"] * i["height"])
    big = max(infos, key=lambda i: i["bbox"][2] - i["bbox"][0])            # the chart is the widest image
    img = Image.open(io.BytesIO(doc.extract_image(big["xref"])["image"])).convert("L")
    g = np.asarray(img).astype(int)
    h, w = g.shape
    body_top = next(y for y in range(5, 80) if g[y].mean() > 220)          # first light row under the blue header band
    dark = (g[body_top:h - 2] < 200).mean(axis=0)
    vx = [x for x in range(2, w - 2) if dark[x] > 0.6 and not (dark[x - 1] > 0.6)]
    bounds = [0] + vx + [w]
    desc_rules = [y for y in range(body_top, h) if (g[y, 5:max(6, vx[0] - 5)] < 215).mean() > 0.9]
    groups_y = [body_top] + [y for i, y in enumerate(desc_rules) if i == 0 or y - desc_rules[i - 1] > 2] + [h]
    # header labels (white on blue): invert the band
    heads = []
    for i in range(len(bounds) - 1):
        band = ImageOps.invert(img.crop((bounds[i] + 1, 0, bounds[i + 1] - 1, body_top)))
        la, lb = _passes(band, 0)
        heads.append({"a": " ".join(t for _, t in la), "b": " ".join(t for _, t in lb)})
    cols = []
    for i in range(len(bounds) - 1):
        strip = img.crop((bounds[i] + 2, body_top, bounds[i + 1] - 1, h))
        la, lb = _passes(strip, body_top)
        cols.append((la, lb))
    # row blocks: horizontal rules across the table (>60 % dark; the rules between Bulk and Boxed are fainter in the UF#
    # column), each block = a Left line over a Right line
    rl = [y for y in range(body_top + 3, h) if (g[y, 5:w - 5] < 215).mean() > 0.6]
    rl = [body_top] + [y for i, y in enumerate(rl) if i == 0 or y - rl[i - 1] > 2] + [h]
    slots = []
    for b0, b1 in zip(rl, rl[1:]):
        if b1 - b0 < 15:
            continue
        mid = (b0 + b1) / 2
        slots += [(b0, mid), (mid, b1)]
    rows = []
    for s, (y0, y1) in enumerate(slots):
        cells = []
        for ci, (la, lb) in enumerate(cols):
            ta = " ".join(t for yc, t in la if y0 <= yc < y1)
            tb = " ".join(t for yc, t in lb if y0 <= yc < y1)
            cells.append({"a": ta, "b": tb, "agree": ta == tb})
        grp = max(i for i, gy in enumerate(groups_y[:-1]) if gy <= y0 + 1)
        rows.append({"slot": s, "y": (y0 + y1) / 2, "group": grp, "cells": cells})
    rereads = reread_cells(img, bounds, slots, rows, heads)
    res = {"doc": sha, "page": int(pno), "rereads": rereads, "image_xref": big["xref"], "image_px": [w, h], "columns_x": bounds,
           "group_rules_y": groups_y, "headings": heads, "rows": rows}
    json.dump(res, open(outp, "w"), indent=1)
    print(json.dumps({"sha16": sha[:16], "columns": len(bounds) - 1, "slots": len(slots), "groups": len(groups_y) - 1}))
    print("H", [hh["a"] if hh["a"] == hh["b"] else f"{hh['a']} |B:{hh['b']}" for hh in heads])
    for rr in rereads:
        print("REREAD", rr)
    for r in rows:
        print(r["slot"], r["group"], " | ".join(c["a"] if c["agree"] else f"{c['a']} |B:{c['b']}" for c in r["cells"]))


if __name__ == "__main__":
    main(*sys.argv[1:4])

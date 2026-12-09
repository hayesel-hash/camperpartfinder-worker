"""PowerMax "PRODUCT Cross Reference" 2026 (Canva export, 27 May 2026, one page). The table is an embedded image (no text
layer except the title), so it is read by OCR, cell by cell:

  - cells are found on a 300 dpi RGB render: every white cell is a connected region of near-white pixels, every brand
    heading a connected region of the green heading colour (each block - 12V Deck Mount ... Water Pump - has its own
    heading row: WFCO / IOTA / Progressive Dynamics / Parallax / Todd Engineering, Predator / WEN / Firman / Cummins Onan /
    Champion, Shurflo / Lippert / Seaflo / Valterra);
  - a white cell belongs to the nearest heading row above it; its column is the heading whose x-range holds at least 85 %
    of the cell's width. A cell spanning two or more headings (e.g. "Patented Wireless Technology only available from")
    has no column and its row is not read for links;
  - each cell is read twice: pass A a 600 dpi grey render, tesseract psm 7 (--dpi 600); pass B the 300 dpi grey render
    enlarged x3 (Lanczos), psm 7 (--dpi 900). A cell is kept only when both passes give the same text
    (whitespace-normalised); otherwise it is returned as "disagree". A cell with almost no dark pixels is empty.
    The embedded table image is only ~152 dpi, so the two passes can AGREE on a misread (5 read as S, 0 as O): every
    cell used for a link must still be checked on the page image (crops are written to crop_dir for that).

Output: one JSON with every row (section, PowerMax cell, {brand: cell}) plus the disagreements. Deciding which cells are
part numbers ("A / B" shorthand, "2500W - 72010", product names) is done when staging, never here.
usage: python3 -I powermax_ocr_xref.py <pdf> <out.json> [crop_dir]
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import subprocess
import sys

import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage

SECTIONS = ["12V Deck Mount", "Power Center Replacement Converter", "Power Center", "Wireless Power Centers",
            "Distribution Panel", "Transfer Switch", "Generators", "Water Pump"]


def _ocr(img: Image.Image, psm: int, dpi: int) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm), "--dpi", str(dpi)], input=buf.getvalue(),
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    return re.sub(r"\s+", " ", out.replace("|", " ")).strip()


def _regions(mask: np.ndarray, min_w: int, min_h: int) -> list[tuple[int, int, int, int]]:
    lab, n = ndimage.label(mask)
    out = []
    for sl in ndimage.find_objects(lab):
        y, x = sl
        if x.stop - x.start >= min_w and y.stop - y.start >= min_h:
            out.append((x.start, y.start, x.stop, y.stop))
    return out


def main(pdf: str, outp: str, crop_dir: str | None = None) -> None:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    page = pymupdf.open(pdf)[0]
    pix = page.get_pixmap(dpi=300)
    rgb = np.asarray(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")).astype(int)
    grey300 = Image.open(io.BytesIO(page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY).tobytes("png"))).convert("L")
    grey600 = Image.open(io.BytesIO(page.get_pixmap(dpi=600, colorspace=pymupdf.csGRAY).tobytes("png"))).convert("L")
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    white = (r > 225) & (g > 225) & (b > 225)
    green = (g > 140) & (r < 140) & (b < 120) & (g - r > 50)
    # white cell interiors (the black text sits inside each region and does not split it)
    white_cells = _regions(white, 150, 60)
    white_cells = [c for c in white_cells if c[1] > 440]        # below the logo / title band
    heads = _regions(ndimage.binary_opening(green, iterations=2), 120, 50)
    heads = [h for h in heads if h[1] > 440]
    # heading rows: group heading boxes by their vertical centre
    hrows: list[list[tuple]] = []
    for h in sorted(heads, key=lambda h: (h[1] + h[3]) / 2):
        yc = (h[1] + h[3]) / 2
        if hrows and abs((hrows[-1][0][1] + hrows[-1][0][3]) / 2 - yc) < 25:
            hrows[-1].append(h)
        else:
            hrows.append([h])
    hrows = [sorted(hr, key=lambda h: h[0]) for hr in hrows]
    def read(box, tag):
        x0, y0, x1, y1 = box
        pad = 6
        c300 = grey300.crop((x0 + pad, y0 + pad, x1 - pad, y1 - pad))
        if int((np.asarray(c300) < 110).sum()) < 25:
            return "", ""
        a = grey600.crop((2 * (x0 + pad), 2 * (y0 + pad), 2 * (x1 - pad), 2 * (y1 - pad)))
        bimg = c300.resize((3 * c300.width, 3 * c300.height), Image.LANCZOS)
        if crop_dir:
            a.save(os.path.join(crop_dir, f"{tag}.png"))
        return _ocr(a, 7, 600), _ocr(bimg, 7, 900)

    head_names = []
    for i, hr in enumerate(hrows):
        names = []
        for j, h in enumerate(hr):
            ta, tb = read(h, f"h{i}_{j}")
            names.append({"box": h, "a": ta, "b": tb})
        head_names.append(names)

    cells = []
    for k, c in enumerate(sorted(white_cells, key=lambda c: (c[1], c[0]))):
        ta, tb = read(c, f"c{k}")
        cells.append({"box": c, "a": ta, "b": tb, "agree": ta == tb})

    # assign cells to heading rows (nearest heading row above) and columns; the first heading box of a row is PowerMax
    rows: dict = {}
    for c in cells:
        x0, y0, x1, y1 = c["box"]
        above = [i for i, hr in enumerate(hrows) if hr[0][3] <= y0 + 5]
        if not above:
            continue
        hi = above[-1]
        hr = hrows[hi]
        col = None
        for j, h in enumerate(hr):
            ov = max(0, min(x1, h[2]) - max(x0, h[0]))
            if ov >= 0.85 * (x1 - x0):
                col = j
        yk = round((y0 + y1) / 2 / 20)
        key = (hi, yk)
        rows.setdefault(key, {"heading_row": hi, "y": (y0 + y1) / 2, "cells": []})
        rows[key]["cells"].append({"col": col, **c})
    out_rows = []
    for key in sorted(rows, key=lambda k: rows[k]["y"]):
        rw = rows[key]
        hr = head_names[rw["heading_row"]]
        cols = {}
        flags = []
        for c in sorted(rw["cells"], key=lambda c: c["box"][0]):
            if c["col"] is None:
                flags.append(f"spanning cell: {c['a']!r}")
                continue
            name = hr[c["col"]]["a"] if hr[c["col"]]["a"] == hr[c["col"]]["b"] else f"?{hr[c['col']]['a']}|{hr[c['col']]['b']}"
            cols[c["col"]] = {"heading": name, "a": c["a"], "b": c["b"], "agree": c["agree"], "box": c["box"]}
        out_rows.append({"heading_row": rw["heading_row"], "y300": rw["y"], "cols": cols, "flags": flags})
    res = {"doc": sha, "headings": [[{"a": h["a"], "b": h["b"], "box": h["box"]} for h in hr] for hr in head_names],
           "rows": out_rows, "cells": len(cells), "disagree": [c for c in cells if not c["agree"]]}
    json.dump(res, open(outp, "w"), indent=1)
    print(json.dumps({"sha16": sha[:16], "heading_rows": len(hrows), "cells": len(cells),
                      "disagree": len(res["disagree"]), "rows": len(out_rows)}))
    for i, hr in enumerate(head_names):
        print("H", i, [h["a"] + ("" if h["a"] == h["b"] else f" |B:{h['b']}") for h in hr])
    for rw in out_rows:
        print(rw["heading_row"], {k: (v["a"] if v["agree"] else f"{v['a']} |B:{v['b']}") for k, v in sorted(rw["cols"].items())},
              rw["flags"] or "")


if __name__ == "__main__":
    main(*sys.argv[1:4])

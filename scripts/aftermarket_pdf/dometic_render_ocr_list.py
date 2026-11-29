"""Dometic (LaGrange) PageMaker parts lists whose text layer is unusable (private font encoding, e.g. RM2193 106800,
ice maker components 106600): the pages are rendered and read by OCR with word boxes.

Layout of a parts table (refrigerators, ice maker kits):
    Item No. / Index #   Part No.      A  B  C  D [E F]   Description
    10                   2951888003    A  B  C  D         Hinge, upper LH/lower RH
                         3108706.148   -  -  -  -  E      Shelf, Mounting        (second number for the index above)
Above each letter column the product / kit number is printed rotated 90 degrees (the column legend); a dash means
the part is not used on that product.  Exploded-assembly pages have no letter columns (Item No. | Part No. |
Description).

Never decode the private font: the text layer is ignored.  Two OCR passes (tesseract 5, TSV word boxes):
  pass A  page rendered at 300 dpi, grey, page segmentation mode 6
  pass B  page rendered at 400 dpi, thresholded, page segmentation mode 4
Cells are read by position under the letter columns (a column is "used" when a word containing a letter overlaps it,
otherwise "-"), the description is everything right of the last column.  Only rows on which both passes give the
same part number, cells and description are kept; the column legend is read the same way from the rotated header
(both passes must give the same numbers, one per column).
Rows whose cells do not cover every column get "(used on <legend> only)"; a partial row whose number is printed more
than once in the document is held (its applicability would be ambiguous), and so is a partial row without a legend.
OCR passes are not independent like two text-layer readers: every kept row must also be checked against the
rendered page image before loading.

Roof A/C lists (e.g. 620325.421) use "Index # | Description | Part No." with a Customer Option box beside the table:
`--ac` reads only the main table (the page is OCRed once to find the header, then the table area left of the box is
cropped and read by both passes; index, description and the number in the Part No. column).  A header with more than
one Part No. column (per-kit columns) is not read; the option boxes and NOTE numbers are reported, not read.

usage: python3 -I dometic_render_ocr_list.py [--ac] <pdf> <out.json>
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys

import pymupdf
from PIL import Image

NUM = re.compile(r"^(\d{10}|\d{5,7}\.\d{3})$")
LEG = re.compile(r"(?<![\d.])(\d{9}|\d{5,7}\.\d{3})(?![\d.])")
LETTERS = "ABCDEF"
DASHES = "-–—_~=."


def _render(page: pymupdf.Page, dpi: int, thresh: int | None) -> Image.Image:
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    return img.point(lambda v: 255 if v > thresh else 0) if thresh else img


def _tsv(img: Image.Image, psm: int) -> list[dict]:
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


def _text(img: Image.Image, psm: int) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm)], input=buf.getvalue(),
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")


def _lines(words: list[dict]) -> list[list[dict]]:
    by: dict = {}
    for w in words:
        by.setdefault(w["line"], []).append(w)
    lines = [sorted(v, key=lambda w: w["x0"]) for v in by.values()]
    return sorted(lines, key=lambda l: min(w["y0"] for w in l))


def _clean(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"[\s|]+$", "", s)    # a rendered page has no scan specks: keep a printed final "." ("ign.")


def _letter_cols(line: list[dict]) -> list[tuple[str, float]] | None:
    cols = []
    for w in line:
        t = w["t"]
        if len(t) <= 2 and t[0].upper() in LETTERS and (len(t) == 1 or t[1].lower() == t[0].lower()):
            cols.append((t[0].upper(), (w["x0"] + w["x1"]) / 2))
    if len(cols) >= 2 and "".join(c for c, _ in cols) == LETTERS[:len(cols)]:
        return cols
    return None


def read_page(page: pymupdf.Page, dpi: int, thresh: int | None, psm: int) -> dict | None:
    img = _render(page, dpi, thresh)
    s = dpi / 72.0
    lines = _lines(_tsv(img, psm))
    hi = None
    for i, l in enumerate(lines):
        ts = [w["t"] for w in l]
        if any(t.startswith("Part") for t in ts) and any(t.startswith("Description") for t in ts):
            hi = i
            break
    if hi is None:
        return None
    head = lines[hi]
    part_x0 = next(w["x0"] for w in head if w["t"].startswith("Part"))
    cols, letter_line = _letter_cols(head), hi
    if cols is None and hi + 1 < len(lines):
        cols = _letter_cols(lines[hi + 1])
        letter_line = hi + 1 if cols else hi
    hw = (min(b[1] - a[1] for a, b in zip(cols, cols[1:])) / 2) if cols else 0
    desc_x0 = (cols[-1][1] + hw) if cols else None
    # heading: the tallest line above the table header (running head = first line excluded)
    heads = [l for l in lines[1:hi] if re.search(r"[A-Za-z]{4,}", " ".join(w["t"] for w in l))
             and not re.search(r"\d{5}", " ".join(w["t"] for w in l))]
    # kit / product lines printed above the table ("3106581.006 W/O Heater (RM3662/RM3663-RM3862/RM3863)")
    kits = [" ".join(w["t"] for w in l) for l in lines[1:hi]
            if re.match(r"^(\d{9}|\d{5,7}\.\d{3}) [A-Za-z/]+ .*\S$", " ".join(w["t"] for w in l))]
    med = sorted(w["y1"] - w["y0"] for l in lines for w in l)[len([1 for l in lines for w in l]) // 2]
    big = [l for l in heads if max(w["y1"] - w["y0"] for w in l) >= 1.25 * med]
    heading = " ".join(w["t"] for w in big[-1]) if big else None
    rows, unread = [], []
    for l in lines[letter_line + 1:]:
        nums = [w for w in l if NUM.match(w["t"].rstrip(".,;:")) and w["x0"] >= part_x0 - 25 * s
                and (desc_x0 is None or w["x1"] < cols[0][1] - hw)]
        if not nums:
            for w in l:
                if LEG.search(w["t"]):
                    unread.append(w["t"])
            continue
        nw = nums[0]
        num = nw["t"].rstrip(".,;:")
        idx = " ".join(w["t"] for w in l if w["x1"] <= part_x0 - 2 * s)
        if desc_x0 is None:
            desc = [w["t"] for w in l if w["x0"] > nw["x1"]]
            cells = ""
        else:
            desc = [w["t"] for w in l if w["x0"] >= desc_x0]
            cells = ""
            for c, cx in cols:
                ov = [w for w in l if w is not nw and w["x0"] < desc_x0 and w["x1"] > cx - hw and w["x0"] < cx + hw]
                cells += c if any(re.search(r"[A-Za-z0-9]", w["t"]) for w in ov) else "-"
        rows.append({"idx": idx, "num": num, "cells": cells, "desc": _clean(" ".join(desc))})
    legend = None
    if cols:
        top = min(w["y0"] for w in lines[letter_line])
        box = (int(cols[0][1] - hw), max(0, int(top - 1.6 * 72 * s)), int(cols[-1][1] + hw), int(top - 1))
        crop = img.crop(box).rotate(-90, expand=True)
        found = LEG.findall(_text(crop, 6))
        legend = found if len(found) == len(cols) else {"unreadable": found}
    return {"rows": rows, "cols": "".join(c for c, _ in cols) if cols else "", "legend": legend,
            "heading": heading, "kits": kits, "unread": unread}


IDX = re.compile(r"^(?:[A-H]?\d{1,2}|[A-H])$")


def read_page_ac(page: pymupdf.Page, dpi: int, thresh: int | None, psm: int) -> dict | None:
    img = _render(page, dpi, thresh)
    s = dpi / 72.0
    lines = _lines(_tsv(img, 6))    # header search on the whole page: one uniform block keeps the header on one line
    head = None
    for l in lines:
        ts = [w["t"] for w in l]
        if ts and ts[0].startswith("Index") and any(t.startswith("Description") for t in ts) and any(t == "Part" for t in ts):
            head = l
            break
    if head is None:
        return None
    parts = [w for w in head if w["t"] == "Part"]
    if len(parts) != 1:
        return {"rows": [], "cols": "", "legend": None, "heading": None, "kits": [],
                "unread": ["several Part No. columns: not read"]}
    part_x0 = parts[0]["x0"]
    desc_x0 = next(w["x0"] for w in head if w["t"].startswith("Description"))
    y0 = min(w["y0"] for w in head)
    crop = img.crop((0, max(0, y0 - int(4 * s)), int(part_x0 + 1.05 * 72 * s), img.height))
    rows, unread = [], []
    for l in _lines(_tsv(crop, psm)):
        nums = [w for w in l if NUM.match(w["t"].rstrip(".,;:")) and w["x0"] >= part_x0 - 0.35 * 72 * s]
        if not nums:
            continue
        nw = nums[-1]
        # the index is whatever stands left of the Description column (OCR may read "A1" as "Al")
        idx = " ".join(w["t"] for w in l if w["x1"] < desc_x0 - 2 * s)
        desc = [w["t"] for w in l if w is not nw and w["x0"] < nw["x0"] and w["x1"] >= desc_x0 - 2 * s]
        rows.append({"idx": idx, "num": nw["t"].rstrip(".,;:"), "cells": "", "desc": _clean(" ".join(desc))})
    return {"rows": rows, "cols": "", "legend": None, "heading": None, "kits": [], "unread": unread}


def read(pdf: str, ac: bool = False) -> dict:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    doc = pymupdf.open(pdf)
    pages = {}
    for page in doc:
        fn = read_page_ac if ac else read_page
        a = fn(page, 300, None, 6)
        b = fn(page, 400, 160, 6 if ac else 4)    # psm 4 splits the cropped A/C table into columns
        if a and b:
            pages[page.number + 1] = (a, b)
    out, diffs, held, sections, legends, counts = [], [], [], {}, {}, {}
    # how often each number is printed: per page the larger of the two passes' counts (agreed or not)
    for pg, (a, b) in pages.items():
        ca, cb = {}, {}
        for r in a["rows"]:
            ca[r["num"]] = ca.get(r["num"], 0) + 1
        for r in b["rows"]:
            cb[r["num"]] = cb.get(r["num"], 0) + 1
        for n in set(ca) | set(cb):
            counts[n] = counts.get(n, 0) + max(ca.get(n, 0), cb.get(n, 0))
    for pg, (a, b) in pages.items():
        ka = [(r["num"], r["cells"], r["desc"]) for r in a["rows"]]
        kb = [(r["num"], r["cells"], r["desc"]) for r in b["rows"]]
        if ka != kb:
            diffs.append({"page": pg, "only_a": [r for r in ka if r not in kb], "only_b": [r for r in kb if r not in ka]})
        leg = a["legend"] if isinstance(a["legend"], list) and a["legend"] == b["legend"] else None
        legends[pg] = leg if leg else {"a": a["legend"], "b": b["legend"]}
        code = str(len(sections) + 1)
        sections[code] = f"pdf page {pg}" + (f": {a['heading']}" if a["heading"] and a["heading"] == b["heading"] else "") \
            + ("; " + "; ".join(a["kits"]) if a["kits"] and a["kits"] == b["kits"] else "")
        for num, cells, desc in [r for r in ka if r in kb]:
            out.append((pg, code, num, cells, desc, a["cols"], leg))
    seen, lines, repeated, n_on_page = set(), [], [], {}
    printed = counts
    for pg, code, num, cells, desc, cols, leg in out:
        note = ""
        if cells and "-" in cells:
            if printed[num] > 1:
                held.append({"page": pg, "number": num, "cells": cells, "description": desc,
                             "why": "partial applicability and the number is printed more than once"})
                continue
            if not leg:
                held.append({"page": pg, "number": num, "cells": cells, "description": desc,
                             "why": "partial applicability without an agreed column legend"})
                continue
            note = " (used on " + ", ".join(leg[i] for i, c in enumerate(cells) if c != "-") + " only)"
        if num in seen:
            repeated.append({"page": pg, "number": num, "description": desc + note})
            continue
        seen.add(num)
        n_on_page[pg] = n_on_page.get(pg, 0) + 1
        lines.append(f"{pg}|{n_on_page[pg]}|{num}|{(desc + note).replace('|', '/')}|{code}")
    unread = sorted({(pg, t) for pg, (a, b) in pages.items() for t in a["unread"] + b["unread"]})
    return {"doc": sha, "pages": doc.page_count, "agree": not diffs and bool(lines), "diffs": diffs,
            "numbers": len(seen), "repeated": repeated, "held": held, "legends": legends, "sections": sections,
            "unread": [{"page": p, "text": t} for p, t in unread], "rows": "\n".join(lines)}


def main(pdf: str, outp: str, ac: bool = False) -> None:
    r = read(pdf, ac)
    json.dump(r, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: r[k] for k in ("agree", "numbers", "sections", "legends", "diffs", "held", "repeated", "unread")},
                     ensure_ascii=False)[:8000])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--ac"]
    main(args[0], args[1], "--ac" in sys.argv[1:])

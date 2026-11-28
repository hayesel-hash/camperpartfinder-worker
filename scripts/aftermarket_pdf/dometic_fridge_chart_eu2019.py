"""Dometic "FRIDGE REPLACEMENT CHART for absorption & compressor fridges 2019" (EU, InDesign, A4 landscape).

Each page: EXISTING REFRIGERATOR (Model | Year discont. | Capacity | Dimensions | Ignition) ->
REPLACEMENT REFRIGERATOR (Nearest replacement | Capacity | Dimensions without door / with door | Ignition |
Comments).  Pages 2-7 are Dometic -> Dometic; page 8 is "THETFORD REFRIGERATORS" (Thetford models with
Dometic's nearest replacement).  This reader returns the rows of one section (default: THETFORD).

Rows: the model cell may wrap ("N90 DeLuxe/" + "Premium LCD") and the other cells are vertically centred, so a
row is anchored on its replacement-model cell (x 315-400, "RM..."), and the row band runs halfway to the
neighbouring anchors.  "No direct replacement" rows have no anchor and are reported as unread.

Two independent passes:
  pass A  pymupdf word boxes
  pass B  pdfplumber words (x_tolerance 1.5)
Only rows on which both passes agree on every cell are returned.  Numbers are kept as printed;
`dometic_number` drops the space Dometic prints inside EU model names ("RMS 8400" -> "RMS8400", the form
of Dometic's US chart "RM2351"), and the printed form travels with the row.
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

COLS = [("model", 0, 95), ("year", 95, 140), ("capacity", 140, 183), ("dims", 183, 254), ("ignition", 254, 315),
        ("replacement", 315, 402), ("capacity2", 402, 452), ("dims_without_door", 452, 526),
        ("dims_with_door", 526, 605), ("ignition2", 605, 662), ("comments", 662, 842)]
ANCHOR = re.compile(r"^RM[A-Z]?$")


def _col(x: float) -> str | None:
    for name, a, b in COLS:
        if a <= x < b:
            return name
    return None


def _rows(words: list[tuple[float, float, float, float, str]], section: str) -> tuple[list[dict], list[str]]:
    """words: (x0, top, x1, bottom, text) in PDF points."""
    words = sorted(words, key=lambda w: (round(w[1]), w[0]))
    # section band: from the section heading to the next heading / footer
    heads = [w for w in words if w[0] < 40 and re.fullmatch(r"[A-Z]+", w[4]) and any(
        v[4] == "REFRIGERATORS" and abs(v[1] - w[1]) < 2 for v in words)]
    start = next((w[3] for w in heads if w[4] == section), None)
    if start is None:
        return [], []
    later = [w[1] for w in heads if w[1] > start + 2]
    footer = min([w[1] for w in words if w[4] in ("To", "DOMETIC") and w[1] > start and w[0] < 60] + [10_000])
    stop = min(later + [footer])
    band = [w for w in words if start < (w[1] + w[3]) / 2 < stop]
    anchors = sorted({round((w[1] + w[3]) / 2, 1) for w in band if _col(w[0]) == "replacement" and ANCHOR.match(w[4])})
    rows, unread = [], []
    for i, y in enumerate(anchors):
        lo = start if i == 0 else (anchors[i - 1] + y) / 2
        hi = stop if i == len(anchors) - 1 else (y + anchors[i + 1]) / 2
        cells: dict[str, list] = {}
        for w in band:
            ym = (w[1] + w[3]) / 2
            if lo <= ym < hi:
                c = _col(w[0])
                if c:
                    cells.setdefault(c, []).append(w)
        row = {}
        for name, _, _ in COLS:
            ws = sorted(cells.get(name, []), key=lambda w: (round((w[1] + w[3]) / 2 / 3), w[0]))
            row[name] = re.sub(r"\s+", " ", " ".join(w[4] for w in ws)).replace("/ ", "/ ").strip()
        rows.append(row)
    # model-column lines with no anchor in their band = unread rows (e.g. "No direct replacement")
    anchored = set()
    for r in rows:
        anchored.add(r["model"])
    return rows, unread


def pass_a(path: str, page: int, section: str):
    doc = pymupdf.open(path)
    ws = [(w[0], w[1], w[2], w[3], w[4]) for w in doc[page - 1].get_text("words")]
    return _rows(ws, section)


def pass_b(path: str, page: int, section: str):
    with pdfplumber.open(path) as pdf:
        ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in
              pdf.pages[page - 1].extract_words(x_tolerance=1.5, keep_blank_chars=False)]
    return _rows(ws, section)


def read(path: str, page: int = 8, section: str = "THETFORD") -> dict:
    a, _ = pass_a(path, page, section)
    b, _ = pass_b(path, page, section)
    agreed, disagreed = [], []
    for ra, rb in zip(a, b):
        (agreed if ra == rb else disagreed).append({"a": ra, "b": rb} if ra != rb else ra)
    if len(a) != len(b):
        disagreed.append({"row_count_a": len(a), "row_count_b": len(b)})
    for r in agreed:
        r["dometic_number"] = r["replacement"].replace(" ", "")
        r["model_code"] = r["model"].split(" ")[0].rstrip("/")
    return {"page": page, "section": section, "rows": agreed, "disagreed": disagreed}


if __name__ == "__main__":
    out = read(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8, sys.argv[3] if len(sys.argv) > 3 else "THETFORD")
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)

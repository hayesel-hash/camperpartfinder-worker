"""Gwaza Farmpower Trailer Parts Catalogue (edition 22, November 2024), trailer chapter (PDF pp 22-109, read from the 28 Drive
splits named "PDF pp NNN-MMM"): Gwaza part numbers with an Ifor Williams "Pop Ref" (popular reference) code.

Two layouts carry the codes: a "POP. REF" table column on the row of the part number (wheels, PDF pp 54-55), and
"Pop Ref: <code>." notes printed in the description under the part number (pp 59-70, under "SUITABLE FOR IFOR WILLIAMS").
Every page says "Where shown OE number is for reference only" and the contents page says the parts are Gwaza's own and not
made by the OE manufacturer, so each pair is an attributed reference by Gwaza - never a verified replacement.

Codes are kept exactly as printed: a letter O after P (PO140) stays O; correcting it to zero needs separate Ifor Williams
evidence. Held: a code printed for two different Gwaza parts on the same page (AS0558), a code list whose later members are
incomplete ("KS0825 / 826 / 827"), and codes with no part-number row above them on the page.

Pass A pymupdf words, pass B pdfplumber words. A row's part number is the 3-5 digit word in the part-number column (x < 95)
in the same row band as the code (bands = horizontal rules that start left of the part numbers). A pair is kept when both passes agree on (page, part, code).

usage: python -I gwaza_pop_refs.py <split.pdf> <first_pdf_page>
"""
from __future__ import annotations

import json
import re
import sys

POP = re.compile(r"Pop\.?\s*Ref:?\s*([A-Z0-9][A-Z0-9/ .-]*?)\.?\s*$", re.I)
CODE = re.compile(r"^[A-Z]{1,3}\d{3,6}(?:/[A-Z0-9]{1,3})?[A-Z]?$")
PART = re.compile(r"^\d{3,5}$")


def _codes_from_words(words):
    """words: [(x0, top, text)] sorted by top, x. Returns [(x0, top, raw_code_text)] for each Pop Ref note or POP. REF cell."""
    out = []
    lines = {}
    for w in words:
        key = next((k for k in lines if abs(k - w[1]) < 2.5), w[1])
        lines.setdefault(key, []).append(w)
    head_x = None
    for top in sorted(lines):
        ws = sorted(lines[top])
        text = " ".join(w[2] for w in ws)
        if re.search(r"POP\.\s*REF|\bOEM\b", text) and not re.search(r"Pop\s*Ref:|OEM:", text, re.I):
            hx = [w for w in ws if w[2].upper().startswith("POP") or w[2] == "OEM"]
            head_x = hx[0][0] if hx else None
            continue
        for m in re.finditer(r"(Pop\s*Ref|OEM):\s*((?:[A-Z0-9/]+(?:\s*/\s*[A-Z0-9]+)*))", text, re.I):
            first = next(w for w in ws if w[2].lower().startswith("pop") or "Ref:" in w[2] or w[2].startswith("OEM"))
            out.append((first[0], top, m.group(2).strip(" ."), "OEM label" if m.group(1).upper() == "OEM" else "Pop Ref note"))
        if head_x is not None:
            for w in ws:
                if abs(w[0] - head_x) < 25 and CODE.match(w[2].rstrip(".")):
                    out.append((w[0], top, w[2].rstrip("."), "column"))
    return out


def _pairs(words, page, seps):
    """seps: y of the horizontal rules that cross the part-number column (row boundaries). A code belongs to the part number
    printed in the same row band (the part number is centred vertically in its row, so 'nearest above' is wrong)."""
    parts = [w for w in words if w[0] < 95 and PART.match(w[2])]
    px = min([p[0] for p in parts] or [70])
    seps = sorted({y for x0, y in seps if x0 < px - 2})  # rules that start left of the part numbers = row boundaries
    band = lambda y: (max([s for s in seps if s <= y + 1] or [0]), min([s for s in seps if s > y + 1] or [10 ** 6]))
    rows = []
    for x, top, raw, how in _codes_from_words(words):
        b = band(top)
        inside = [p for p in parts if b[0] <= p[1] < b[1]]
        if len(inside) != 1:
            rows.append({"page": page, "part": None, "raw": raw, "how": how, "code_top": round(top),
                         "hold": f"{len(inside)} part numbers in the code's row band {b}"})
            continue
        p = inside[0]
        rows.append({"page": page, "part": p[2], "raw": raw, "how": how, "part_top": round(p[1]), "code_top": round(top),
                     "band": [round(b[0]), round(b[1])]})
    return rows


def pass_a(path, first):
    import pymupdf

    out = []
    for i, page in enumerate(pymupdf.open(path)):
        ws = [(w[0], w[1], w[4]) for w in page.get_text("words")]
        seps = {(d["rect"].x0, d["rect"].y0) for d in page.get_drawings()
                if d["rect"].height < 3 and d["rect"].width > 150 and 0 <= d["rect"].x0 < 120}
        out += _pairs(sorted(ws, key=lambda w: (w[1], w[0])), first + i, seps)
    return out


def pass_b(path, first):
    import pdfplumber

    out = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            # the catalogue is laid out in spreads: each page carries the whole spread's text, clipped to one half; pymupdf
            # honours the clip, pdfplumber does not, so keep only words inside the page box. use_text_flow: some cells are
            # overprinted with runs of spaces that otherwise split a code into single characters
            W, H = page.width, page.height
            ws = [(w["x0"], w["top"], w["text"]) for w in page.extract_words(use_text_flow=True)
                  if 0 <= w["x0"] and w["x1"] <= W and 0 <= w["top"] and w["bottom"] <= H]
            seps = {(l["x0"], l["top"]) for l in page.lines + page.rects + page.curves
                    if l["height"] < 3 and l["width"] > 150 and 0 <= l["x0"] < 120}
            out += _pairs(sorted(ws, key=lambda w: (w[1], w[0])), first + i, seps)
    return out


def split_codes(raw: str) -> list[dict]:
    """'KS0825 / 826 / 827' -> KS0825 kept, 826 and 827 held as incomplete; 'P05931/BE' stays one code."""
    bits = [b.strip() for b in re.split(r"\s+/\s+", raw)]
    out = []
    for b in bits:
        if CODE.match(b):
            out.append({"code": b})
        else:
            out.append({"code": b, "hold": "incomplete number as printed (shares the prefix of the code before it)"})
    return out


def read(path: str, first: int) -> dict:
    a, b = pass_a(path, first), pass_b(path, first)
    key = lambda r: (r["page"], r["part"], r["raw"])
    kb = {key(r) for r in b}
    agreed = [r for r in a if key(r) in kb]
    return {"pass_a": len(a), "pass_b": len(b), "agreed": agreed,
            "only_a": [r for r in a if key(r) not in kb], "only_b": [r for r in b if key(r) not in {key(x) for x in a}]}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], int(sys.argv[2])), indent=1))

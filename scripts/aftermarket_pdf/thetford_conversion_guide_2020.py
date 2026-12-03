"""Thetford "Conversion overview" refrigerator guide, 09/20 edition (3 A3-landscape pages: table top, large and 12V).

Layout (unlike the 01/24 chart read by thetford_conversion_chart.py): pairs of boxes. A grey "current model" box holds
one or more sections, each headed by a printed brand label ("Thetford", "Dometic", "Dometic *") with its own
"Model | Depth | Door" header line; the blue box to its right is titled "Thetford <family>" (N4080, T2160 ...) and its
"Model | Depth | Door | Operation" table lists the replacement model numbers. "Dometic *" sections are explained by the
footnote "These models fit in the enclosure but are not a one to one replacement". A column under the "AUSTRALIA" banner
(page 2) is kept as market "Australia".

Pass A: pymupdf words; model lines go to the nearest depth value of their section (cells are vertically centred).
Pass B: pdfplumber words; model lines are grouped into cells by vertical gaps. Both passes must give the same rows.
A row's brand is only the label printed on its own section; nothing is inferred.

Usage: python3 -I thetford_conversion_guide_2020.py <pdf>  -> JSON {"rows": [...], "agree": bool}
"""
from __future__ import annotations

import json
import re
import sys

LABELS = ("Thetford", "Dometic")
SECTION_TITLES = {1: "TABLE TOP ABSORPTION REFRIGERATORS", 2: "LARGE ABSORPTION REFRIGERATORS", 3: "12V REFRIGERATORS"}


def _line_groups(words, tol=3.0):
    """words = (x0, top, x1, bottom, text) -> list of lines (top, [words sorted by x])."""
    out = []
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        if out and abs(out[-1][0] - w[1]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(t, sorted(ws, key=lambda w: w[0])) for t, ws in out]


def _labels(words):
    """Brand labels (big bold words, height >= 13): grey sections and blue titles."""
    big = [w for w in words if w[4] in LABELS and (w[3] - w[1]) >= 13]
    sections, titles = [], []
    for w in big:
        same = [v for v in words if abs(v[1] - w[1]) < 4 and w[2] < v[0] < w[2] + 60 and (v[3] - v[1]) >= 11]
        model = [v for v in same if re.fullmatch(r"[NT]\d{4}", v[4])]
        star = any(v[4] == "*" for v in same) or w[4].endswith("*")
        if model:
            titles.append({"x0": w[0], "top": w[1], "family": model[0][4]})
        else:
            sections.append({"x0": w[0], "top": w[1], "brand": w[4], "star": star, "cx": (w[0] + w[2]) / 2})
    return sections, titles


def _header(words, label_x0, y0, y1):
    """The first 'Model' header word of the box whose label starts at label_x0 (labels are centred in their box, so
    the box's Model header starts less than 100 pt left of the label), and the Depth column x."""
    ms = sorted([w for w in words if w[4] == "Model" and label_x0 - 100 < w[0] < label_x0 and y0 <= w[1] < y1],
                key=lambda w: w[1])
    if not ms:
        return None
    m = ms[0]
    depth = [w for w in words if w[4] == "Depth" and abs(w[1] - m[1]) < 3 and m[0] < w[0] < m[0] + 200]
    return m, (depth[0][0] if depth else None)


def _cells(words, m, depth_x, y_end, mode):
    """Model cells under header word m, down to y_end. mode 'nearest' (pass A) or 'gaps' (pass B)."""
    body = [w for w in words if m[3] + 1 < w[1] < y_end and m[0] - 2 <= w[0] < depth_x - 3]
    lines = _line_groups(body)
    if mode == "gaps":
        cells, prev = [], None
        for top, ws in lines:
            txt = " ".join(w[4] for w in ws)
            if prev is None or top - prev > 13:
                cells.append([txt])
            else:
                cells[-1].append(txt)
            prev = top
        return [" / ".join(c) for c in cells]
    depths = [t for t, ws in _line_groups([w for w in words if m[3] + 1 < w[1] < y_end and depth_x - 2 <= w[0] < depth_x + 25
                                           and re.match(r"\d", w[4])])]
    if not depths:
        return []
    cells = {d: [] for d in depths}
    for top, ws in lines:
        d = min(depths, key=lambda d: abs(d - top))
        cells[d].append(" ".join(w[4] for w in ws))
    return [" / ".join(cells[d]) for d in depths if cells[d]]


def split_models(cell: str) -> list[str]:
    parts = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"(?:\s*/\s*)+", cell)]
    return [p for p in parts if p]


def _read_page(words, pno, width, mode):
    sections, titles = _labels(words)
    footer = min([w[1] for w in words if w[4] in ("Provided", "*") and (w[3] - w[1]) < 12 and w[0] < 60] or [10_000])
    aus = [w for w in words if w[4] == "AUSTRALIA"]
    aus_x = aus[0][0] - 40 if aus else None
    rows = []
    for t in titles:
        # grey box: the section labels in the column left of the title, from the title's top down to the next title
        below = [u["top"] for u in titles if abs(u["x0"] - t["x0"]) < 30 and u["top"] > t["top"] + 5]
        y_end = min(below + [footer]) - 2
        col = [s for s in sections if t["x0"] - 260 < s["x0"] < t["x0"] - 60 and t["top"] - 8 <= s["top"] < y_end]
        col.sort(key=lambda s: s["top"])
        if not col:
            continue
        bh = _header(words, t["x0"], t["top"], y_end)
        if not bh or bh[1] is None:
            continue
        repl = []
        for c in _cells(words, bh[0], bh[1], y_end, mode):
            repl += split_models(c)
        for i, s in enumerate(col):
            s_end = col[i + 1]["top"] - 2 if i + 1 < len(col) else y_end
            h = _header(words, s["x0"], s["top"], s_end)
            if not h or h[1] is None:
                continue
            for cell in _cells(words, h[0], h[1], s_end, mode):
                for model in split_models(cell):
                    rows.append({
                        "page": pno, "section": SECTION_TITLES.get(pno, ""), "replacement_family": t["family"],
                        "brand_label": s["brand"] + (" *" if s["star"] else ""), "installed_cell": cell,
                        "installed_model": model, "replacements": repl,
                        "market": "Australia" if aus_x is not None and t["x0"] > aus_x else "",
                    })
    return rows


def pass_a(path):
    import pymupdf
    out = []
    with pymupdf.open(path) as doc:
        for i, page in enumerate(doc):
            words = [tuple(w[:5]) for w in page.get_text("words")]
            out += _read_page(words, i + 1, page.rect.width, "nearest")
    return out


def pass_b(path):
    import pdfplumber
    out = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words(keep_blank_chars=False)]
            out += _read_page(words, i + 1, page.width, "gaps")
    return out


def norm_number(model: str) -> str:
    return model.replace(" ", "")


def hold_reason(row: dict, replacement: str) -> str | None:
    if row["brand_label"] != "Dometic":
        if row["brand_label"] == "Dometic *":
            return "'Dometic *' section: Thetford's footnote says these models fit in the enclosure but are not a one to one replacement"
        return "same maker (Thetford installed model)"
    if re.search(r"[+()]", row["installed_model"] + replacement):
        return "number printed with '+' or brackets (e.g. N4080-E+, RM 7651 L+, RC10.4.90(S)(T)); the parts table cannot hold it exactly - format decision for Larry"
    if not re.fullmatch(r"(RM|RMS|RML|RMD|RMDX|RC|RCD) ?\d{2,4}(\.\d+)?[A-Z]{0,2}( L)?", row["installed_model"]) or \
            re.fullmatch(r"RM \d{3}", row["installed_model"]):
        return "installed model printed in an unexpected form (e.g. 'RM 401' between RM 7400 and RM 7405 - not corrected)"
    return None


def read(path):
    key = lambda r: json.dumps(r, sort_keys=True)
    a, b = sorted(pass_a(path), key=key), sorted(pass_b(path), key=key)
    return {"agree": a == b, "rows": a, "rows_b": b if a != b else None}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), indent=1, ensure_ascii=False))

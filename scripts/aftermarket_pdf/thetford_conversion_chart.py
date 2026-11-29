"""Thetford "Conversion overview" refrigerator replacement chart (01/24, 3 A3-landscape pages: table top,
large and 12V compressor refrigerators).

Each table group starts with an "INSTALLED MODEL | THETFORD REPLACEMENT / REPLACEMENT MODEL" header bar and a
sub-header line ("Depth | Door | Wheel arch | ... | Model | Display/Operation | ..."). The installed-model column
holds one cell per installed model row; a row's brand is either the Thetford logo (an image inside the cell),
a printed label ("Dometic", "Dometic model", "Thetford model") on the cell's first line, or nothing. The
replacement column is one cell spanning the whole group ("N4145-E+ N4145-A", "T2160", or a "No 1:1 replacement
available ..." paragraph).

Pass A: pymupdf words + pymupdf drawings (cell rectangles). Pass B: pdfplumber words + pdfplumber rects.
Both passes must give the same rows. Rows are never given a brand that is not printed on the row itself.

Usage: python3 -I thetford_conversion_chart.py <pdf>  -> JSON rows on stdout
"""
from __future__ import annotations

import json
import re
import sys

LABELS = {"Dometic": "Dometic", "Dometic model": "Dometic", "Thetford model": "Thetford"}


def _lines(words, x0, x1, y0, y1):
    """words = (x0, top, x1, bottom, text); returns text lines (top-sorted) of words whose centre is inside."""
    sel = [w for w in words if x0 <= (w[0] + w[2]) / 2 < x1 and y0 <= (w[1] + w[3]) / 2 < y1]
    sel.sort(key=lambda w: (round((w[1] + w[3]) / 2), w[0]))
    out, cur, cy = [], [], None
    for w in sel:
        c = (w[1] + w[3]) / 2
        if cy is not None and abs(c - cy) > 3:
            out.append(" ".join(t[4] for t in sorted(cur)))
            cur = []
        cur.append(w)
        cy = c if cy is None or abs(c - cy) > 3 else cy
    if cur:
        out.append(" ".join(t[4] for t in sorted(cur)))
    return out


def _join(lines):
    """Cell lines are model lists; a line that does not end with "/" still ends a model."""
    return re.sub(r"\s*/\s*(/\s*)+", " / ", " / ".join(lines)).strip()


def _read(words, hsegs, images, width):
    rows = []
    half = width / 2
    for side in (0, 1):
        hx0, hx1 = (0, half) if side == 0 else (half, width)
        sw = [w for w in words if hx0 <= w[0] < hx1]
        heads = sorted({round(w[1]) for w in sw if w[4] in ("INSTALLED", "INSTALLATED")})
        footer = min([w[1] for w in words if w[4] == "Provided"] or [10_000])
        for gi, hy in enumerate(heads):
            gy1 = heads[gi + 1] - 2 if gi + 1 < len(heads) else footer - 2
            # stop the group at a blue title ("Table top - ...", "Large - ...", "AUSTRALIAN MODELS")
            titles = [w[1] for w in sw if w[4] in ("Table", "Large", "Small", "AUSTRALIAN") and hy < w[1] < gy1 and w[3] - w[1] > 11]
            if titles:
                gy1 = min(titles) - 2
            sub = [w for w in sw if hy + 8 < w[1] < hy + 30]
            depth = [w for w in sub if w[4] == "Depth"]
            if not depth:
                continue
            inst_x1 = min(depth, key=lambda w: w[0])[0] - 2
            sub_y = min(w[3] for w in sub)
            model = [w for w in sub if w[4] == "Model"]
            if model:
                mx0 = model[0][0] - 3
                nxt = [w[0] for w in sub if w[0] > model[0][2] + 1]
                mx1 = min(nxt) - 3
            else:
                head_repl = [w for w in sw if abs(round(w[1]) - hy) <= 2 and w[4] == "THETFORD"]
                mx0, mx1 = head_repl[0][0] - 3, hx1
            # row boundaries in the installed column
            ys = sorted({round(y, 0) for (y, sx0, sx1) in hsegs if sx0 <= hx0 + 40 <= sx1 and sub_y < y < gy1 and sx0 >= hx0 - 5})
            bounds = [sub_y] + ys + [gy1]
            # without a "Model" sub-header the replacement cell is a paragraph that starts level with the sub-header
            repl = " ".join(_lines(words, mx0, mx1, (sub_y + 1) if model else (hy + 8), gy1))
            repl_specs = " ".join(_lines(words, mx1, hx1, sub_y + 1, gy1)) if model else ""
            above = [w for w in sw if w[1] < hy - 2 and w[4] in ("Table", "Large", "Small", "AUSTRALIAN") and w[3] - w[1] > 11]
            title = ""
            if above:
                ty = max(w[1] for w in above)
                title = " ".join(_lines(words, hx0, hx1, ty - 1, ty + 14)[:1])
            for a, b in zip(bounds, bounds[1:]):
                if b - a < 6:
                    continue
                cell = _lines(words, hx0, inst_x1, a + 0.5, b - 0.5)
                if not cell:
                    continue
                logo = any(ix0 >= hx0 - 2 and ix1 <= inst_x1 + 2 and iy0 >= a - 2 and iy1 <= b + 2 for (ix0, iy0, ix1, iy1) in images)
                label = LABELS.get(cell[0])
                if label:
                    brand, basis, models_txt = label, "label:" + cell[0], _join(cell[1:])
                elif logo:
                    brand, basis, models_txt = "Thetford", "logo", _join(cell)
                else:
                    brand, basis, models_txt = None, "none", _join(cell)
                specs = " ".join(_lines(words, inst_x1, mx0 if model else mx0, a + 0.5, b - 0.5))
                rows.append({"side": side, "group": gi, "title": title, "brand": brand, "brand_basis": basis,
                             "installed": models_txt, "installed_specs": specs, "replacement": repl,
                             "replacement_specs": repl_specs})
    return rows


def pass_a(path):
    import pymupdf
    doc = pymupdf.open(path)
    out = []
    for pno, page in enumerate(doc):
        words = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
        hs = []
        for dr in page.get_drawings():
            for it in dr["items"]:
                if it[0] == "re" and it[1].height < 1.5 and it[1].width > 20:
                    hs.append((it[1].y0, it[1].x0, it[1].x1))
                elif it[0] == "l" and abs(it[1].y - it[2].y) < 0.5 and abs(it[1].x - it[2].x) > 20:
                    hs.append((it[1].y, min(it[1].x, it[2].x), max(it[1].x, it[2].x)))
        imgs = [tuple(i["bbox"]) for i in page.get_image_info()]
        for r in _read(words, hs, imgs, page.rect.width):
            r["page"] = pno + 1
            out.append(r)
    return out


def pass_b(path):
    import pdfplumber
    out = []
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words(keep_blank_chars=False, use_text_flow=False)]
            hs = [(r["top"], r["x0"], r["x1"]) for r in page.rects if r["height"] < 1.5 and r["width"] > 20]
            hs += [(l["top"], min(l["x0"], l["x1"]), max(l["x0"], l["x1"])) for l in page.lines if abs(l["top"] - l["bottom"]) < 0.5 and abs(l["x1"] - l["x0"]) > 20]
            imgs = [(i["x0"], i["top"], i["x1"], i["bottom"]) for i in page.images]
            for r in _read(words, hs, imgs, float(page.width)):
                r["page"] = pno + 1
                out.append(r)
    return out


def norm_model(m: str) -> str:
    return re.sub(r"\s+", " ", m).strip()


def split_models(txt: str) -> list[str]:
    return [norm_model(x) for x in re.split(r"\s*/\s*", txt) if x.strip()]


def number_of(model: str) -> str:
    """Dometic EU model names are printed with a space ("RM 6501"); the DB form drops it (RM6501)."""
    return model.replace(" ", "")


def replacement_models(repl: str) -> list[str]:
    toks = repl.split()
    return [t for t in toks if re.match(r"^(N\d{4}|T\d{4})", t)]


def read(path):
    a, b = pass_a(path), pass_b(path)
    key = lambda r: (r["page"], r["side"], r["group"], r["title"], r["brand"] or "", r["installed"], r["installed_specs"], r["replacement"], r["replacement_specs"])
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    return {"pass_a": a, "agree": ka == kb, "only_a": sorted(set(ka) - set(kb)), "only_b": sorted(set(kb) - set(ka))}


if __name__ == "__main__":
    res = read(sys.argv[1])
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)

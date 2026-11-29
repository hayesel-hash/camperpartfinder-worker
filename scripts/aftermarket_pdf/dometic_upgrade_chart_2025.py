"""Dometic "Upgrading from <brand> to Dometic" refrigerator charts (Dometic "Home Anywhere" RV Product Catalog 2025,
REFRIGERATORS spread, printed pp 86-87 = PDF page 44, right-hand page).

Layout (right half of a 1224-pt spread, x > 612): three sections headed "Upgrading from Norcold / Instamatic / Sibir to
Dometic", each a table
    <Brand> Model | Height | Width | Depth | Dometic Model | Height | Width | Depth
with dimensions printed in inches (usually with a closing quote, sometimes without: "20.5", "29.75" - kept as printed).
The options cell may end in "(closest option)" (Dometic's own wording: kept as a qualifier on every pair of that row).
The left-hand page ("Replacing Older Models": old Dometic -> Dometic, "No Direct Replacement") is same-maker and is not
read here.

Two independent passes over the same page:
  pass A  pymupdf spans (each table cell is one span), cut into columns by the header spans' x
  pass B  pdfplumber words, joined per column by the header words' x
Only rows both passes give identically are returned.  Splitting reuses dometic_fridge_replacement_chart.py rules, with
two extra holds (never infer): a bare number after a prefixed model in the ORIGINAL-model cell ("N510, 512": Norcold 512
or N512 is not stated) and a slash pair whose second model has a different base ("N841/N871.3": printed in the N841 row,
possibly a misprint - not corrected).
usage: python3 -I dometic_upgrade_chart_2025.py <pdf> [pdf_page=44]
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from dometic_fridge_replacement_chart import split_options  # noqa: E402

SECTION = re.compile(r"^Upgrading from (Norcold|Instamatic|Sibir) to Dometic$")
HEADER_KEYS = ("model", "h", "w", "d", "opt", "h2", "w2", "d2")
CLOSEST = "(closest option)"
X_MIN = 612.0


def _sp(s: str) -> str:
    return " ".join((s or "").split())


def _cuts(xs: list[float]) -> list[tuple[str, float, float]]:
    """header cell left edges -> column ranges (each column runs to the next header's left edge)"""
    xs = sorted(xs)
    out = []
    for i, k in enumerate(HEADER_KEYS):
        lo = xs[i] - 3
        hi = xs[i + 1] - 3 if i + 1 < len(xs) else 10_000
        out.append((k, lo, hi))
    return out


def _assign(cells: list[tuple[float, str]], cuts) -> dict:
    row = {k: [] for k in HEADER_KEYS}
    for x, t in sorted(cells):
        for k, lo, hi in cuts:
            if lo <= x < hi:
                row[k].append(t)
                break
    return {k: _sp(" ".join(v)) for k, v in row.items()}


def pass_a(page) -> list[dict]:
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["bbox"][0] >= X_MIN and _sp(s["text"]):
                    lines.append((round(s["bbox"][3], 1), s["bbox"][0], _sp(s["text"])))
    lines.sort()
    groups: list[list] = []
    for y, x, t in lines:
        if groups and abs(groups[-1][0] - y) < 2.5:
            groups[-1][1].append((x, t))
        else:
            groups.append([y, [(x, t)]])
    return _rows(groups)


def pass_b(plpage) -> list[dict]:
    words = [w for w in plpage.extract_words(use_text_flow=False, keep_blank_chars=False) if w["x0"] >= X_MIN]
    words.sort(key=lambda w: (round(w["bottom"], 1), w["x0"]))
    groups: list[list] = []
    for w in words:
        if groups and abs(groups[-1][0] - w["bottom"]) < 2.5:
            groups[-1][1].append((w["x0"], w["text"]))
        else:
            groups.append([w["bottom"], [(w["x0"], w["text"])]])
    # words of one cell: merge neighbours closer than 6 pt so the header "Norcold Model" is one cell like pass A
    merged = []
    for y, ws in groups:
        ws.sort()
        cells: list[list] = []
        for x, t in ws:
            if cells and x - cells[-1][2] < 6.0:
                cells[-1][1] += " " + t
                cells[-1][2] = x + 3.6 * len(t)
            else:
                cells.append([x, t, x + 3.6 * len(t)])
        merged.append([y, [(c[0], c[1]) for c in cells]])
    return _rows(merged)


def _rows(groups) -> list[dict]:
    rows, brand, cuts = [], None, None
    for _, cells in groups:
        text = _sp(" ".join(t for _, t in sorted(cells)))
        m = SECTION.match(text)
        if m:
            brand, cuts = m.group(1), None
            continue
        if brand is None:
            continue
        if cuts is None:
            if text.startswith(f"{brand} Model") and "Dometic Model" in text:
                xs = [x for x, t in sorted(cells) for _ in [0]]
                # header cells: "<brand> Model", Height, Width, Depth, "Dometic Model", Height, Width, Depth
                hdr = []
                for x, t in sorted(cells):
                    for part in ([t] if t in (f"{brand} Model", "Dometic Model") else t.split()):
                        hdr.append((x, part))
                if [p for _, p in hdr] != [f"{brand} Model", "Height", "Width", "Depth", "Dometic Model", "Height", "Width", "Depth"]:
                    raise ValueError(f"unexpected header {hdr}")
                cuts = _cuts([x for x, _ in hdr])
            continue
        r = _assign(cells, cuts)
        if not r["model"] or not r["opt"]:
            if any(r.values()) and not text.isupper():  # a row without model / options cell: report, never guess
                rows.append({"brand": brand, **r, "broken": True})
            continue
        rows.append({"brand": brand, **r})
    return rows


def split_models_2025(cell: str) -> tuple[list[str], list[dict]]:
    models, held = [], []
    prefix = None
    for tok in [t.strip() for t in cell.split(",") if t.strip()]:
        if "/" in tok:
            a, b = tok.split("/", 1)
            if b.startswith(a + "."):  # N300/N300.3: second model is the first plus a suffix
                models += [a, b]
            else:
                models.append(a)
                held.append({"model": b, "reason": f"second model {b!r} in {tok!r} is not {a!r} plus a suffix (possible misprint, not corrected)"})
            prefix = re.match(r"^([A-Z]*)", a).group(1)
            continue
        if re.fullmatch(r"\d+", tok) and prefix:
            held.append({"model": tok, "reason": f"bare {tok!r} after a {prefix!r}-prefixed model in {cell!r}: {tok} or {prefix}{tok} is not stated"})
            continue
        models.append(tok)
        prefix = re.match(r"^([A-Z]*)", tok).group(1)
    return models, held


def read(path: str, pdf_page: int = 44) -> dict:
    doc = pymupdf.open(path)
    page = doc[pdf_page - 1]
    a = pass_a(page)
    with pdfplumber.open(path) as pl:
        b = pass_b(pl.pages[pdf_page - 1])
    if a != b:
        diffs = [(x, y) for x, y in zip(a, b) if x != y]
        raise SystemExit(f"passes disagree: {len(a)} vs {len(b)} rows; first diffs {diffs[:3]}")
    printed_in_full = set(re.findall(r"\b[A-Z]{2,3}\d{3,4}\b", page.get_text()))
    pairs, held = [], []
    for r in a:
        if r.get("broken"):
            held.append({"brand": r["brand"], "row": r, "reason": "row without a model or options cell"})
            continue
        opt = r["opt"]
        closest = opt.endswith(CLOSEST)
        if closest:
            opt = opt[: -len(CLOSEST)].strip()
        if "(" in opt or ")" in opt or "." in opt:
            held.append({"brand": r["brand"], "row": r, "reason": f"options cell not a plain model list: {r['opt']!r}"})
            continue
        models, mheld = split_models_2025(r["model"])
        for h in mheld:
            held.append({"brand": r["brand"], "model_cell": r["model"], "options": r["opt"], **h})
        dims_o = {"height": r["h"], "width": r["w"], "depth": r["d"]}
        dims_r = {"height": r["h2"], "width": r["w2"], "depth": r["d2"]}
        row_text = (f"Upgrading from {r['brand']} to Dometic: {r['model']} ({r['h']} x {r['w']} x {r['d']}) -> {r['opt']} "
                    f"({r['h2']} x {r['w2']} x {r['d2']})")
        for o in split_options(opt, printed_in_full):
            if o["number"] is None:
                held.append({"brand": r["brand"], "model_cell": r["model"], "options": r["opt"], "reason": o["hold"]})
                continue
            for mdl in models:
                pairs.append({"oem_brand": r["brand"], "oem_model": mdl, "dometic_model": o["number"], "printed_as": o["printed_as"],
                              "closest_option": closest, "original_dimensions_in": dims_o, "replacement_dimensions_in": dims_r,
                              "model_cell": r["model"], "row_text": row_text})
    # internal consistency: a Dometic model printed with replacement heights more than 1 inch apart on different rows
    # (e.g. DM2672 at 53.75" on most rows but 59.94" - the DM2872 height - on the 8310 / 878 / 482 ... rows) means some rows
    # are misprinted; the rows whose height differs from the model's most common printed height are held, never corrected.
    def _num(s):
        m = re.match(r"^\d+(?:\.\d+)?", s or "")
        return float(m.group(0)) if m else None
    heights: dict[str, dict[float, int]] = {}
    seen_rows = set()
    for p in pairs:
        k = (p["dometic_model"], p["row_text"])
        if k in seen_rows:
            continue
        seen_rows.add(k)
        h = _num(p["replacement_dimensions_in"]["height"])
        heights.setdefault(p["dometic_model"], {})
        heights[p["dometic_model"]][h] = heights[p["dometic_model"]].get(h, 0) + 1
    kept = []
    for p in pairs:
        hs = heights[p["dometic_model"]]
        h = _num(p["replacement_dimensions_in"]["height"])
        common = max(hs.items(), key=lambda kv: kv[1])[0]
        if max(hs) - min(hs) > 1.0 and h != common:
            held.append({"brand": p["oem_brand"], "model": p["oem_model"], "options": p["dometic_model"], "row_text": p["row_text"],
                         "reason": f"{p['dometic_model']} printed with replacement height {p['replacement_dimensions_in']['height']} here but "
                                   f"{common}\" on {hs[common]} other rows of this chart (possible misprint, not corrected)"})
            continue
        kept.append(p)
    return {"pdf_page": pdf_page, "rows_read": len(a), "pairs": kept, "held": held}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 44), indent=1, ensure_ascii=False))

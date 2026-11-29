"""Two-pass reader for the Atwood 2007 manual "Drop-in Cooktops PART REFERENCE" pages (split pp 001-093, pdf pages
82-83): Item | bold 5-digit number + description | one rotated model column each (D-21 / D-26 ... DAS-32E) holding a
mark (ZapfDingbats ✗) or a quantity "(2)". Bold lines without a number are section headings (Burner, Knobs, Valve
Tube Assembly ...).

Pass A / B: the font-aware tokenisers of atwood_matrix_parts.py (pymupdf rawdict characters / pdfplumber words).
A row is a line whose first token right of the item zone is a bold 5-digit number. Description = the other text
tokens left of the model grid (small "OBS" -> "(obsolete)", Wingdings "a" -> "(while supplies last)"). Model
columns = the rotated header labels (pymupdf, context only); each mark / quantity goes to the nearest column.
Held: a second number on the line ("56350 Black label 56348 White label", "OBS USE 56207"), any other text inside
the grid. Descriptions that are only a position ("Left", "Right rear") get the section heading in front
("Valve Tube Assembly: Left rear"). A number printed with different wording on two rows is held.

usage: python3 -I atwood_dropin_reference.py <pdf> <out.json> <page> [<page> ...]
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import sys

import pdfplumber
import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atwood_matrix_parts import is_glyph_font, lines_of, tokens_pdfplumber, tokens_pymupdf  # noqa: E402

NUM = re.compile(r"^\d{5}$")
QTY = re.compile(r"^\(?\d\)?$")
HEAVY = ("Bold", "-Bo", "Black", "Blac", "Heavy")


def heavy(font: str) -> bool:
    return any(h in font for h in HEAVY)


NLA_GLYPH = ("\x99", "❖", "(cid:153)")
POSITION = {"left", "right", "front", "rear", "center", "centre", "ctr"}


def model_columns(page) -> list[tuple[float, str]]:
    cols = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][0]) < 0.2 and l["dir"][1] < -0.8:  # text turned 90 degrees (reads bottom to top)
                txt = "".join(s["text"] for s in l["spans"]).strip()
                x = (l["bbox"][0] + l["bbox"][2]) / 2
                cols.append((x, txt))
    return sorted(cols)


def header_bottom(page) -> float:
    """Lowest edge of the rotated model labels (pdf pp 76-78 have no Item header line to start from)."""
    ys = [l["bbox"][3] for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])
          if abs(l["dir"][0]) < 0.2 and l["dir"][1] < -0.8]
    return max(ys) if ys else 0.0


def read_page(tokens, cols, pno, y_start=0.0):
    if not cols:
        return {"rows": [], "held": [], "why": "no rotated model columns"}
    grid_l = cols[0][0] - 8  # marks / quantities are centred on the column; overflowing text stops short
    lines = lines_of(tokens)
    rows, held = [], []
    head = None
    started = False
    # Wedgewood "Range & Cooktops PART REFERENCE" pages (pdf pp 76-78) print no Item column: the table starts after
    # the line that carries the model labels, and "No longer available [(use N)]" is printed across the model grid
    no_item = not any(t["text"] == "Item" for L in lines for t in L)
    for L in lines:
        upright = [t for t in L if (t["x1"] - t["x0"]) > 0]
        if not upright:
            continue
        if no_item and not started:
            if min(t["top"] for t in L) > y_start + 1:
                started = True
            else:
                continue
        if any(t["text"] == "Item" for t in L):
            started = True
            rest = [t for t in L if t["text"] != "Item" and heavy(t["font"])]
            if rest and not any(NUM.match(t["text"]) for t in rest):
                head = " ".join(t["text"] for t in rest)
                continue
        if not started:
            continue
        left = [t for t in L if t["x0"] < grid_l]
        grid = [t for t in L if t["x0"] >= grid_l]
        nums = [t for t in left if NUM.match(t["text"]) and heavy(t["font"])]
        if not nums:
            bold = [t for t in left if heavy(t["font"]) and not NUM.match(t["text"])]
            if bold and len(bold) == len([t for t in left if not re.match(r"^\d", t["text"])]) and not grid:
                head = " ".join(t["text"] for t in bold)
            continue
        n0 = nums[0]
        odd = []
        item = re.sub(r"[^0-9A-Za-z/,]", "", "".join(t["text"] for t in left if t["x1"] <= n0["x0"] - 2))
        if any(QTY.match(t["text"]) and t["x1"] > grid_l - 15 for t in left):
            odd.append("quantity at the grid edge")
        words = []
        nla_mark = False  # pp 76-78 legend: ❖ (Wingdings 0x99) = "NLA - No longer available"
        for t in left:
            if t["x0"] < n0["x1"]:
                continue
            if NUM.match(t["text"]):
                odd.append(t["text"])
            elif is_glyph_font(t["font"]):
                if t["text"] == "a":
                    words.append("(while supplies last)")
                elif no_item and t["text"] in NLA_GLYPH:
                    nla_mark = True
            elif t["text"] == "OBS":
                words.append("(obsolete)")
            else:
                words.append(t["text"])
        marks = set()
        nla = None
        if no_item:
            gt = " ".join(t["text"] for t in grid)
            m = re.match(r"^No longer available(?: \(use (\d{5})\))?", gt)
            if m:
                nla = m.group(1) or ""
                grid = grid[len(m.group(0).split()):]
        for t in grid:
            if t["text"] in ("(", ")"):
                continue  # quantity brackets are separate tokens in pymupdf
            if no_item and is_glyph_font(t["font"]) and t["text"] in NLA_GLYPH:
                nla_mark = True  # ❖ in the model column: the part was used on that model and is no longer available
            elif no_item and is_glyph_font(t["font"]) and t["text"] == "a":
                if "(while supplies last)" not in words:
                    words.append("(while supplies last)")
                # the while-supplies-last mark (⌘) stands in the model column like a cross
            elif is_glyph_font(t["font"]) and re.fullmatch("[\u2717\u2718]+", t["text"]):
                pass  # the cross is drawn twice on some rows ("\u2717\u2717" in pdfplumber)
            elif QTY.match(t["text"]):
                pass
            elif is_glyph_font(t["font"]) and t["text"] == "a":
                words.append("(while supplies last)")
                continue
            else:
                odd.append(t["text"])
                continue
            mid = (t["x0"] + t["x1"]) / 2
            k = min(range(len(cols)), key=lambda i: abs(cols[i][0] - mid))
            marks.add(k)
        if no_item:  # one "(while supplies last)" even when the mark is printed after the name and in the grid
            words = [w for k, w in enumerate(words) if w != "(while supplies last)" or w not in words[:k]]
        desc = re.sub(r"\s+", " ", " ".join(words)).strip()
        desc = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", desc))
        plain = [w.lower().strip(",") for w in desc.split() if not w.startswith("(")]
        if plain and all(w in POSITION for w in plain) and head:
            desc = f"{head}: {desc}"
        elif no_item and len(plain) == 1 and head:  # "valve", "Oven", "Bottom" under a heading (pp 76-78)
            desc = f"{head}: {desc}"
        if nla is not None:
            desc += " - No longer available" + (f" (use {nla})" if nla else "")
        elif nla_mark:
            desc += " - No longer available"
        if odd or not desc:
            held.append({"page": pno, "item": item, "number": n0["text"], "line": " ".join(t["text"] for t in L),
                         "odd": odd})
            continue
        rows.append({"page": pno, "item": item, "number": n0["text"], "desc": desc, "heading": head,
                     "models": [cols[k][1] for k in sorted(marks)]})
    return {"rows": rows, "held": held}


def key(r):
    return (r["page"], r["item"], r["number"], r["desc"], r["heading"], tuple(r["models"]))


def main():
    pdf, outp = sys.argv[1], sys.argv[2]
    pages = [int(p) for p in sys.argv[3:]]
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, held, diffs = [], [], []
    for p in pages:
        cols = model_columns(doc[p - 1])
        y0 = header_bottom(doc[p - 1])
        a = read_page(tokens_pymupdf(doc[p - 1]), cols, p, y0)
        b = read_page(tokens_pdfplumber(pl.pages[p - 1]), cols, p, y0)
        ka = collections.Counter(key(r) for r in a["rows"])
        kb = collections.Counter(key(r) for r in b["rows"])
        both = ka & kb
        for r in a["rows"]:
            if both[key(r)] > 0:
                both[key(r)] -= 1
                agreed.append(r)
        for k in (ka - kb) + (kb - ka):
            diffs.append({"page": p, "row": list(map(str, k)), "in": "A" if k in ka else "B"})
        held += a["held"] + [h | {"pass": "B"} for h in b["held"] if h not in a["held"]]
    by = collections.defaultdict(list)
    for r in agreed:
        by[r["number"]].append(r)
    final, conflicts = [], []
    for num, rs in by.items():
        if len({r["desc"] for r in rs}) != 1:
            conflicts.append({"number": num, "descriptions": sorted({r["desc"] for r in rs})})
            continue
        final.append({"page": rs[0]["page"], "item": rs[0]["item"], "number": num, "description": rs[0]["desc"],
                      "where": [{"page": r["page"], "item": r["item"], "heading": r["heading"],
                                 "models": r["models"]} for r in rs]})
    out = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "numbers": len(final), "diffs": diffs,
           "held": held, "conflicts": conflicts, "final": final}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"numbers": len(final), "agreed_rows": len(agreed), "diffs": len(diffs), "held": len(held),
                      "conflicts": len(conflicts)}))


if __name__ == "__main__":
    main()

"""Eberspaecher North America product catalogue 2022: heater / installation-kit order lists (catalogue pp 13, 20-26).

Layout: a left-hand list (8.5 pt HelveticaNeue condensed) with section headings in the medium face
("AIRTRONIC S2/M2" + "HEATER WITH INSTALLATION KIT", "HYDRONIC 10 / M", "STEP 2 - SELECT ONE OF THE FOLLOWING CONTROL
OPTIONS", "HYDRONIC L 16") and one row per order number: description cell on the left, number right-aligned at ~x 340-400
("25.2829.34.0500", "5520001", spaced "360 75 350"). To the right a kit-contents matrix with rotated column labels
(Heater, Harness, Fuel System, ...) and blue marks - not read. The accessories box on p25 prints a medium-face label in
the left column (HARNESS, FUEL, EXHAUST, PUMPS, CONTROLS) that carries down to the next label.

Name = "<row text> (<section>[ - <label>])" so that a row such as "Basic Heater 24V" under "HYDRONIC L 16" is
self-contained. Spaced numbers are stored dotted per Larry 27 Nov (360 75 350 -> 360.75.350, printed form kept).

A number printed on several pages under different names (p20 "D5E 12V Economy with FMP and water pump - No installation
parts" / p21 "Heater HS3 D5E 12V CS") is one row naming every printed form in page order ("...; also listed as: ...");
only when both passes read every occurrence the same way.

Held (reported, not loaded): rows with more than one text cell before the number (p21 pick-up truck installation kits
print Make / Model / Engine / Model-year cells: the kit name would carry a vehicle application), numbers of other shapes,
a number printed with different names that the passes do not read the same way everywhere, two numbers with one name on
a page. Footnote stars and the "RECOMMENDED" badge
are dropped from the row text.

Pass A: pymupdf spans (dict). Pass B: pdfplumber words with font names. Rows are kept only when both passes give the
same (page, number, name).

usage: python3 -I eberspaecher_na_kit_lists.py <pdf> <out.json> <page>[,<page>...]
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(\d{2}\.\d{4}\.\d{2}\.\d{4}|\d{7}|\d{3} \d{2} \d{3})$")
GAP = 6.0          # a wider gap between words starts a new cell
NUM_X = 250.0      # the number cell starts right of this
Y0, Y1 = 140.0, 770.0
BADGES = {"RECOMMENDED"}


def norm_number(printed):
    if " " in printed:
        return printed.replace(" ", "."), printed
    return printed, None


def clean(t):
    t = t.replace("\t", " ").replace(" ", " ")
    t = re.sub(r"\s*\*+\s*$", "", t.strip())  # footnote star
    return re.sub(r"\s+", " ", t).strip()


def to_cells(words):
    """words: (x0, x1, text, bold) sorted by x -> cells (x0, x1, text, bold)."""
    cells = []
    for x0, x1, t, b in sorted(words):
        if not t.strip():
            continue
        if cells and x0 - cells[-1][1] <= GAP and cells[-1][3] == b:
            c = cells[-1]
            sep = "" if x0 - c[1] < 0.6 else " "
            cells[-1] = (c[0], x1, c[2] + sep + t, b)
        else:
            cells.append((x0, x1, t, b))
    out = []
    for x0, x1, t, b in cells:
        t = clean(t)
        if t and t not in BADGES and t != "*":
            out.append((x0, x1, t, b))
    return out


def assemble(page_no, lines):
    """lines: list of (y, cells) in reading order. Returns rows, held, notes."""
    rows, held, notes = [], [], []
    section, label, last_kind, last_y = None, None, None, -99
    for y, cells in lines:
        if not cells:
            continue
        num_cell = cells[-1] if (cells[-1][0] > NUM_X and NUM.match(cells[-1][2])) else None
        if num_cell is None:
            caps = (len(cells) == 1 and cells[0][0] < 60 and len(cells[0][2]) >= 4
                    and re.search("[A-Z]", cells[0][2]) and cells[0][2] == cells[0][2].upper())
            if all(c[3] for c in cells) or caps:  # medium face, or a regular-face all-capitals list heading
                head = cells[0][2].rstrip(":").strip()
                if last_kind == "heading" and y - last_y < 12.5:
                    section = f"{section} - {head}"
                else:
                    section, label = head, None
                last_kind, last_y = "heading", y
            else:
                notes.append({"page": page_no, "line": " | ".join(c[2] for c in cells)})
                last_kind, last_y = "text", y
            continue
        body = cells[:-1]
        if body and body[0][3]:  # left-column label (accessories box)
            label = body[0][2]
            body = body[1:]
        number, printed = norm_number(num_cell[2])
        last_kind, last_y = "row", y
        if section is None:
            held.append({"page": page_no, "number": number, "why": "no section heading above"})
            continue
        if len(body) != 1 or any(c[3] for c in body):
            held.append({"page": page_no, "number": number, "why": "several text cells before the number (vehicle application)",
                         "cells": [c[2] for c in body]})
            continue
        ctx = section + (f" - {label}" if label else "")
        name = f"{body[0][2]} ({ctx})"
        if printed:
            name += f" [printed {printed}]"
        rows.append({"page": page_no, "number": number, "description": name})
    return rows, held, notes


def pass_a(path, pages):
    doc = pymupdf.open(path)
    out = []
    for p in pages:
        pg = doc[p - 1]
        spans = []
        for b in pg.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                if ln["dir"] != (1.0, 0.0):
                    continue
                for s in ln["spans"]:
                    x0, y0, x1, y1 = s["bbox"]
                    if not (Y0 < s["origin"][1] < Y1) or abs(s["size"] - 8.5) > 0.3:
                        continue
                    bold = "Md" in s["font"] or "Bd" in s["font"] or "Bold" in s["font"]
                    spans.append((round(s["origin"][1] * 2) / 2, x0, x1, s["text"], bold))
        by_y = {}
        for yy, x0, x1, t, b in spans:
            key = next((k for k in by_y if abs(k - yy) <= 1.0), yy)
            by_y.setdefault(key, []).append((x0, x1, t, b))
        lines = [(y, to_cells(ws)) for y, ws in sorted(by_y.items())]
        out.append((p,) + assemble(p, lines))
    return out


def pass_b(path, pages):
    out = []
    with pdfplumber.open(path) as pdf:
        for p in pages:
            pg = pdf.pages[p - 1]
            words = pg.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False, x_tolerance=1.5,
                                     use_text_flow=False)
            by_y = {}
            for w in words:
                if not w.get("upright", True) or abs(w["size"] - 8.5) > 0.3 or not (Y0 < w["bottom"] < Y1 + 3):
                    continue
                bold = "Md" in w["fontname"] or "Bd" in w["fontname"] or "Bold" in w["fontname"]
                yy = round(w["bottom"] * 2) / 2
                key = next((k for k in by_y if abs(k - yy) <= 1.0), yy)
                by_y.setdefault(key, []).append((w["x0"], w["x1"], w["text"], bold))
            lines = [(y, to_cells(ws)) for y, ws in sorted(by_y.items())]
            out.append((p,) + assemble(p, lines))
    return out


def main():
    path, dst, pages = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    ra, rb = pass_a(path, pages), pass_b(path, pages)
    a = {(r["page"], r["number"], r["description"]) for _, rs, _, _ in ra for r in rs}
    b = {(r["page"], r["number"], r["description"]) for _, rs, _, _ in rb for r in rs}
    held = [h for _, _, hs, _ in rb for h in hs]
    held_a = {(h["page"], h["number"]) for _, _, hs, _ in ra for h in hs}
    for h in held:
        h["also_held_by_pass_a"] = (h["page"], h["number"]) in held_a
    notes = [n for _, _, _, ns in rb for n in ns]
    agreed, disagreed = sorted(a & b), sorted(a ^ b)
    by_num, by_desc = {}, {}
    for pg, num, desc in a | b:
        by_num.setdefault(num, set()).add(desc)
        by_desc.setdefault((pg, desc), set()).add(num)
    # a number printed on several pages under different (agreed) names: one row, every printed name kept, in page order
    first_page = {}
    for pg, num, desc in agreed:
        first_page.setdefault(num, {}).setdefault(desc, pg)
    disagreed_nums = {x[1] for x in disagreed}
    rows, seen = [], set()
    for pg, num, desc in agreed:
        if len(by_num[num]) > 1:
            if num in disagreed_nums or len(first_page[num]) != len(by_num[num]):
                held.append({"page": pg, "number": num, "why": "printed with different names, not all read the same way",
                             "names": sorted(by_num[num])})
                continue
            if num in seen:
                continue
            seen.add(num)
            names = [d for d, _ in sorted(first_page[num].items(), key=lambda kv: (kv[1], kv[0]))]
            rows.append({"page": min(first_page[num].values()), "number": num,
                         "description": names[0] + "; also listed as: " + "; ".join(names[1:]), "combined": True})
        elif len(by_desc[(pg, desc)]) > 1:
            held.append({"page": pg, "number": num, "why": "same name as another number", "desc": desc})
        elif num not in seen:
            seen.add(num)
            rows.append({"page": pg, "number": num, "description": desc})
    json.dump({"doc": sha, "pages": len(pymupdf.open(path)), "rows": rows, "held": held, "notes": notes,
               "disagreed": [list(x) for x in disagreed], "agreed": len(agreed)}, open(dst, "w"), indent=1,
              ensure_ascii=False)
    print(json.dumps({"rows": len(rows), "held": len(held), "disagreed": len(disagreed), "agreed": len(agreed),
                      "notes": len(notes)}))


if __name__ == "__main__":
    main()

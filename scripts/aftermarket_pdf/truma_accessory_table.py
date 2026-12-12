"""Truma brochure "Übersicht Artikelnummern Zubehör" tables: Benennung | Art.-Nr. | Menge der Verpackungseinheit
(e.g. "Die neue Bedienteilgeneration", 01/2002, printed page 12: cover frames, side panels, clips, surface frame,
mounting templates). Ruled box, one row per line; a bold line with no number is a group heading
("Abdeckrahmen groß für die / Truma-Zeitschaltuhren ZUE, ZUC 2 und Truma-Sonatic L") and is added to the
description of the rows under it until the next ruled group (a non-bold row starting a new name family ends it:
the heading only applies to rows whose name starts with the heading's first two words).
The packing quantity (Menge der Verpackungseinheit) is dropped: it is the industrial pack size, not part of the part.

Pass A: pymupdf dict lines (text + bold flag from the span font). Pass B: pdfplumber words (fontname) merged into
cells per baseline and header column. Only rows both passes give identically are returned. Numbers in running text
outside the table are not read.
usage: python3 -I truma_accessory_table.py <pdf> <page (1-based)> <out.json> "<section label>"
"""
import hashlib
import json
import re
import sys

ART = re.compile(r"^\d{5}-(?:\d{5}|\d{2})$")
QTY = re.compile(r"^\d{1,4}$")


def sp(s):
    return " ".join(s.split())


def assemble(cells, cols):
    """cells: [(y, x0, text, bold)] sorted by y; cols: {"art": x, "qty": x, "top": y of header}.
    -> rows [(number, description)], held [{...}]"""
    by_y = []
    for y, x0, t, b in sorted(cells, key=lambda c: (round(c[0]), c[1])):
        if y <= cols["top"] + 3 or not sp(t):
            continue
        if by_y and abs(by_y[-1][0] - y) <= 2.5:
            by_y[-1][1].append((x0, sp(t), b))
        else:
            by_y.append([y, [(x0, sp(t), b)]])
    rows, held, heading, heading_open = [], [], None, False
    for y, cs in by_y:
        name = sp(" ".join(t for x, t, b in cs if x < cols["art"] - 5))
        art = [t for x, t, b in cs if cols["art"] - 5 <= x < cols["qty"] - 5 and not QTY.match(t)]
        bold = all(b for x, t, b in cs if x < cols["art"] - 5) and name
        if not art:
            if bold:
                heading = (heading + " " + name) if heading and heading_open else name
                heading_open = True
            continue
        heading_open = False
        if len(art) != 1 or not ART.match(art[0]):
            held.append({"y": round(y), "text": sp(" ".join(t for _, t, _ in cs)), "reason": "Art.-Nr. cell not one Truma number"})
            continue
        if heading and name.split()[:2] != heading.split()[:2]:
            heading = None
        desc = name
        if heading:
            rest = heading.split(None, 2)[2] if len(heading.split()) > 2 else ""
            desc = f"{name} ({rest})" if rest else name
        rows.append((art[0], desc))
    return rows, held


def pass_a(page):
    cells, cols = [], None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if not t.strip():
                continue
            bold = all(("Bol" in s["font"] or "Bold" in s["font"]) for s in l["spans"] if s["text"].strip())
            y = (l["bbox"][1] + l["bbox"][3]) / 2
            cells.append((y, l["bbox"][0], t, bold))
    return cells


def header(cells):
    hb = next((c for c in cells if sp(c[2]) == "Benennung"), None)
    ha = next((c for c in cells if sp(c[2]).startswith("Art.-Nr.")), None)
    hq = next((c for c in cells if sp(c[2]).startswith("Verpackungseinheit")), None)
    if not (hb and ha and hq):
        return None
    return {"art": ha[1], "qty": hq[1], "top": max(hb[0], ha[0], hq[0])}


def pass_b(plpage):
    words = plpage.extract_words(x_tolerance=1.5, extra_attrs=["fontname"])
    hq = next((w for w in words if w["text"] == "Verpackungseinheit"), None)
    if hq is None:
        return [], None
    hw = {"Verpackungseinheit": hq}
    for t in ("Benennung", "Art.-Nr."):
        cand = [w for w in words if w["text"] == t]
        if not cand:
            return [], None
        hw[t] = min(cand, key=lambda w: abs(w["top"] - hq["top"]))
    cols = {"art": hw["Art.-Nr."]["x0"], "qty": hw["Verpackungseinheit"]["x0"],
            "top": max((w["top"] + w["bottom"]) / 2 for w in hw.values())}
    cells = []
    for w in sorted(words, key=lambda w: (round((w["top"] + w["bottom"]) / 2), w["x0"])):
        y = (w["top"] + w["bottom"]) / 2
        col = 0 if w["x0"] < cols["art"] - 5 else (1 if w["x0"] < cols["qty"] - 5 else 2)
        bold = "Bol" in w["fontname"] or "Bold" in w["fontname"]
        if cells and abs(cells[-1][0] - y) <= 2.5 and cells[-1][4] == col:
            c = cells[-1]
            cells[-1] = (c[0], c[1], c[2] + " " + w["text"], c[3] and bold, col)
        else:
            cells.append((y, w["x0"], w["text"], bold, col))
    return [c[:4] for c in cells], cols


def main(pdf, page, outp, label):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    pno = int(page)
    doc = pymupdf.open(pdf)
    ca = pass_a(doc[pno - 1])
    ra, ha = assemble(ca, header(ca))
    with pdfplumber.open(pdf) as pl:
        cb, colsb = pass_b(pl.pages[pno - 1])
    rb, hb = assemble(cb, colsb)
    agree = [r for r in ra if r in rb]
    held = [{"number": n, "text": d, "reason": "pass A only"} for n, d in ra if (n, d) not in rb]
    held += [{"number": n, "text": d, "reason": "pass B only"} for n, d in rb if (n, d) not in ra]
    held += ha
    lines = [f"{pno}|{k}|{n}|{d.replace('|', '/')[:200]}|s" for k, (n, d) in enumerate(agree, 1)]
    res = {"label": label, "doc": sha, "page": pno, "pass_a": len(ra), "pass_b": len(rb), "agree": len(agree),
           "rows": "\n".join(lines), "sections": {"s": label}, "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "a": len(ra), "b": len(rb), "rows": len(agree), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

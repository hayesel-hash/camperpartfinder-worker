"""Two-pass readers for three one-table parts sheets that arrived together in Michael's folder (29 Nov 2026 ~21:18 UK).

layouts (argument 3):
  seitz_dok_de  Dometic Seitz "DOK" German sheets (2009, e.g. Mini-Heki S DOK 1142 p4 "Ersatzteilliste"):
                Pos (01, 05, ...) | Benennung | BG | VEP.  "BG 2331" -> "BG2331" (the Seitz codes already in the
                database are stored without the space, see seitz_spare_parts.py).  A line with no Pos continues the Pos
                above (two Montagerahmen roof-thickness variants share Pos 30).  VEP (pack unit) is dropped.
  alde_sv       Alde Swedish one-page "Reservdelar till Alde Compact 3030" sheet (InDesign 2023): a description
                (optionally "<callout>.") followed by "Art. nr. NNNNNNN" / "Art.nr. NNNNNNN".
  pls_table     PLS spare-parts table (Word 2025): Picture No | PLS Part No | Dometic Part No[/Number] | Description.  Only the
                column headed with the maker's name ("Dometic Part No") is read as a part number (distributor-catalogue
                rule); the PLS column is the seller's own code and is never a part.  "S/O" cells are not numbers.

Pass A: pymupdf text lines in reading order.  Pass B: pdfplumber words placed by x position under the header words.
Rows are kept only when both passes give the same number and description.
usage: python3 -I short_parts_sheets.py <pdf> <out.json> <layout> "<section label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf


def clean(s):
    return " ".join(s.replace("\t", " ").split())


# ---------------------------------------------------------------- seitz_dok_de
POS = re.compile(r"^\d{2}$")
BG = re.compile(r"^BG (\d{3,5})$")


def seitz_a(page):
    lines = [clean(l) for l in page.get_text().splitlines()]
    lines = [l for l in lines if l]
    try:
        start = lines.index("VEP") + 1
    except ValueError:
        return []
    rows, pos, desc = [], None, []
    for l in lines[start:]:
        if l.startswith("Bei Ersatzteilbestellungen"):
            break
        m = re.match(r"^(\d{2})\s+(.*)$", l)
        if POS.match(l):
            pos, desc = l, []
            continue
        if m and not BG.match(l):
            pos, desc = m.group(1), [m.group(2)]
            continue
        b = BG.match(l)
        if b:
            rows.append((pos, "BG" + b.group(1), " ".join(desc)))
            desc = []
            continue
        if re.match(r"^\d+ (Stck|Satz)\.?$", l):
            continue
        desc.append(l)
    return rows


def seitz_b(ppage):
    words = ppage.extract_words(keep_blank_chars=False, use_text_flow=False)
    head = {w["text"]: w for w in words if w["text"] in ("Benennung", "BG", "VEP") and w["top"] < 200}
    if len(head) < 3:
        return []
    bg_x, vep_x, top = head["BG"]["x0"] - 20, head["VEP"]["x0"] - 15, head["Benennung"]["bottom"]
    body = [w for w in words if w["top"] > top + 1]
    lines = {}
    for w in body:
        key = round(w["top"] / 3)
        lines.setdefault(key, []).append(w)
    rows, pos = [], None
    for key in sorted(lines):
        ws = sorted(lines[key], key=lambda w: w["x0"])
        text = clean(" ".join(w["text"] for w in ws))
        if text.startswith("Bei Ersatzteilbestellungen"):
            break
        first = ws[0]
        if POS.match(first["text"]) and first["x0"] < 95:
            pos = first["text"]
            ws = ws[1:]
        desc = clean(" ".join(w["text"] for w in ws if w["x1"] < bg_x))
        num = clean(" ".join(w["text"] for w in ws if bg_x <= w["x0"] < vep_x))
        b = BG.match(num)
        if b:
            rows.append((pos, "BG" + b.group(1), desc))
    return rows


# ---------------------------------------------------------------- alde_sv
ART = re.compile(r"^Art\.\s?nr\.\s*(\d{7,8})$")
CALL = re.compile(r"^(\d{1,2})\.\s+(.*)$")


def alde_a(page):
    lines = [clean(l) for l in page.get_text().splitlines()]
    lines = [l for l in lines if l]
    rows, buf = [], []
    for l in lines:
        m = ART.match(l)
        if m:
            text = " ".join(buf)
            c = CALL.match(text)
            rows.append((c.group(1) if c else "", m.group(1), c.group(2) if c else text))
            buf = []
            continue
        if l.startswith("Reservdelar till") or l.startswith("©") or re.match(r"^\d$", l):
            buf = [] if l.startswith("Reservdelar") else buf
            continue
        buf.append(l)
    return rows


def alde_b(ppage):
    text = ppage.extract_text(layout=False) or ""
    return alde_a_lines([clean(l) for l in text.splitlines() if clean(l)])


def alde_a_lines(lines):
    rows, buf = [], []
    started = False
    for l in lines:
        if l.startswith("Reservdelar till"):
            started, buf = True, []
            continue
        if not started or l.startswith("©") or re.match(r"^\d$", l):
            continue
        m = ART.match(l)
        if m:
            text = " ".join(buf)
            c = CALL.match(text)
            rows.append((c.group(1) if c else "", m.group(1), c.group(2) if c else text))
            buf = []
            continue
        buf.append(l)
    return rows


# ---------------------------------------------------------------- pls_table
DOM = re.compile(r"^\d{10}$")
PIC = re.compile(r"^\d{1,2}[A-Z]?$")  # picture numbers; Heki 3 Plus prints sub-items 9A / 9B / 13A
# the maker-number column header; the undated Mini Heki Plus sheet (30 Nov 2026) prints just "Dometic No"
PLS_DOM_HEADERS = ("Dometic Part No", "Dometic Part Number", "Dometic No")


def pls_a(page):
    lines = [clean(l) for l in page.get_text().splitlines()]
    lines = [l for l in lines if l]
    if not any(h in lines for h in PLS_DOM_HEADERS):
        return []
    i = lines.index("Description") + 1
    rows = []
    while i + 3 < len(lines) + 1:
        if not PIC.match(lines[i]):
            break
        pic, own, j = lines[i], lines[i + 1], i + 2
        both = own.split()
        if len(both) == 2 and DOM.match(both[1]) and not DOM.match(both[0]):
            own, dom = both  # seller code and Dometic number on one text line (Mini Heki Plus sheet, row 8)
        else:
            dom, j = lines[i + 2], i + 3
        desc = []
        while j < len(lines) and not PIC.match(lines[j]):
            desc.append(lines[j]); j += 1
        if DOM.match(dom):
            rows.append((pic, dom, clean(" ".join(desc))))
        i = j
    return rows


def pls_b(ppage):
    """Rows = the bands between the table's horizontal hairline rects (Word cell borders), not text lines: a wrapped
    description is vertically centred in its cell, so its first line sits nearer the row above."""
    words = ppage.extract_words()
    hdr = [w for w in words if w["text"] in ("Dometic", "Description", "PLS")]
    if not any(w["text"] == "Dometic" for w in hdr):
        return []
    dom_x = min(w["x0"] for w in hdr if w["text"] == "Dometic") - 10
    desc_x = min(w["x0"] for w in hdr if w["text"] == "Description") - 10
    top = max(w["bottom"] for w in hdr)
    rules = sorted({round(r["top"], 1) for r in ppage.rects if r["height"] < 2 and r["width"] > 3 and r["top"] > top - 2})
    bands = [(a, b) for a, b in zip(rules, rules[1:]) if b - a > 5]
    rows = []
    for a, b in bands:
        ws = sorted([w for w in words if a < (w["top"] + w["bottom"]) / 2 < b], key=lambda w: (round(w["top"]), w["x0"]))
        pic = [w["text"] for w in ws if w["x1"] < dom_x - 80 and PIC.match(w["text"])]
        dom = clean(" ".join(w["text"] for w in ws if dom_x <= w["x0"] < desc_x))
        desc = clean(" ".join(w["text"] for w in ws if w["x0"] >= desc_x))
        if len(pic) == 1 and DOM.match(dom):
            rows.append((pic[0], dom, desc))
    return rows


# ---------------------------------------------------------------- thetford_kit_numbers
# Thetford repair instruction cover page listing a kit's variants (N3000 / N4000 door swing kit 691095 / 1123-V03,
# 30 Nov 2026): first line = kit name ("DOOR SWING KIT N3000/N4000"), then "Spare part numbers", then one
# "NNNNNN (<variant>)" line per number until "Content".  Name = kit name + " (" + variant + ")".  A number line without a
# bracketed variant, or a variant that does not close on its line, ends the list (held, never guessed).
KIT_LINE = re.compile(r"^(\d{6})\s+\(([^()]+)\)$")


def kit_lines(lines):
    if len(lines) < 3 or "Spare part numbers" not in lines[:4]:
        return []
    name = lines[0]
    rows = []
    for l in lines[lines.index("Spare part numbers") + 1:]:
        m = KIT_LINE.match(l)
        if not m:
            break
        rows.append(("", m.group(1), f"{name} ({m.group(2)})"))
    return rows


def kit_a(page):
    return kit_lines([clean(l) for l in page.get_text().splitlines() if clean(l)])


def kit_b(ppage):
    """pdfplumber words by position: the kit name is printed left of the "Spare part numbers" header on the same baseline,
    and the number lines start at the header's x; lines are rebuilt from those two columns only.  x_tolerance 1: at the
    default 3 pdfplumber glues this sheet's narrow word gaps ("DOORSWING", "Sparepart")."""
    words = ppage.extract_words(x_tolerance=1, keep_blank_chars=False, use_text_flow=False)
    hdr = [w for w in words if w["text"] == "Spare"]
    hdr = [h for h in hdr if any(w["text"] == "numbers" and abs(w["top"] - h["top"]) < 2 for w in words)]
    if not hdr:
        return []
    h = hdr[0]
    name = [w for w in words if abs(w["top"] - h["top"]) < 2.5 and w["x1"] < h["x0"] - 10]
    col = sorted([w for w in words if w["top"] > h["top"] + 2 and w["x0"] >= h["x0"] - 3], key=lambda w: (w["top"], w["x0"]))
    lines = []
    for w in col:
        if lines and abs(lines[-1][0] - w["top"]) < 2.5:
            lines[-1][1].append(w["text"])
        else:
            lines.append([w["top"], [w["text"]]])
    out = [clean(" ".join(w["text"] for w in sorted(name, key=lambda w: w["x0"]))), "Spare part numbers"]
    for top, ts in lines:
        line = clean(" ".join(ts))
        if not KIT_LINE.match(line):
            break
        out.append(line)
    return kit_lines(out)


LAYOUTS = {"seitz_dok_de": (seitz_a, seitz_b), "alde_sv": (alde_a, alde_b), "pls_table": (pls_a, pls_b),
           "thetford_kit_numbers": (kit_a, kit_b)}


def main(pdf, outp, layout, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    fa, fb = LAYOUTS[layout]
    rows, diffs = [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            a, b = fa(page), fb(pl.pages[i])
            if not a and not b:
                continue
            if a != b:
                diffs.append({"page": i + 1, "a_only": [r for r in a if r not in b], "b_only": [r for r in b if r not in a]})
            for r in a:
                if r in b:
                    rows.append((i + 1,) + r)
    seen, lines = set(), []
    for pg, item, num, desc in rows:
        if num in seen:
            continue
        seen.add(num)
        d = desc.replace("|", "/")
        if item:
            d = f"{d} (item {item})"
        lines.append(f"{pg}|{len(lines) + 1}|{num}|{d[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": not diffs and bool(lines), "diffs": diffs, "numbers": len(seen),
           "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "numbers": len(seen), "diffs": diffs[:3]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:5])

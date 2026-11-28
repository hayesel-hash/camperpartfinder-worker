"""Maypole "Trailer Servicing, Parts & Accessories Catalogue" (Issue 2, 2018): coupling replacement statements.

Each coupling block on the Couplings pages (printed pp 4-10) is

    <UPPER-CASE PRODUCT HEADING ... COUPLING [KIT]>
    Suitable for use as a replacement for: Knott KQ7K, AL-KO AK7D, Ifor Williams P00355, Maypole unbraked ...
    [Can be used as / Suitable for use as an alternative for: ...]
    [Universal replacement over-run coupling head kit, for models including: ...]
    ...
    For Drawbars <tube> / Mounting Requirement <bolts> / Application <load>
    Code (Each) MP80

Pass A reads pymupdf text lines (the code comes after the statement), pass B pdfplumber lines (the spec
table and code come first). Both split the page into blocks at the product headings, so the order inside a
block does not matter. Only rows both passes give identically are returned.

Statement forms:
  - "replacement for:"  -> relation 'replaces' (staged for publishing)
  - "alternative for"   -> returned with hold 'alternative wording' (not a stated replacement)
  - "Universal replacement ... kit, for models including:" -> hold 'universal kit for models including'
List items that are not "<brand> <number>" (e.g. "Maypole unbraked trailers with 50mm drawbar") are kept
as fitment text in the row, never as a part. A bare number after "&" or a comma continues the brand
printed before it only inside the same statement ("Indespension CP004 & CP240"); such rows are held anyway.
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

BRANDS = ["Knott Avonride", "Ifor Williams", "Indespension", "Bradley", "AL-KO", "Knott", "ALBE"]
HEADING = re.compile(r"^[A-Z0-9][A-Z0-9 \-/&.']{8,}COUPLING( KIT)?( WITH INTEGRAL LOCK)?$")
CODE = re.compile(r"Code \(Each\)\s*(MP\d+[A-Z]?)\b")
STATEMENTS = [
    ("replacement", re.compile(r"Suitable for use as a replacement for:\s*(.*)$")),
    ("alternative", re.compile(r"(?:Suitable for use|Can be used) as an alternative for:?\s*(.*)$")),
    ("universal_kit", re.compile(r"Universal replacement over-run coupling head kit,? for models including:\s*(.*)$")),
]
SPEC = re.compile(r"^(For Drawbars|Mounting Requirement|Application)\s+(.*)$")
NUMBER = re.compile(r"^[A-Z0-9][A-Z0-9.\-/]*\d[A-Z0-9.\-/]*$")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\t", " ")).strip()


def lines_pymupdf(page) -> list[str]:
    return [_norm(l) for l in page.get_text("text").split("\n") if _norm(l)]


def lines_pdfplumber(page) -> list[str]:
    return [_norm(l) for l in (page.extract_text(x_tolerance=1.5) or "").split("\n") if _norm(l)]


def parse_items(text: str):
    """'Knott KQ7K, AL-KO AK7D, Ifor Williams P00355, Maypole unbraked trailers with 50mm drawbar'."""
    items, fitment = [], []
    brand = None
    for chunk in re.split(r",\s*|\s+&\s+|\s+/\s+", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        b = next((x for x in BRANDS if chunk.startswith(x + " ")), None)
        if b:
            brand = b
            rest = chunk[len(b):].strip()
            if NUMBER.match(rest):
                items.append({"brand": b, "number": rest, "inherited_brand": False})
            else:
                fitment.append(chunk)
                brand = None
        elif brand and NUMBER.match(chunk):
            items.append({"brand": brand, "number": chunk, "inherited_brand": True})
        else:
            fitment.append(chunk)
            brand = None
    return items, fitment


def blocks(lines: list[str]):
    cur = None
    for l in lines:
        if HEADING.match(l):
            if cur:
                yield cur
            cur = {"heading": l, "lines": []}
        elif cur is not None:
            cur["lines"].append(l)
    if cur:
        yield cur


def read_block(b):
    lines = b["lines"]
    code = None
    specs = {}
    stmts = []
    i = 0
    while i < len(lines):
        l = lines[i]
        m = CODE.search(l)
        if m and code is None:
            code = m.group(1)
        elif code is None and l.startswith("Code (Each)"):
            # pymupdf puts the code on its own line after tab-only lines
            nxt = next((x for x in lines[i + 1:i + 4] if re.fullmatch(r"MP\d+[A-Z]?", x)), None)
            if nxt:
                code = nxt
        sm = SPEC.match(l)
        if sm and sm.group(1) not in specs:
            specs[sm.group(1)] = sm.group(2)
        elif l in ("For Drawbars", "Mounting Requirement", "Application") and l not in specs \
                and i + 1 < len(lines) and not SPEC.match(lines[i + 1]):
            # pymupdf: label and value on separate lines
            specs[l] = lines[i + 1]
        for form, rx in STATEMENTS:
            mm = rx.search(l)
            if mm:
                text = mm.group(1)
                # wrapped continuation: next line starts lower-case, or is a brand-led list line
                while i + 1 < len(lines) and (lines[i + 1][:1].islower()
                                              or any(lines[i + 1].startswith(x + " ") for x in BRANDS)):
                    i += 1
                    text += (", " if any(lines[i].startswith(x + " ") for x in BRANDS) else " ") + lines[i]
                stmts.append((form, _norm(text), _norm(l if text == mm.group(1) else l + " ...")))
                break
        i += 1
    return code, specs, stmts


def rows_for(lines: list[str], pdf_page: int):
    out = []
    for b in blocks(lines):
        code, specs, stmts = read_block(b)
        for form, text, _ in stmts:
            items, fitment = parse_items(text)
            for it in items:
                hold = None
                if form == "alternative":
                    hold = "alternative wording ('alternative for'), not a stated replacement"
                elif form == "universal_kit":
                    hold = "universal coupling head kit 'for models including' (kit with unnumbered drawbar adaptors)"
                elif it["inherited_brand"]:
                    hold = "brand carried over from the previous list item"
                elif it["brand"] == "Knott Avonride":
                    hold = "brand printed as 'Knott Avonride' (not mapped to Knott without Larry's OK)"
                out.append({
                    "pdf_page": pdf_page, "heading": b["heading"], "maypole_code": code, "form": form,
                    "oem_brand": it["brand"], "oem_number": it["number"], "statement": text,
                    "fitment_text": fitment, "specs": specs, "hold": hold,
                })
    return out


def read(path: str, pages=None):
    doc = pymupdf.open(path)
    pages = pages or range(1, doc.page_count + 1)
    a, b = [], []
    with pdfplumber.open(path) as pdf:
        for p in pages:
            a += rows_for(lines_pymupdf(doc[p - 1]), p)
            b += rows_for(lines_pdfplumber(pdf.pages[p - 1]), p)
    key = lambda r: (r["pdf_page"], r["maypole_code"], r["form"], r["oem_brand"], r["oem_number"])
    ka, kb = {key(r): r for r in a}, {key(r): r for r in b}
    agreed = [ka[k] for k in ka if k in kb and ka[k]["statement"] == kb[k]["statement"]
              and ka[k]["specs"] == kb[k]["specs"] and ka[k]["heading"] == kb[k]["heading"]]
    one_pass = sorted(set(ka) ^ set(kb), key=lambda k: tuple(str(x) for x in k))
    differ = [k for k in ka if k in kb and ka[k] not in agreed]
    return {"agreed": agreed, "one_pass": [list(k) for k in one_pass], "differ": [list(k) for k in differ],
            "rows_a": len(a), "rows_b": len(b)}


if __name__ == "__main__":
    pages = None
    if len(sys.argv) > 2:
        lo, hi = map(int, sys.argv[2].split("-"))
        pages = range(lo, hi + 1)
    print(json.dumps(read(sys.argv[1], pages), indent=1, ensure_ascii=False))

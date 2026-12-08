"""Two-pass reader for the small accessory / seal tables in MPK rooflight instructions (Model 29, VisionStar L,
VisionStar L LED, VisionStar M conversion set): "Extras (optional)  Designation | Article No." (EN) /
"Zubehör (optional)  Beschreibung | Artikel-Nr." (DE), e.g. "Seal set for 75 cm² ventilation  7503.11-75".

Per page: the number column starts at the header word "Article" / "Item" (+ "No."/"no.") or "Artikel-Nr."; the description
column at "Designation" / "Description" / "Beschreibung". A row is a baseline below the header with exactly one MPK-shaped
number in the number column; the table ends at the first baseline without one once rows have started.
Pass A pymupdf words, pass B pdfplumber words; a page's rows count only when both passes agree. The document's rows are
the EN page rows; they are kept only when every DE page gives the same numbers in the same order (descriptions differ by
language and are not compared).
usage: python3 -I mpk_extras_table.py <pdf> <out.json> "<section label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(\d{3,4}\.\d{1,3}(-\d{2,3})?|\d{4}AR\d?|\d{4}ARW)$")
NUM_HDR = {("Article", "No."), ("Article", "no."), ("Item", "no."), ("Item", "No."), ("Artikel-Nr.", None), ("Artikel-Nr", None)}
DESC_HDR = {"Designation", "Description", "Beschreibung"}


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in out]


def read_page(words):
    lines = lines_of(words)
    for i, (yc, ws) in enumerate(lines):
        texts = [w[4] for w in ws]
        nx = None
        for k, w in enumerate(ws):
            nxt = ws[k + 1][4] if k + 1 < len(ws) else None
            if (w[4], nxt) in NUM_HDR or (w[4], None) in NUM_HDR:
                nx = w[0]
        dx = [w[0] for w in ws if w[4] in DESC_HDR]
        if nx is None or not dx:
            continue
        rows, started = [], False
        for yc2, ws2 in lines[i + 1:]:
            ws2 = [w for w in ws2 if dx[0] - 6 <= w[0] < nx + 60]  # this table's columns only (two-column pages)
            if not ws2 or ws2[0][0] > nx - 6 and not NUM.match(ws2[0][4]):
                continue  # a line of the neighbouring text column
            cell = [w[4] for w in ws2 if nx - 6 <= w[0] < nx + 60]
            desc = " ".join(w[4] for w in ws2 if w[0] < nx - 6)
            if len(cell) == 1 and NUM.match(cell[0]) and desc:
                rows.append((cell[0], desc))
                started = True
            elif started:
                break
        return rows
    return []


def main(pdf, outp, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    with pdfplumber.open(pdf) as pl:
        pages_b = [[(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5)]
                   for p in pl.pages]
    en, de, disagree = [], [], []
    for pno, page in enumerate(doc, 1):
        a = read_page([(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")])
        b = read_page(pages_b[pno - 1])
        if not a and not b:
            continue
        if a != b:
            disagree.append({"page": pno, "a": a, "b": b})
            continue
        t = page.get_text()
        (de if ("Artikel-Nr" in t or "Beschreibung" in t) else en).append((pno, a))
    ok = bool(en) and not disagree and all([n for n, _ in r] == [n for n, _ in en[0][1]] for _, r in en + de)
    lines = []
    if en:
        pno, rows = en[0]
        for k, (n, d) in enumerate(rows, 1):
            lines.append(f"{pno}|{k}|{n}|{d.replace('|', '/')}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": ok, "en": en, "de": de, "disagree": disagree,
           "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": ok, "en": en, "de_numbers": [[n for n, _ in r] for _, r in de],
                      "disagree": disagree}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])

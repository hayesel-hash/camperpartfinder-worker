"""Reader for the Dometic Seitz UK spare-parts lists exported from Excel (e.g. "HEKI_3.xls", Jaws PDF Creator 2006,
pages "PAGE 2.6.n"): one ruled table per page under an exploded drawing,
    [code] | DESCRIPTION | PART No. | PACK UNIT
with a page title (ACRYLIC DOME, EXTERIOR FRAME ...) at the top.

Geometry: header line = the baseline holding DESCRIPTION, PART and PACK; the part-number column runs from halfway between
DESCRIPTION's right edge and PART's left edge to halfway between PART No.'s right edge and PACK's left edge. Every
baseline below the header with exactly one word in the part-number column is a row; its description is the words on the
same baseline between the code column and the part-number column. The item-code column (printed with the letter O for
zero: "O1", "1O") is not kept.

Held (reported, not loaded): part numbers that contain the letter O between digits ("55OE23": the list also prints item
codes with O for 0, so 55OE23 / 550E23 cannot be told apart), rows with no description, rows with more than one word in
the number column, and a number printed with two different descriptions.
Pass A: pymupdf words.  Pass B: pdfplumber words.  Only rows both passes give identically are returned.
usage: python3 -I seitz_uk_xls_list.py <pdf> <out.json> "<document label>" """
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^[A-Z]{1,4}\d[A-Z0-9]{2,}$|^\d[A-Z0-9]{3,}$")


def lines(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        cy = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - cy) <= tol:
            out[-1][1].append(w)
        else:
            out.append([cy, [w]])
    return [(cy, sorted(ws, key=lambda w: w[0])) for cy, ws in out]


def read_page(words):
    ls = lines(words)
    hdr = None
    for i, (cy, ws) in enumerate(ls):
        t = [w[4] for w in ws]
        if "DESCRIPTION" in t and "PART" in t and "PACK" in t:
            hdr = i
            break
    if hdr is None:
        return None, [], []
    ws = ls[hdr][1]
    desc = next(w for w in ws if w[4] == "DESCRIPTION")
    part = next(w for w in ws if w[4] == "PART")
    no = next((w for w in ws if w[0] > part[2] - 1 and w[4].startswith("No")), part)
    pack = next(w for w in ws if w[4] == "PACK")
    lo, hi = (desc[2] + part[0]) / 2, (no[2] + pack[0]) / 2
    title = " ".join(w[4] for w in ls[0][1]) if ls else ""
    rows, held = [], []
    for cy, ws in ls[hdr + 1:]:
        numw = [w for w in ws if lo <= (w[0] + w[2]) / 2 <= hi]
        if not numw:
            continue
        if len(numw) > 1:
            held.append({"text": " ".join(w[4] for w in ws), "why": "several words in the part-number column"})
            continue
        n = numw[0][4]
        if not NUM.match(n):
            continue
        d = " ".join(w[4] for w in ws if (w[0] + w[2]) / 2 < lo and w[0] > desc[0] - 120 and not re.match(r"^[O0-9]{1,2}[O0-9]?$", w[4]))
        if re.search(r"\dO|O\d", n):
            held.append({"number": n, "description": d, "why": "letter O between digits (O / 0 ambiguous)"})
            continue
        if not d:
            held.append({"number": n, "why": "no description on the number's baseline"})
            continue
        rows.append((n, d))
    return title, rows, held


def words_a(page):
    return [tuple(w[:5]) for w in page.get_text("words")]


def words_b(page):
    return [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words(keep_blank_chars=False)]


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    da = pymupdf.open(pdf)
    db = pdfplumber.open(pdf)
    res, diffs, held, sections = [], [], [], {}
    seen = {}
    for i, (pa, pb) in enumerate(zip(da, db.pages)):
        a = read_page(words_a(pa))
        b = read_page(words_b(pb))
        if a[0] is None and b[0] is None:
            continue
        if a[1] != b[1]:
            diffs.append({"page": i + 1, "a": a[1], "b": b[1]})
            continue
        held += [dict(h, page=i + 1) for h in a[2]]
        sec = str(len(sections))
        sections[sec] = "%s: %s (%s)" % (label, a[0], "pdf page %d" % (i + 1))
        for k, (n, d) in enumerate(a[1], 1):
            if n in seen and seen[n] != d:
                held.append({"page": i + 1, "number": n, "why": "two descriptions in the document"})
                continue
            seen[n] = d
            name = d if d == a[0] else "%s (%s)" % (d, a[0])  # wording kept as printed
            res.append("%d|%d|%s|%s|%s" % (i + 1, k, n, name, sec))
    o = {"doc": sha, "pages": len(da), "agree": not diffs and bool(res), "diffs": diffs, "held": held,
         "sections": sections, "rows": "\n".join(res)}
    json.dump(o, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "agree": o["agree"], "rows": len(res), "held": len(held), "diffs": len(diffs)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

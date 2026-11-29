"""Dometic Australia spare-parts sheets (Word 2010 exports, www.dometic.com.au, e.g. "Midi -Heki Style" DOM142825 /
SKU 9104114220, release 20/10/14): header block "Product Name / Item Code / SKU / Production / Release Date", then a
ruled table  <callout> | Item No | Description  over an exploded drawing; most callout rows are empty ("Items not
listed are only available by special order").

Pass A: pymupdf words, pass B: pdfplumber words. In both, a row is a word in the Item No column (x between the
"Item No" header's left edge - 4 pt and the "Description" header's left edge - 2 pt) that looks like a Dometic code
(two or three capitals + four or more digits), and the description is every word on the same baseline right of the
Description header's left edge. The callout is the number left of the Item No column on that baseline. Only rows
both passes give identically are returned. The header block's Item Code / SKU (the product itself) is not a row.
usage: python3 -I dometic_au_item_table.py <pdf> <out.json> "<section label>" [--free]
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^(?:[A-Z]{2,3}\d{4,}[A-Z]?|\d{10})$")
NINE = re.compile(r"^\d{9}$")


def rows_from_words(words, held=None):
    """words: list of (x0, top, bottom, text). 9-digit numbers in the Item No column go to `held` (a list)."""
    hdr_desc = [w for w in words if w[3] == "Description"]
    if not hdr_desc:
        return []
    # the table's "Item No" header sits on the Description header's line ("Item Code:" in the header block does not)
    hdr_item = [w for w in words if w[3] == "Item" and abs(w[1] - hdr_desc[0][1]) <= 3]
    if not hdr_item:
        # awning sheets: the column is headed "No" alone
        hdr_item = [w for w in words if w[3] == "No" and abs(w[1] - hdr_desc[0][1]) <= 3]
    slack = 4
    if not hdr_item:
        # PerfectWall sheet: the column is headed with the model name ("PW1500") and the numbers start ~9 pt left of it
        left = [w for w in words if abs(w[1] - hdr_desc[0][1]) <= 3 and w[0] < hdr_desc[0][0] - 20]
        hdr_item = sorted(left, key=lambda w: -w[0])[:1]
        slack = 12
    if not hdr_item:
        return []
    xi = hdr_item[0][0]
    xd = hdr_desc[0][0]
    top = max(hdr_item[0][2], hdr_desc[0][2])
    out = []
    for w in words:
        if w[1] <= top or not (xi - slack <= w[0] < xd - 2):
            continue
        if NINE.match(w[3]) and held is not None:
            held.append(w[3])
            continue
        if not CODE.match(w[3]):
            continue
        mid = (w[1] + w[2]) / 2
        same = sorted((v for v in words if abs((v[1] + v[2]) / 2 - mid) <= 3.0), key=lambda v: v[0])
        desc = " ".join(v[3] for v in same if v[0] >= xd - 2)
        call = [v[3] for v in same if v[0] < xi - slack and re.fullmatch(r"\d{1,3}[A-Z]?", v[3])]
        if desc:
            out.append((call[0] if call else "", w[3], " ".join(desc.split())))
    return out


def rows_free(words, held=None):
    """--free mode (PerfectWall PW1500 sheet: the Description header is centred over a wide column, page 3 has no
    header row): the number column is the most common left edge (+-6 pt) of 9/10-digit words below the header block
    (top > 60); the description is every word right of the number on its baseline."""
    nums = [w for w in words if w[1] > 60 and (CODE.match(w[3]) or NINE.match(w[3])) and w[3].isdigit()]
    if not nums:
        return []
    xs = sorted(round(w[0]) for w in nums)
    col = max(set(xs), key=xs.count)
    out = []
    for w in nums:
        if abs(w[0] - col) > 6:
            continue
        if NINE.match(w[3]):
            if held is not None:
                held.append(w[3])
            continue
        mid = (w[1] + w[2]) / 2
        same = sorted((v for v in words if abs((v[1] + v[2]) / 2 - mid) <= 3.0), key=lambda v: v[0])
        right = [v for v in same if v[0] > w[0] + 20]
        desc = " ".join(v[3] for v in right)
        call = [v[3] for v in same if v[0] < col - 6 and re.fullmatch(r"\d{1,3}[A-Z]?", v[3])]
        if desc:
            out.append((call[0] if call else "", w[3], " ".join(desc.split())))
    return out


def main(pdf, out, label, free=False):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    rows, diffs, held9, held_diffs = [], [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            ha, hb = [], []
            f = rows_free if free else rows_from_words
            a = f([(w[0], w[1], w[3], w[4]) for w in doc[pno].get_text("words")], ha)
            b = f([(w["x0"], w["top"], w["bottom"], w["text"])
                   for w in pl.pages[pno].extract_words(x_tolerance=1.5)], hb)
            if sorted(ha) != sorted(hb):
                held_diffs.append({"page": pno + 1, "held_a": ha, "held_b": hb})
            held9.extend(sorted(set(ha) | set(hb)))
            if set(a) != set(b):
                diffs.append({"page": pno + 1, "only_a": sorted(set(a) - set(b)), "only_b": sorted(set(b) - set(a))})
            k = 0
            for call, code, desc in a:
                if (call, code, desc) in b:
                    k += 1
                    rows.append(f"{pno + 1}|{k}|{code}|{desc}" + (f" (item {call})" if call else "") + "|0")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs,
           "sections": {"0": label}, "rows": "\n".join(rows), "held_9_digit": held9, "held_diffs": held_diffs}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows": len(rows), "held_9_digit": len(held9), "diffs": diffs[:3]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], free="--free" in sys.argv[4:])

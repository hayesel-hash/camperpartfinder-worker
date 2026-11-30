"""Two-pass reader for the Valterra "PLUMBING WHOLESALE" (Phoenix Faucets) catalogue cards, pdf pp 218-247 of the
undated 293-page "RV plumbing" compilation supplied 30 Nov 2026 (split pp 210-239 pdf pp 11-30, split pp 240-254
pdf pp 1-5): each card is a description paragraph (12 pt, left column) directly above a one-row table

    [Brand |] Valterra Part No. | Old Phoenix Part No. | Under-body Material | [Valve | Finish |] Carton Qty.
    Phoenix | PF187020 | 61-5-0 | BR | BC | 160

The value row is the first line under the two-line header; the card's description is every left-column line between
the previous card's value row (or the page's section heading) and the header. Photo labels right of the cards are
ignored (x > 430). Returned per card: Valterra number, old Phoenix number (as printed), brand cell, description and
every "Replaces <Brand> #<number>" statement in the description.

Pass A: pymupdf words; pass B: pdfplumber words. Cards on which both passes give the same numbers and description are
kept. The old Phoenix numbers are a renumbering stated by the brand owner (legacy-map candidate, not staged by this
reader); "Replaces Streamway #..." is a cross-maker statement for the aftermarket lane.

usage: python3 -I valterra_phoenix_cards.py <pdf> <out.json> [first_page last_page]
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

STMT = re.compile(r"Replaces ([A-Z][A-Za-z]+) #([0-9A-Z][0-9A-Z-]*[0-9A-Z])")
VNUM = re.compile(r"^PF[0-9A-Z-]{3,12}$")


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: (w[3], w[0])):
        if out and abs(out[-1][0][3] - w[3]) <= tol:
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(l, key=lambda w: w[0]) for l in out]


def cards(words):
    words = [w for w in words if w[0] < 430]
    ls = lines_of(words)
    out, last = [], None
    for i, l in enumerate(ls):
        t = [w[4] for w in l]
        if not ("Old" in t and "Phoenix" in t and "Valterra" in t):
            continue
        # header line 1 ("Valterra  Old Phoenix  Under-body  Carton"), line 2 ("Part No.  Part No.  Material ..."), values
        hx = {w[4]: w for w in l}
        vrow = None
        for j in range(i + 1, min(i + 4, len(ls))):
            if any(VNUM.match(w[4]) for w in ls[j]):
                vrow = j
                break
        if vrow is None:
            continue
        vx = hx["Valterra"][0]
        ox = hx["Old"][0]
        vals = ls[vrow]
        vnum = [w for w in vals if VNUM.match(w[4]) and abs((w[0] + w[1]) / 2 - (vx + hx["Valterra"][1]) / 2) < 30]
        onum = [w for w in vals if abs((w[0] + w[1]) / 2 - (ox + hx["Phoenix"][1]) / 2) < 30 and w not in vnum]
        brand = [w[4] for w in vals if w[1] < vx - 5]
        if len(vnum) != 1 or len(onum) != 1:
            continue
        top = hx["Valterra"][2]
        start = last if last is not None else 0
        desc = []
        for j in range(start, i):
            lj = ls[j]
            if lj[0][3] >= top or lj[0][3] < (ls[last][0][3] if last is not None else 0):
                continue
            if last is None and lj[0][2] < 100:  # page band / section heading
                continue
            desc += [w[4] for w in lj if w[0] < 420]
        text = " ".join(desc)
        out.append({"valterra": vnum[0][4], "old_phoenix": onum[0][4], "brand": " ".join(brand), "description": text,
                    "statements": [{"brand": m.group(1), "number": m.group(2)} for m in STMT.finditer(text)]})
        last = vrow + 1
    return out


def main(pdf, outp, first=None, last=None):
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    a0 = int(first) if first else 1
    a1 = int(last) if last else d.page_count
    keep, diffs = [], []
    for pg in range(a0, a1 + 1):
        a = cards([(w[0], w[2], w[1], w[3], w[4]) for w in d[pg - 1].get_text("words")])
        ws = pl.pages[pg - 1].dedupe_chars().extract_words()
        b = cards([(w["x0"], w["x1"], w["top"], w["bottom"], w["text"]) for w in ws])
        k = lambda c: (c["valterra"], c["old_phoenix"], c["description"].replace(" ", ""))
        kb = {k(c) for c in b}
        ka = {k(c) for c in a}
        for c in a:
            if k(c) in kb:
                keep.append(dict(c, page=pg))
            else:
                diffs.append({"page": pg, "only_a": c})
        diffs += [{"page": pg, "only_b": c} for c in b if k(c) not in ka]
    json.dump({"doc": sha, "cards": keep, "diffs": diffs}, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "cards": len(keep), "diffs": len(diffs),
                      "statements": sum(len(c["statements"]) for c in keep)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

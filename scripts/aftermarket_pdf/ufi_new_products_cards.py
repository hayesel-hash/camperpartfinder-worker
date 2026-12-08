"""Reader for UFI Filters "NEW PRODUCTS" booklets (e.g. the 2018 light-vehicle booklet): two product cards per landscape
page, each card = UFI reference (large type) | filter type | DIMENSIONS (mm) | OE REFERENCE (vehicle maker + number) |
COMPETITOR CODE (filter maker + number) | APPLICATIONS (free text, fitment only).

Cards are the left and right page halves (x < page centre / x >= page centre).  Inside a card the OE / competitor rows
are the lines between the "OE REFERENCE" header and the "APPLICATIONS" header: maker name in the left sub-column,
number in the right sub-column of each block (sub-column edges come from the header x positions).

Two passes that must agree:
  A: pymupdf text lines (get_text("dict")), maker / number taken from the spans of one line;
  B: pymupdf words (get_text("words")), grouped into rows by their vertical centre (2 pt), split at the sub-column edge.
A card is loaded only when both passes give the same reference, type, OE rows and competitor rows.  A number cell holding
a comma, a space or "/" alternatives ("0052180232, 52180232") is reported in "held", never split.
Only cards whose APPLICATIONS name one of the base vehicles in scope (Larry, 29 Nov 2026: Fiat Ducato, Ford Transit,
Mercedes Sprinter) are marked in_scope; the vehicle text is fitment and is kept only as a qualifier.

usage: python3 -I ufi_new_products_cards.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pymupdf

REF = re.compile(r"^\d{2}\.\d{3}\.\d{2}$")
SCOPE = re.compile(r"\b(Ducato|Transit|Sprinter)\b", re.I)


def card_regions(page):
    mid = page.rect.width / 2
    return [(0, mid), (mid, page.rect.width)]


def headers(lines, x0, x1):
    h = {}
    for (bx0, by0, bx1, by1), t in lines:
        if x0 <= bx0 < x1 and t in ("OE REFERENCE", "COMPETITOR CODE", "APPLICATIONS", "DIMENSIONS (mm)"):
            h[t] = (bx0, by0, by1)
    return h


def page_lines(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"].strip()]
            if spans:
                out.append((tuple(l["bbox"]), " ".join(s["text"].strip() for s in spans), spans))
    return out


def pass_a(page, x0, x1):
    lines = page_lines(page)
    h = headers([(b, t) for b, t, _ in lines], x0, x1)
    if not {"OE REFERENCE", "COMPETITOR CODE", "APPLICATIONS"} <= set(h):
        return None
    oe_x, comp_x = h["OE REFERENCE"][0], h["COMPETITOR CODE"][0]
    top, bottom = h["OE REFERENCE"][2], h["APPLICATIONS"][1]
    ref = [t for b, t, _ in lines if x0 <= b[0] < x1 and REF.match(t)]
    typ = [t for b, t, _ in lines if x0 <= b[0] < x1 and b[1] < h["DIMENSIONS (mm)"][1] and t.isupper() and "FILTER" in t
           and not t.startswith("UFI")]  # "UFI FILTERS" is the logo watermark
    app = " ".join(t for b, t, _ in sorted(lines, key=lambda z: (z[0][1], z[0][0])) if x0 <= b[0] < x1 and b[1] > h["APPLICATIONS"][2]
                   and not t.startswith("Indicatives images"))
    oe, comp = [], []
    for block_x, dest in ((oe_x, oe), (comp_x, comp)):
        block_end = comp_x - 8 if block_x == oe_x else x1
        inside = [(b, t) for b, t, _ in lines if block_x - 8 <= b[0] < block_end and top < b[1] < bottom]
        makers = [(b, t) for b, t in inside if b[0] < block_x + 50]
        numbers = [(b, t) for b, t in inside if b[0] >= block_x + 50]
        for nb, nt in sorted(numbers, key=lambda z: z[0][1]):
            yc = (nb[1] + nb[3]) / 2
            m = [t for b, t in sorted(makers, key=lambda z: z[0][0]) if abs((b[1] + b[3]) / 2 - yc) < 3]
            dest.append((" ".join(m), nt))
        for mb, mt in makers:  # a maker line with no number beside it is reported as a row without number
            yc = (mb[1] + mb[3]) / 2
            if not any(abs((nb[1] + nb[3]) / 2 - yc) < 3 for nb, _ in numbers):
                dest.append((mt, ""))
    return {"ref": ref, "type": typ, "oe": oe, "comp": comp, "applications": app}


def pass_b(page, x0, x1):
    words = page.get_text("words")
    lines = [((w[0], w[1], w[2], w[3]), w[4]) for w in words]
    # header positions from words
    def find(seq):
        for i, w in enumerate(words):
            if x0 <= w[0] < x1 and w[4] == seq[0]:
                nxt = [v for v in words if abs(v[1] - w[1]) < 2 and v[0] > w[0]]
                nxt.sort(key=lambda v: v[0])
                if [v[4] for v in nxt[:len(seq) - 1]] == seq[1:]:
                    return w
        return None
    oeh, comph, apph, dimh = find(["OE", "REFERENCE"]), find(["COMPETITOR", "CODE"]), find(["APPLICATIONS"]), find(["DIMENSIONS", "(mm)"])
    if not (oeh and comph and apph):
        return None
    rows = {}
    for w in words:
        if x0 <= w[0] < x1 and oeh[3] < w[1] < apph[1]:
            key = round((w[1] + w[3]) / 2 / 2)  # 2 pt bands
            side = "comp" if w[0] >= comph[0] - 8 else "oe"
            rows.setdefault((side, key), []).append(w)
    oe, comp = [], []
    for (side, key), ws in sorted(rows.items(), key=lambda z: z[0][1]):
        ws.sort(key=lambda v: v[0])
        # number = words right of the widest gap
        gaps = [(ws[i + 1][0] - ws[i][2], i) for i in range(len(ws) - 1)]
        if not gaps:
            maker, num = "", ws[0][4]
        else:
            g, i = max(gaps)
            maker, num = " ".join(v[4] for v in ws[:i + 1]), " ".join(v[4] for v in ws[i + 1:])
        (comp if side == "comp" else oe).append((maker, num))
    ref = [w[4] for w in words if x0 <= w[0] < x1 and REF.match(w[4])]
    refw = [w for w in words if x0 <= w[0] < x1 and REF.match(w[4])]
    typ_words = [w for w in words if refw and x0 <= w[0] < x1 and refw[0][3] < w[1] < refw[0][3] + 12 and w[4].isupper()
                 and len(w[4]) > 1]  # single letters = spaced "M A N U F A C T U R E R" watermark
    typ = [" ".join(w[4] for w in sorted(typ_words, key=lambda v: v[0]))] if typ_words else []
    return {"ref": ref, "type": typ, "oe": oe, "comp": comp}


def held_reason(num):
    if not num.strip():
        return "maker printed with no number beside it"
    if "," in num or " " in num.strip():
        return "several numbers or a spaced number in one cell"
    return None


def main(pdf, outp):
    data = open(pdf, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    d = pymupdf.open(pdf)
    cards, diffs = [], []
    for i, page in enumerate(d):
        for x0, x1 in card_regions(page):
            a, b = pass_a(page, x0, x1), pass_b(page, x0, x1)
            if a is None and b is None:
                continue
            same = a is not None and b is not None and a["ref"] == b["ref"] and a["oe"] == [tuple(x) for x in b["oe"]] \
                and a["comp"] == [tuple(x) for x in b["comp"]] and a["type"] == b["type"]
            if not same:
                diffs.append({"page": i + 1, "x0": x0, "a": a, "b": b})
                continue
            if len(a["ref"]) != 1:
                diffs.append({"page": i + 1, "x0": x0, "why": "not exactly one UFI reference", "ref": a["ref"]})
                continue
            rows, held = [], []
            for kind, lst in (("oe", a["oe"]), ("competitor", a["comp"])):
                for maker, num in lst:
                    why = held_reason(num) or (None if maker else "no maker name on the line")
                    (held if why else rows).append({"kind": kind, "maker_printed": maker, "number": num, **({"why": why} if why else {})})
            cards.append({"page": i + 1, "side": "left" if x0 == 0 else "right", "ufi_ref": a["ref"][0],
                          "type": a["type"][0] if a["type"] else "", "applications": a["applications"],
                          "in_scope": bool(SCOPE.search(a["applications"])), "rows": rows, "held": held})
    out = {"doc": sha, "pages": d.page_count, "cards": cards, "diffs": diffs}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "cards": len(cards), "in_scope": sum(c["in_scope"] for c in cards),
                      "rows_in_scope": sum(len(c["rows"]) for c in cards if c["in_scope"]), "diffs": len(diffs)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

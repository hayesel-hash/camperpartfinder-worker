"""Reader for the HELLA PAGID "Spare parts for light commercial vehicles" brochure tables:
MANUFACTURER | MODEL | YEAR | ARTICLE (pictogram only) | ARTICLE NUMBER | OE NUMBER (";"-separated, wrapping lines).

Two passes that must agree:
  A: pymupdf words (get_text("words")), article numbers and OE cells cut by the header x positions;
  B: pdfplumber words (independent text extraction), same column logic.
An article's OE cell is every word in the OE column from the article number's line down to the next article number.

Scope rules (Larry, 29 Nov / 8 Dec 2026):
  - only pages whose MANUFACTURER column names exactly ONE vehicle maker are read (pages listing several makers print
    all their OE numbers in one cell without saying whose number is whose: not attributable without inference);
  - only base vehicles in scope (Fiat Ducato, Ford Transit, Mercedes Sprinter) are marked in_scope;
  - HELLA PAGID numbers printed with spaces are stored with the spaces removed, hyphen kept ("8DB 355 012-761" ->
    8DB355012-761); the printed form is kept in the label and the row text;
  - an OE number whose shape does not fit the maker's other numbers on the page is reported in "held", never corrected.
The ARTICLE column is a pictogram (pad / disc / caliper) with no text: the unit is not taken from it.

usage: python3 -I hella_pagid_lcv_tables.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

ART = re.compile(r"^8[A-Z]{2} \d{3} \d{3}-\d{3}$")
SCOPE = re.compile(r"\b(Ducato|Transit|Sprinter)\b")
OE_SHAPE = {
    # Ford: 7-digit FINIS codes or engineering / service numbers (letters and digits, no spaces)
    "Ford": re.compile(r"^(\d{7}|(?=[A-Z0-9]*[A-Z])(?=[A-Z0-9]*\d)[A-Z0-9]{9,14})$"),
}


def header_x(words):
    """x positions of the column headers (words given as (x0, top, x1, bottom, text))."""
    h = {}
    ws = sorted(words, key=lambda w: (round(w[1]), w[0]))
    for i, w in enumerate(ws):
        t = w[4]
        if t == "MANUFACTURER":
            h["maker"] = (w[0], w[3])
        elif t == "MODEL":
            h["model"] = (w[0], w[3])
        elif t == "YEAR":
            h["year"] = (w[0], w[3])
        elif t == "ARTICLE" and i + 1 < len(ws) and ws[i + 1][4] == "NUMBER" and abs(ws[i + 1][1] - w[1]) < 2:
            h["artno"] = (w[0], w[3])
        elif t == "OE" and i + 1 < len(ws) and ws[i + 1][4] == "NUMBER":
            h["oe"] = (w[0], w[3])
    return h


def read(words, page_h):
    h = header_x(words)
    if not {"maker", "model", "year", "artno", "oe"} <= set(h):
        return None
    top = h["oe"][1]
    body = [w for w in words if w[1] > top + 1 and w[3] < page_h - 70]  # footer caveat / page number below
    col = lambda w, a, b: h[a][0] - 3 <= w[0] < (h[b][0] - 3 if b else 10 ** 6)

    def lines(ws):
        out = {}
        for w in sorted(ws, key=lambda w: (w[1], w[0])):
            k = next((k for k in out if abs(k - w[1]) < 2.5), w[1])
            out.setdefault(k, []).append(w)
        return [(k, " ".join(x[4] for x in sorted(v, key=lambda x: x[0]))) for k, v in sorted(out.items())]

    makers = [t for _, t in lines([w for w in body if col(w, "maker", "model")])]
    models = [t for _, t in lines([w for w in body if col(w, "model", "year")])]
    years = " ".join(t for _, t in lines([w for w in body if col(w, "year", "artno") and w[0] < h["artno"][0] - 80]))
    arts = [(y, t) for y, t in lines([w for w in body if col(w, "artno", "oe")]) if ART.match(t)]
    oe_lines = lines([w for w in body if col(w, "oe", None)])
    rows = []
    for i, (y, a) in enumerate(arts):
        y_next = arts[i + 1][0] if i + 1 < len(arts) else 10 ** 6
        cell = " ".join(t for ly, t in oe_lines if y - 2 <= ly < y_next - 2)
        rows.append({"printed": a, "oe_cell": cell})
    return {"makers": makers, "models": models, "year": years, "rows": rows}


def pass_a(doc, i):
    p = doc[i]
    return read([w[:5] for w in p.get_text("words")], p.rect.height)


def pass_b(pdf, i):
    p = pdf.pages[i]
    return read([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words()], float(p.height))


def main(path, out):
    data = open(path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    doc = pymupdf.open(path)
    pdf = pdfplumber.open(path)
    pages, staged, held = [], [], []
    for i in range(doc.page_count):
        a, b = pass_a(doc, i), pass_b(pdf, i)
        if a is None and b is None:
            continue
        if a != b:
            pages.append({"page": i + 1, "agree": False})
            held.append({"page": i + 1, "reason": "passes disagree"})
            continue
        maker_set = sorted(set(a["makers"]))
        info = {"page": i + 1, "agree": True, "makers": a["makers"], "models": a["models"], "year": a["year"],
                "articles": len(a["rows"])}
        pages.append(info)
        if len(maker_set) != 1:
            held.append({"page": i + 1, "reason": "several vehicle makers in the MANUFACTURER column: " + ", ".join(maker_set)})
            continue
        maker = maker_set[0]
        model = " / ".join(a["models"])
        if not SCOPE.search(model):
            held.append({"page": i + 1, "reason": "vehicle not in base-vehicle scope: %s %s" % (maker, model)})
            continue
        shape = OE_SHAPE.get(maker)
        for r in a["rows"]:
            nums = [n.strip() for n in r["oe_cell"].split(";")]
            nums = [n for n in nums if n]
            stored = r["printed"].replace(" ", "")
            for n in nums:
                rec = {"page": i + 1, "aftermarket_printed": r["printed"], "aftermarket_number": stored, "oem_brand": maker,
                       "oem_number": n, "model": model, "year": a["year"], "oe_cell": r["oe_cell"]}
                if " " in n or shape is None or not shape.match(n):
                    rec["reason"] = "OE number shape does not fit the other %s numbers on the page (not corrected)" % maker
                    held.append(rec)
                else:
                    staged.append(rec)
    json.dump({"sha256": sha, "pages": pages, "staged": staged, "held": held}, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"sha256": sha, "staged": len(staged), "held": len(held),
                      "pages": [(p["page"], p.get("agree"), p.get("makers"), p.get("articles")) for p in pages]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

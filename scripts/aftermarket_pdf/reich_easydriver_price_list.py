"""Reich easydriver "Preis- und Ersatzteilliste" (327-715208D, Stand Januar 2023; InDesign, 2 pages).

Columns: Abbildung | Art.-Nr. (x ~153, regular) | Bezeichnung (x ~211: a bold title line, then regular description
lines) | two price columns (x >= 460, never read). The Art.-Nr. is vertically centred against its multi-line cell, so a
number belongs to the last bold title whose top is at or above the number's top (+3 pt); a title must get exactly one
number, otherwise its numbers are held. Name = title + ": " + the cell's description lines (title + first line when
that is over 200 characters). Chassis names in the text ("ALKO Vario III", "BPW Vario") are what the mounting kit is
made for (fitment), never a replacement.

Pass A = pymupdf dict lines (bold = the line's first span is in a Bold font; quotes may be set in another font), pass B = pdfplumber words with font names grouped into
lines (bold = first word bold); a row is kept only when both passes give the same number and name (compared without spaces).

usage: python3 -I reich_easydriver_price_list.py <pdf> <out.json>
"""
import json
import re
import sys

NUM = re.compile(r"^\d{3}-\d{3,}[A-Za-z]{0,2}\d?$")
X_NUM = (140, 205)
X_TXT = (205, 225)
X_PRICE = 455
Y_MAX = 755  # footer "Druckfehler ..." starts at 760


def cells(lines, page_no):
    """lines: dicts x0, top, text, bold. Returns rows and holds."""
    nums = [l for l in lines if X_NUM[0] <= l["x0"] < X_NUM[1] and NUM.match(l["text"].strip()) and l["top"] < Y_MAX]
    titles = sorted([l for l in lines if X_TXT[0] <= l["x0"] < X_TXT[1] and l["bold"] and l["top"] < Y_MAX
                     and l["text"].strip() not in ("Bezeichnung",)], key=lambda l: l["top"])
    body = [l for l in lines if X_TXT[0] <= l["x0"] < X_TXT[1] and not l["bold"] and l["top"] < Y_MAX]
    owner = {}
    for n in nums:
        above = [t for t in titles if t["top"] <= n["top"] + 3]
        if above:
            owner.setdefault(id(above[-1]), []).append(n)
    rows, holds = [], []
    for i, t in enumerate(titles):
        ns = owner.get(id(t), [])
        nxt = titles[i + 1]["top"] if i + 1 < len(titles) else Y_MAX
        desc = [b["text"].strip() for b in sorted(body, key=lambda b: b["top"]) if t["top"] < b["top"] < nxt - 1]
        title = re.sub(r"\s+", " ", t["text"]).strip().rstrip(",")
        name = title + (": " + " ".join(desc) if desc else "")
        name = re.sub(r"\s+", " ", name).strip()
        if len(name) > 200:
            name = title + (": " + desc[0] if desc else "")
        if len(ns) != 1:
            for n in ns:
                holds.append({"page": page_no, "number": n["text"].strip(), "why": "title with %d numbers" % len(ns)})
            continue
        rows.append({"page": page_no, "number": ns[0]["text"].strip(), "name": name})
    for n in nums:
        if not any(n is x for t in titles for x in owner.get(id(t), [])):
            holds.append({"page": page_no, "number": n["text"].strip(), "why": "no title above"})
    return rows, holds


def pass_a(path):
    import pymupdf
    out = []
    for i, p in enumerate(pymupdf.open(path)):
        lines = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                lines.append({"x0": l["bbox"][0], "top": l["bbox"][1], "text": "".join(s["text"] for s in l["spans"]),
                              "bold": "Bold" in spans[0]["font"]})
        out.append(cells(lines, i + 1))
    return out


def pass_b(path):
    import pdfplumber
    out = []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            ws = sorted(p.extract_words(extra_attrs=["fontname"], x_tolerance=1.5), key=lambda w: w["top"])
            rows = []  # words clustered by top (an italic word can sit 0.5 pt higher), then read left to right
            for w in ws:
                if rows and abs(rows[-1][0] - w["top"]) <= 2:
                    rows[-1][1].append(w)
                else:
                    rows.append([w["top"], [w]])
            lines = []
            for _, rw in rows:
                cur = None
                for w in sorted(rw, key=lambda w: w["x0"]):
                    col = "num" if w["x0"] < X_NUM[1] else ("txt" if w["x0"] < X_PRICE else "price")
                    if cur and cur["col"] == col and w["x0"] - cur["x1"] < 12:
                        cur["text"] += " " + w["text"]; cur["x1"] = w["x1"]
                    else:
                        cur = {"x0": w["x0"], "x1": w["x1"], "top": w["top"], "text": w["text"], "col": col,
                               "bold": "Bold" in w["fontname"]}
                        lines.append(cur)
            out.append(cells(lines, i + 1))
    return out


def main(pdf, out):
    a, b = pass_a(pdf), pass_b(pdf)
    agreed, disagree, holds = [], [], []
    for (ra, ha), (rb, hb) in zip(a, b):
        A = {r["number"]: r for r in ra}
        B = {r["number"]: r for r in rb}
        for k in sorted(set(A) | set(B)):
            if k in A and k in B and A[k]["name"].replace(" ", "") == B[k]["name"].replace(" ", ""):
                agreed.append(A[k])
            else:
                disagree.append({"number": k, "a": A.get(k), "b": B.get(k)})
        holds += ha + [h for h in hb if h not in ha]
    json.dump({"agreed": agreed, "disagree": disagree, "holds": holds}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"agreed": len(agreed), "disagree": len(disagree), "holds": len(holds)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

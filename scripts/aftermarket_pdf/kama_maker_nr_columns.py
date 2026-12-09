"""Two-pass reader for Kama Fritid (Swedish distributor) spare-parts lists with a labelled maker-number column:
"<Maker> nr | Benämning | KAMA Nr" (Omnistor awning lists, pages printed rotated 90 degrees) and
"Beteckning | Benämning | Isabella nr | KAMA nr" (Isabella awning-frame lists).

Larry's 27 Nov 2026 distributor decision: a maker's number printed in a column labelled with the maker's name is that maker's
part; the KAMA nr (FI-903059zzA, GPS-...) is Kama's stock number and is never a part; Beteckning is a drawing letter.
Columns come from the header labels of each table (each column runs from its label to the next label); rows are the text lines
below the header.  Omnistor numbers are printed in three spaced groups ("51 1054 00") and stored unspaced (51105400, the form
Thule's own 2012 list prints old Omnistor numbers in); a group printed as "**" (colour placeholder, "** = 10 - 18 - 19 ...")
is held.  The section is the page's "Reservdelsförteckning / Reservdelslista ..." title (the awning or frame model).
Name = Benämning + " [<first section>( +N more lists)]"; the same number under several sections with the same Benämning is one row;
different Benämning -> held.

Pass A: pymupdf words mapped to the upright page with the page's rotation matrix; pass B: pdfplumber words (upright).
Both passes must give identical (page, number, name) rows.
usage: python3 -I kama_maker_nr_columns.py <pdf> <out.json> <maker label: Omnistor|Isabella>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

LABELS = ("Beteckning", "Omnistor", "Isabella", "Benämning", "KAMA")
SPACED = re.compile(r"^(\d{2}) (\d{4}) (\d{2}|\*\*)$")
ISA = re.compile(r"^(?:9\d{8}|9\d{5}z{0,2}[A-Z]{1,3})$")   # 900060018 or 903059zzA as printed


def sq(t):
    return " ".join(t.split())


def lines_of(words):
    L = []
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        if L and abs(w[1] - L[-1][0][1]) < 2.5:
            L[-1].append(w)
        else:
            L.append([w])
    return [sorted(l, key=lambda w: w[0]) for l in L]


def build(words, pno, maker):
    rows, held = [], []
    L = lines_of(words)
    sect = ""
    for l in L:
        t = sq(" ".join(w[4] for w in l))
        if t.startswith("Reservdelsförteckning") or t.startswith("Reservdelslista"):
            sect = re.sub(r"\s*Sid \d+/\d+$", "", t).replace("Reservdelsförteckning", "").replace("Reservdelslista", "").strip()
    heads = [l for l in L if any(w[4] == "Benämning" for w in l) and any(w[4] == maker for w in l)]
    for k, h in enumerate(heads):
        labs = sorted([w for w in h if w[4] in LABELS], key=lambda w: w[0])
        cols = []
        for i, w in enumerate(labs):
            x1 = labs[i + 1][0] - 4 if i + 1 < len(labs) else 10_000
            cols.append((w[4], w[0] - 4, x1))
        ybot = heads[k + 1][0][1] if k + 1 < len(heads) else 10_000
        for l in L:
            y = l[0][1]
            if not (h[0][1] + 3 < y < ybot - 1):
                continue
            cell = {c: sq(" ".join(w[4] for w in l if x0 <= w[0] < x1)) for c, x0, x1 in cols}
            num, name = cell.get(maker, ""), cell.get("Benämning", "")
            if not num:
                continue
            if maker == "Omnistor":
                m = SPACED.match(num)
                if not m:
                    held.append({"page": pno + 1, "number": num, "reason": "not a 2-4-2 Omnistor number"}); continue
                if m.group(3) == "**":
                    held.append({"page": pno + 1, "number": num, "reason": "colour placeholder **", "name": name}); continue
                num = "".join(m.groups())
            elif maker == "Isabella":
                if not ISA.match(num):
                    held.append({"page": pno + 1, "number": num, "reason": "not one Isabella frame number", "name": name}); continue
            if not name:
                held.append({"page": pno + 1, "number": num, "reason": "no Benämning on the line"}); continue
            rows.append({"page": pno + 1, "number": num, "name": name, "section": sect})
    return rows, held


def pass_a(pdf):
    rows, held = [], []
    for pno, p in enumerate(pymupdf.open(pdf)):
        M = p.rotation_matrix
        ws = []
        for w in p.get_text("words"):
            r = pymupdf.Rect(w[:4]) * M
            ws.append((r.x0, r.y0, r.x1, r.y1, w[4]))
        a, b = build(ws, pno, MAKER); rows += a; held += b
    return rows, held


def pass_b(pdf):
    rows, held = [], []
    with pdfplumber.open(pdf) as d:
        for pno, p in enumerate(d.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5, y_tolerance=2)]
            a, b = build(ws, pno, MAKER); rows += a; held += b
    return rows, held


def main(pdf, out, maker):
    global MAKER
    MAKER = maker
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    (a, ha), (b, hb) = pass_a(pdf), pass_b(pdf)
    S = lambda t: re.sub(r"\s+", "", t)
    key = lambda r: (r["page"], r["number"], S(r["name"]), S(r["section"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    by = {}
    for r in a:
        by.setdefault(r["number"], []).append(r)
    rows, held = [], list(ha)
    for num, rs in by.items():
        names = {r["name"] for r in rs}
        if len({S(n).lower() for n in names}) > 1:
            held.append({"number": num, "reason": "number printed with two names", "text": " | ".join(sorted(names))}); continue
        secs = []
        for r in rs:
            if r["section"] and r["section"] not in secs:
                secs.append(r["section"])
        # long model lists are shortened: first section + how many more (keeps names short; fitment only)
        tag = secs[0] + (f" +{len(secs) - 1} more lists" if len(secs) > 1 else "") if secs else ""
        name = rs[0]["name"] + (" [" + tag + "]" if tag else "")
        rows.append((rs[0]["page"], num, name.replace("|", "/")))
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|0" for n, (p, num, name) in enumerate(rows, 1)]
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": ka == kb, "pass_a": len(a), "pass_b": len(b),
           "only_a": sorted(set(ka) - set(kb))[:15], "only_b": sorted(set(kb) - set(ka))[:15],
           "sections": {"0": f"Kama Fritid spare-parts list, {maker} nr column"}, "rows": "\n".join(lines), "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agree": ka == kb, "only_a": len(set(ka) - set(kb)),
                      "only_b": len(set(kb) - set(ka)), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:4])

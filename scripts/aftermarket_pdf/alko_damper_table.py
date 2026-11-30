"""Two-pass reader for AL-KO's "Übersicht Stoßdämpfer Auflaufeinrichtung (sortiert nach AE-Typ)" (overrun-device damper
overview, AL-KO logo, "Erstellt: 18.01.2016", 2 pages; ChatGPT title "AL-KO - Overrun Damper Replacement Number Table 2016").

Layout: one ruled table per page under a section label and damper photo(s):
  page 1 "Ausführung mit zwei Augen":       Art.-Nr. | Auflaufeinrichtung | Bemerkung | Ersatz ist
  page 2 "Ausführung mit Auge und Gewinde":  Art.-Nr. | Auflaufeinrichtung | Bemerkung | Typ | Ersatz ist   (Typ A / Typ B)
"Ersatz ist" (= "replacement is") is AL-KO's own old -> new number for the damper -> legacy-map v2 (same maker).

Pass A: pymupdf words placed in the header columns by x (column starts = header word x0), rows grouped by baseline.
Pass B: pdfplumber find_tables() on the ruled grid (cell text).
Only rows both passes give identically (all cells) are returned.
Output: rows (every Art.-Nr. with its cells) and pairs (Art.-Nr. -> Ersatz ist).
usage: python3 -I alko_damper_table.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^L?\d{6,10}$")
HDR = ["Art.-Nr.", "Auflaufeinrichtung", "Bemerkung", "Typ", "Ersatz"]


def sp(s):
    return " ".join((s or "").split())


def pass_a(doc):
    out = []
    for pno, page in enumerate(doc, 1):
        ws = page.get_text("words")
        # header row = the line holding "Art.-Nr." (the page title also contains "Auflaufeinrichtung")
        art = [w for w in ws if w[4] == "Art.-Nr."]
        if not art:
            continue
        hy = (art[0][1] + art[0][3]) / 2
        hdr = {w[4]: w[0] for w in ws if abs((w[1] + w[3]) / 2 - hy) < 2 and w[4] in HDR}
        cols = sorted(hdr.items(), key=lambda kv: kv[1])
        names = [k for k, _ in cols]
        starts = [x for _, x in cols]
        lines = {}
        for w in ws:
            yc = (w[1] + w[3]) / 2
            if yc <= hy + 4:
                continue
            key = next((k for k in lines if abs(k - yc) < 2.5), yc)
            lines.setdefault(key, []).append(w)
        for yc in sorted(lines):
            cells = {n: [] for n in names}
            for w in sorted(lines[yc], key=lambda w: w[0]):
                i = max(j for j, x in enumerate(starts) if w[0] >= x - 3) if w[0] >= starts[0] - 3 else None
                if i is not None:
                    cells[names[i]].append(w[4])
            c = {n: sp(" ".join(v)) for n, v in cells.items()}
            if not NUM.match(c.get("Art.-Nr.", "")):
                continue
            out.append((pno, c["Art.-Nr."], c["Auflaufeinrichtung"], c["Bemerkung"], c.get("Typ", ""), c.get("Ersatz", "")))
    return out


def pass_b(pdf):
    out = []
    with pdfplumber.open(pdf) as pl:
        for pno, page in enumerate(pl.pages, 1):
            for t in page.find_tables():
                rows = t.extract()
                if not rows or sp(rows[0][0]) != "Art.-Nr.":
                    continue
                head = [sp(h) for h in rows[0]]
                for r in rows[1:]:
                    c = dict(zip(head, [sp(x) for x in r]))
                    if not NUM.match(c.get("Art.-Nr.", "")):
                        continue
                    out.append((pno, c["Art.-Nr."], c["Auflaufeinrichtung"], c["Bemerkung"], c.get("Typ", ""),
                                c.get("Ersatz ist", "")))
    return out


SECTION = {1: "Ausführung mit zwei Augen", 2: "Ausführung mit Auge und Gewinde"}


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    a, b = pass_a(doc), pass_b(pdf)
    sb, sa = set(b), set(a)
    agree = [r for r in a if r in sb]
    held = [{"row": r, "reason": "pass A only"} for r in a if r not in sb]
    held += [{"row": r, "reason": "pass B only"} for r in b if r not in sa]
    rows, pairs = [], []
    for pno, num, ae, rem, typ, rep in agree:
        rows.append({"page": pno, "number": num, "ae": ae, "remark": rem, "typ": typ, "replacement": rep,
                     "section": SECTION.get(pno, "")})
        if rep:
            if not NUM.match(rep):
                held.append({"row": [pno, num, ae, rem, typ, rep], "reason": "Ersatz ist cell not one number"})
            elif rep == num:
                held.append({"row": [pno, num, ae, rem, typ, rep], "reason": "replacement equals the number"})
            else:
                pairs.append({"page": pno, "old": num, "new": rep, "ae": ae, "remark": rem, "typ": typ,
                              "section": SECTION.get(pno, "")})
    res = {"file": pdf, "doc": sha, "pages": doc.page_count, "pass_a": len(a), "pass_b": len(b), "agree": len(agree),
           "rows": rows, "pairs": pairs, "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "a": len(a), "b": len(b), "agree": len(agree), "pairs": len(pairs),
                      "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

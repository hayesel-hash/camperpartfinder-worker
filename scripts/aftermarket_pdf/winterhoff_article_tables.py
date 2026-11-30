"""Two-pass reader for Winterhoff catalogue article tables (WS 3000 / WS 3500 coupling chapter, printed pp 8-11, PDF of
March 2014; Michael's folder 30 Nov 2026).

Each table has a four-language header block whose first (German) line names the columns: "Art.-Nr. | Artikel-Bez. |
passend für | [Zertifikate |] [Bemerkung |] Gewicht", or on the coupling page "Art.-Nr. | Artikel-Bez. | Deichsel-Ø |
Anhängelast | Stützlast | Kugel-Ø | D/Dc-Wert | Gewicht | EG 94/20-Nr. | ECE R55-Nr.".  Columns run from each German
header word's x0 to the next one's; a row is a baseline below the header whose first word is a 4-digit article number
in the Art.-Nr. column (the next header block or a gap of more than 40 pt ends the table).

Row name = the Artikel-Bez. cell as printed; then "(suitable for: <passend für>)", the coupling page's shaft / load /
ball cells, and "[certificates: ...]" when printed.  The weight and the type-approval numbers are left out.  Held, never
loaded: rows whose Bemerkung asks to specify a variant when ordering ("... erhältlich - bitte angeben": the number
covers several threads / colours), rows with an empty name cell, a number printed twice with different names.
Pass A: pymupdf words.  Pass B: pdfplumber words (x_tolerance 1.5).  Only rows both passes give identically are kept.
usage: python3 -I winterhoff_article_tables.py <pdf> <out.json> "<section label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

ART = re.compile(r"^\d{4}$")
FIRST = ("Art.-Nr.", "Artikel-Bez.")
COLS = {"Artikel-Bez.": "name", "passend": "fits", "Zertifikate": "cert", "Bemerkung": "remark", "Gewicht": "weight",
        "Deichsel-Ø": "shaft", "Anhängelast": "load", "Stützlast": "nose", "Kugel-Ø": "ball", "D/Dc-Wert": "d",
        "EG": "eg", "ECE": "ece"}
SPEC = (("shaft", "shaft Ø"), ("load", "towed load"), ("nose", "nose load"), ("ball", "ball Ø"), ("d", "D/Dc"))


def clean(s):
    return " ".join(s.split())


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def read(words):
    """words (x0, y0, x1, y1, text) of one page -> (rows [(number, name)], held [(number, why)])"""
    lines = lines_of(words)
    rows, held = [], []
    for li, (yc, ws) in enumerate(lines):
        if not ws or ws[0][4] != "Art.-Nr." or len(ws) < 3 or ws[1][4] != "Artikel-Bez.":
            continue
        heads = [(w[0], COLS.get(w[4].split()[0])) for w in ws[1:] if COLS.get(w[4].split()[0])]
        cols = [(ws[0][0], "art")] + heads
        bounds = [(c[0] - 3, (cols[i + 1][0] - 3) if i + 1 < len(cols) else 10_000, c[1]) for i, c in enumerate(cols)]
        last_y = yc
        for yc2, ws2 in lines[li + 1:]:
            if ws2[0][4] == "Art.-Nr.":
                break
            if ART.match(ws2[0][4]) and abs(ws2[0][0] - ws[0][0]) < 6:
                if yc2 - last_y > 40:
                    break
                last_y = yc2
                cells = {}
                for w in ws2:
                    for x0, x1, key in bounds:
                        if x0 <= w[0] < x1:
                            cells.setdefault(key, []).append(w[4])
                            break
                cells = {k: clean(" ".join(v)) for k, v in cells.items()}
                num = cells.get("art", "")
                if not ART.match(num):
                    held.append((ws2[0][4], "article cell is not one 4-digit number")); continue
                name = cells.get("name", "")
                if not name:
                    held.append((num, "no name in the Artikel-Bez. cell")); continue
                if re.search(r"bitte angeben", cells.get("remark", ""), re.I):
                    held.append((num, "remark asks to specify a variant when ordering: " + cells["remark"])); continue
                desc = name
                if cells.get("fits"):
                    desc += f" (suitable for: {cells['fits']})"
                spec = [f"{label} {cells[k]}" for k, label in SPEC if cells.get(k)]
                if spec:
                    desc += " (" + ", ".join(spec) + ")"
                if cells.get("cert"):
                    desc += f" [certificates: {cells['cert']}]"
                if cells.get("remark"):
                    desc += f" [{cells['remark']}]"
                rows.append((num, desc))
    return rows, held


def words_a(page):
    return [tuple(w[:5]) for w in page.get_text("words")]


def words_b(ppage):
    return [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in ppage.extract_words(x_tolerance=1.5)]


def main(pdf, outp, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    per, held, diffs = {}, [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            ra, ha = read(words_a(page))
            rb, hb = read(words_b(pl.pages[i]))
            if ra != rb:
                diffs.append({"page": i + 1, "only_a": [r for r in ra if r not in rb], "only_b": [r for r in rb if r not in ra]})
            for r in ra:
                if r in rb:
                    per.setdefault(r[0], []).append((i + 1, r[1]))
            held += [{"page": i + 1, "number": n, "why": w} for n, w in ha if (n, w) in hb]
    lines, conflicts = [], []
    for num, occ in sorted(per.items(), key=lambda kv: (kv[1][0][0], kv[0])):
        if len({d for _, d in occ}) > 1:
            conflicts.append({"number": num, "names": sorted({d for _, d in occ})}); continue
        pg, d = occ[0]
        lines.append((pg, num, d))
    lines.sort(key=lambda x: x[0])
    rows, nper = [], {}
    for pg, num, d in lines:
        nper[pg] = nper.get(pg, 0) + 1
        rows.append(f"{pg}|{nper[pg]}|{num}|{d.replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": bool(rows) and not diffs, "diffs": diffs, "numbers": len(rows),
           "held": held, "conflicts": conflicts, "sections": {"0": label}, "rows": "\n".join(rows)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({k: out[k] for k in ("agree", "numbers", "diffs", "held", "conflicts")}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:4])

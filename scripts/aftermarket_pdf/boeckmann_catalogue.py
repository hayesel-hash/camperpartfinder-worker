"""Böckmann Fahrzeugwerke "Ersatzteilkatalog 2022" (German, LibreOffice export, 133 pages; Michael's folder). One "Modell"
column at x ~197 (a picture column on the left): a bold 14 pt product title (one or two lines), the Böckmann article
number alone on a 10 pt line (7 digits), 10 pt description lines, then usually "GEWICHT: <n> kg". Pages 1-2 (cover,
contents) and the "Stichwortverzeichnis" index (pages 125-133) have no bold 14 pt titles and give no rows.

Row = title + number + description; the description stored is "<title> - <description lines>" (the title often carries
words the description does not, e.g. "Pilzendstück"); the weight line is dropped. Held: a title with two number lines,
a number line with no title above it. Section = footer section text ("Fahrgestell / Achse") + printed page number.
Pass A pymupdf "dict" lines, pass B pdfplumber words grouped by line; only rows both passes give identically are kept.
Böckmann components for AL-KO / Knott running gear keep the maker and type in the description ("Bremstrommel komplett
AL-KO Typ: RB2051AB") - fitment / content wording, never an interchange claim.
usage: python3 -I boeckmann_catalogue.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^\d{5,9}$")


def norm(s):
    return " ".join(s.split()).replace(" ,", ",")


def rows_from(lines):
    """lines: [(x0, top, text, is_title)] of the Modell column, any order. Returns (rows, held)."""
    rows, held = [], []
    title, num, desc, extra = [], None, [], []
    prev_title = False

    def emit():
        if num and title:
            if extra:
                held.append({"title": norm(" ".join(title)), "numbers": [num] + extra})
            else:
                d = norm(" ".join(title))
                if desc:
                    d += " - " + norm(" ".join(desc))
                rows.append((num, d))
    for x0, top, text, is_title in sorted(lines, key=lambda r: r[1]):
        t = text.strip()
        if not t:
            continue
        if is_title:
            if not prev_title:
                emit()
                title, num, desc, extra = [], None, [], []
            title.append(t)
            prev_title = True
            continue
        prev_title = False
        if NUM.match(t):
            if not title:
                held.append({"title": None, "numbers": [t]})
            elif num is None and not desc:
                num = t
            else:
                extra.append(t)
            continue
        if t.startswith("GEWICHT:"):
            continue
        if num:
            desc.append(t)
    emit()
    return rows, held


def lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][0] - 1) > 0.01:
                continue
            x0, top = l["bbox"][0], l["bbox"][1]
            if not (190 <= x0 <= 210 and 60 <= top <= 765):
                continue
            s = l["spans"][0]
            txt = "".join(x["text"] for x in l["spans"])
            out.append((x0, top, txt, "Bold" in s["font"] and s["size"] >= 12))
    return out


def lines_b(pp):
    ws = pp.extract_words(x_tolerance=1.5, extra_attrs=["fontname", "size"])
    ws = [w for w in ws if 60 <= w["top"] <= 765]
    ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
    groups = []
    for w in ws:
        for g in groups:
            if abs(g[0]["top"] - w["top"]) <= 2:
                g.append(w); break
        else:
            groups.append([w])
    out = []
    for g in groups:
        g.sort(key=lambda w: w["x0"])
        if not (190 <= g[0]["x0"] <= 210):
            continue
        out.append((g[0]["x0"], g[0]["top"], " ".join(w["text"] for w in g),
                    "Bold" in g[0]["fontname"] and g[0]["size"] >= 12))
    return out


def section(page, pno):
    sec, printed = None, None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if l["bbox"][1] > 765 and t:
                if t.isdigit():
                    printed = t
                elif "Ersatzteilkatalog" not in t:
                    sec = norm(t)
    return f"printed p{printed or '?'}: {sec}" if sec else f"page {pno}"


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    rows, diffs, sections, held = [], [], {}, []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            a, ha = rows_from(lines_a(doc[pno]))
            b, hb = rows_from(lines_b(pl.pages[pno]))
            held += [dict(h, page=pno + 1) for h in ha]
            if set(a) != set(b):
                diffs.append({"page": pno + 1, "only_a": sorted(set(a) - set(b))[:4], "only_b": sorted(set(b) - set(a))[:4]})
            lab = f"{label}: {section(doc[pno], pno + 1)}"
            for n, d in a:
                if (n, d) in b:
                    sec = next((k for k, v in sections.items() if v == lab), None)
                    if sec is None:
                        sec = str(len(sections)); sections[sec] = lab
                    rows.append([pno + 1, n, d, sec])
    descs = {}
    for r in rows:
        descs.setdefault(r[1], []).append(r)
    two = {n: sorted({r[2] for r in rs}) for n, rs in descs.items() if len({r[2] for r in rs}) > 1}
    out_rows, cnt, seen = [], {}, set()
    for r in rows:
        if r[1] in two or r[1] in seen:
            continue
        seen.add(r[1])
        again = sorted({x[0] for x in descs[r[1]][1:]} - {r[0]})
        more = f" (also printed on pdf page {', '.join(map(str, again))})" if again else ""
        cnt[r[0]] = cnt.get(r[0], 0) + 1
        out_rows.append(f"{r[0]}|{cnt[r[0]]}|{r[1]}|{r[2]}{more}|{r[3]}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "held_two_descriptions": two, "held_rows": held, "rows_read": len(rows), "rows": "\n".join(out_rows)}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows_read": len(rows), "rows": len(out_rows), "two": len(two),
                      "held": len(held), "diff_pages": [d["page"] for d in diffs]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

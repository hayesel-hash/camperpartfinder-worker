"""Truma "Spare parts <model> (<production period>)" sheets (TCPDF exports, e.g. Combi 2 / 4 / 6 E UK, Combi 4 from
06/2018, dated 07.03.2019): a table  Item no. | Article no. | Description | Quantity | Unit  under the page title
"Spare parts Combi 6 E UK (06/2007-04/2013)  Page 1 / 2  07.03.2019".  Each production period is its own sheet.

Pass A: pymupdf text lines (one cell per line: item, article, description..., quantity, unit).
Pass B: pdfplumber words placed in the header columns by x, rows grouped by baseline.
Only rows both passes give identically (article number, item, description) are returned; the section is the sheet
title (model + production period), so a number used on several sheets gets one row per sheet.
usage: python3 -I truma_tcpdf_spare_list.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

ART = re.compile(r"^\d{5}-(?:\d{5}|\d{2})$")  # NNNNN-NN assembly numbers (46091-01) added 30 Nov 2026
TITLE = re.compile(r"^Spare parts (.+?)\s*$")
UNITS = {"PC", "PCS", "M", "SET", "KG", "L"}


def clean(s):
    return " ".join(s.split())


def pass_a(page):
    lines = [clean(l) for l in page.get_text("text").split("\n") if clean(l)]
    title = next((TITLE.match(l).group(1) for l in lines if TITLE.match(l)), None)
    rows = []
    i = 0
    while i < len(lines):
        if re.fullmatch(r"\d{1,4}", lines[i]) and i + 1 < len(lines) and ART.match(lines[i + 1]):
            item, art = lines[i], lines[i + 1]
            j = i + 2
            desc = []
            while j < len(lines) and not re.fullmatch(r"\d+(?:[.,]\d+)?", lines[j]):
                desc.append(lines[j]); j += 1
            if j + 1 < len(lines) and lines[j + 1].upper() in UNITS:
                rows.append((item, art, clean(" ".join(desc))))
                i = j + 2
                continue
        i += 1
    return title, rows


def pass_b(page):
    words = page.extract_words(x_tolerance=1.5, keep_blank_chars=False)
    hdr = {w["text"]: w for w in words if w["text"] in ("Item", "Article", "Description", "Quantity", "Unit")}
    if not all(k in hdr for k in ("Article", "Description", "Quantity")):
        return []
    x_art, x_desc, x_qty = hdr["Article"]["x0"], hdr["Description"]["x0"], hdr["Quantity"]["x0"]
    top = max(hdr[k]["bottom"] for k in ("Article", "Description", "Quantity"))
    body = [w for w in words if w["top"] > top + 1]
    lines = {}
    for w in body:
        key = round(w["bottom"])
        k = next((kk for kk in lines if abs(kk - key) <= 2), key)
        lines.setdefault(k, []).append(w)
    rows = []
    for k in sorted(lines):
        ws = sorted(lines[k], key=lambda w: w["x0"])
        item = [w["text"] for w in ws if w["x1"] <= x_art - 1]
        art = [w["text"] for w in ws if x_art - 1 <= w["x0"] < x_desc - 1]
        desc = [w["text"] for w in ws if x_desc - 1 <= w["x0"] < x_qty - 1]
        if len(art) == 1 and ART.match(art[0]) and len(item) == 1:
            rows.append((item[0], art[0], clean(" ".join(desc))))
    return rows


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, rows_out, diffs = {}, [], []
    n_all = 0
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            title, a = pass_a(doc[pno])
            b = pass_b(pl.pages[pno])
            if not a and not b:
                continue
            title = title or "untitled sheet"
            m = re.match(r"(.+?)\s+Page \d+ / \d+", title)
            sec_title = m.group(1) if m else title
            sec = next((k for k, v in sections.items() if v == f"{label}: {sec_title}"), None)
            if sec is None:
                sec = str(len(sections)); sections[sec] = f"{label}: {sec_title}"
            sa, sb = set(a), set(b)
            if sa != sb:
                diffs.append({"page": pno + 1, "only_a": sorted(sa - sb), "only_b": sorted(sb - sa)})
            n_all += len(sa | sb)
            k = 0
            for item, art, desc in a:
                if (item, art, desc) in sb:
                    k += 1
                    rows_out.append(f"{pno + 1}|{k}|{art}|{desc} ({sec_title} item {item})|{sec}")
    res = {"doc": sha, "pages": doc.page_count, "agree": True, "all_rows_agree": not diffs, "diffs": diffs,
           "numbers": len({r.split('|')[2] for r in rows_out}), "rows_read": n_all, "sections": sections,
           "rows": "\n".join(rows_out)}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("doc", "all_rows_agree", "numbers", "rows_read")} | {"rows": len(rows_out), "diffs": diffs[:3]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

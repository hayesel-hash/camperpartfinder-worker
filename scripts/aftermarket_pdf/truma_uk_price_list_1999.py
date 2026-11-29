"""Two-pass reader for Truma's UK price list "Leisure Products" (Preisl. Camp 07/99 U.K., QuarkXPress / Distiller 3.01,
24 pages; Michael's batch 4 "Truma - Leisure Products and Numbered Accessories 1999").

Layout: Part No. | £ Ex. VAT (with £ Inc. VAT in bold on the line below) | Product information. A row is a Truma number
(NNNNN-NN or NNNNN-NNNNN) at the left margin (x < 80 pt); its description is the first line of the Product information
cell, i.e. the words on the same baseline (2.5 pt) from 120 pt to 400 pt right of the number's left edge (odd and even
pages have different margins: numbers at x ~ 20 or ~ 51; the grey spec boxes / photos further right never share a row's
baseline in this list), prices (d.dd) removed. Continuation lines are not kept.
Pass A pymupdf words, pass B pdfplumber words; only rows on which both passes give the same number and description are
kept; a number printed with two different descriptions is not loaded. Prices are never stored.

usage: python3 -I truma_uk_price_list_1999.py <pdf> <out.json> "<section label>"
"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM = re.compile(r"^\d{5}-\d{2}(?:\d{3})?$")
ANY = re.compile(r"(?<![\d-])(\d{5}-\d{2}(?:\d{3})?)(?![\d-])")
PRICE = re.compile(r"^\d{1,3}(?:,\d{3})*\.\d{2}$")
NUM_MAX_X, DESC_DX, DESC_MAX_DX = 80, 120, 400


def norm(t):
    return " ".join(t.replace("\xa0", " ").split()).strip(" ,;")


def rows_of(words):
    """words: (x0, x1, bottom, text). Returns [(number, description)] in reading order."""
    out = []
    for x0, x1, y, t in words:
        if x0 < NUM_MAX_X and NUM.match(t):
            line = sorted((w for w in words if abs(w[2] - y) < 2.5 and x0 + DESC_DX <= w[0] < x0 + DESC_MAX_DX
                           and not PRICE.match(w[3])),
                          key=lambda w: w[0])
            out.append((round(y), t, norm(" ".join(w[3] for w in line))))
    out.sort()
    return [(n, d) for _, n, d in out]


def main(pdf, outp, section):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, other, noname = [], [], [], []
    for i, p in enumerate(d):
        a = rows_of([(w[0], w[2], w[3], w[4]) for w in p.get_text("words")])
        b = rows_of([(w["x0"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[i].extract_words()])
        if a != b:
            diffs.append({"page": i + 1, "only_a": [x for x in a if x not in b][:6], "only_b": [x for x in b if x not in a][:6]})
        got = {n for n, _ in a} | {n for n, _ in b}
        for m in ANY.finditer(p.get_text()):
            if m.group(1) not in got:
                other.append({"page": i + 1, "number": m.group(1)})
        for n, desc in a:
            if (n, desc) in b:
                (keep if desc else noname).append((i + 1, n, desc))
    names = {}
    for pg, n, desc in keep:
        names.setdefault(n, set()).add(desc.casefold())
    conflict = {n for n, v in names.items() if len(v) > 1}
    lines, seen, per_page = [], set(), {}
    for pg, n, desc in keep:
        if n in conflict or n in seen:
            continue
        seen.add(n)
        per_page[pg] = per_page.get(pg, 0) + 1
        lines.append(f"{pg}|{per_page[pg]}|{n}|{desc.replace('|', '/')}|0")
    out = {"doc": sha, "pages": d.page_count, "agree": not diffs and bool(lines), "diffs": diffs, "rows_total": len(keep),
           "numbers": len(seen), "sections": {"0": section}, "rows": "\n".join(lines), "conflicts": sorted(conflict),
           "embedded": other, "no_name": [{"page": pg, "number": n} for pg, n, _ in noname]}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "rows": len(keep), "numbers": len(seen), "diffs": diffs[:5],
                      "conflicts": sorted(conflict), "embedded": len(other), "no_name": out["no_name"][:10]}, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

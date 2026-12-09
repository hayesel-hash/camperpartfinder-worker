"""Two-pass reader for Truma "Part No. | Product information" price-list layouts (e.g. "Leisure Products" July 2002,
Acrobat Distiller 4.0, LinotypeUnivers 9 pt).

Layout: each orderable item prints its part number (5-2 or 5-5 digits, 9 pt) alone in the left "Part No." column
(x0 ~ 20-55 pt) and its description in the "Product information" column (x0 ~ 160-200 pt) starting on the SAME baseline;
the description may wrap onto the following lines of that column. Headings in the description column ("Flue kits
Trumatic S 2200", 12 pt line height) and spec boxes further right (x0 >= 400: "Product Ident. Number", "Weight") are
not part of any row.

Row = (number, description). Description = the description-column line(s) on the number's baseline (matched by line bottom) plus each following
description-column line whose top lies within 3 pt of the previous line's bottom, stopping at the next number's
baseline, at a taller line (heading) or at a gap.
Pass A: pymupdf dict lines. Pass B: pdfplumber words clustered by `bottom` (1 pt; mixed fonts share the baseline, not the top) and split into\nline segments at horizontal gaps over 12 pt (right-hand pages run descriptions past x 400, so no fixed column cut).
Rows are kept only when both passes give the same number and description on the same page. A number printed on two
rows with different descriptions is held; numbers anywhere else on the page (running text, tables) are reported as
`embedded` and never loaded.

usage: python3 -I truma_part_no_info_list.py <pdf> <out.json> "<section title>"
"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM = re.compile(r"^\d{5}-\d{2}(?:\d{3})?$")
ANY = re.compile(r"\b\d{5}-\d{2}(?:\d{3})?\b")
NUM_X = (10, 120)     # Part No. column
DESC_X = (140, 400)   # Product information column
MAX_LINE_H = 10.5     # 9 pt body lines are ~9 pt tall; headings are taller


def norm(t):
    t = t.replace("\xa0", " ").replace(" ", " ")
    return " ".join(t.split()).strip(" ,;")


def rows_from_lines(lines):
    """lines: list of (x0, top, bottom, text) for one page. Returns list of (number, description)."""
    nums = sorted([(t, b, x, s) for x, t, b, s in lines if NUM_X[0] <= x < NUM_X[1] and NUM.match(norm(s))],
                  key=lambda r: r[0])
    desc = sorted([(t, b, x, s) for x, t, b, s in lines if DESC_X[0] <= x < DESC_X[1]], key=lambda r: r[0])
    out = []
    for i, (t, b, x, s) in enumerate(nums):
        nxt = nums[i + 1][0] if i + 1 < len(nums) else 1e9
        first = sorted([d for d in desc if abs(d[1] - b) <= 1.5], key=lambda d: d[2])
        if not first or any(d[1] - d[0] > MAX_LINE_H for d in first):
            out.append((norm(s), ""))
            continue
        parts = [d[3] for d in first]
        prev_b = max(d[1] for d in first)
        for d in desc:
            if d[1] <= prev_b + 1.5 and abs(d[1] - b) <= 1.5:
                continue
            if d[1] <= b + 1.5:
                continue
            if d[0] >= nxt - 1.5 or d[0] - prev_b > 3 or d[1] - d[0] > MAX_LINE_H:
                if d[0] > prev_b - 0.5:
                    break
                continue
            parts.append(d[3])
            prev_b = d[1]
        out.append((norm(s), norm(" ".join(parts))))
    return out


def pass_a(doc):
    res = {}
    for pi, page in enumerate(doc):
        lines = []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                txt = "".join(s["text"] for s in l["spans"])
                if txt.strip():
                    lines.append((l["bbox"][0], l["bbox"][1], l["bbox"][3], txt))
        res[pi + 1] = rows_from_lines(lines)
    return res


def pass_b(pdf):
    res = {}
    for pi, page in enumerate(pdf.pages):
        words = sorted(page.extract_words(x_tolerance=1.5), key=lambda w: (w["bottom"], w["x0"]))
        clusters = []  # words sharing a baseline (bottom within 1.0 pt of the cluster's first word)
        for w in words:
            if clusters and abs(clusters[-1][0]["bottom"] - w["bottom"]) <= 1.0:
                clusters[-1].append(w)
            else:
                clusters.append([w])
        lines = []
        for c in clusters:
            c.sort(key=lambda w: w["x0"])
            seg = [c[0]]
            for w in c[1:]:
                if w["x0"] - seg[-1]["x1"] > 12:  # a column gap ends the segment
                    lines.append(_seg(seg)); seg = [w]
                else:
                    seg.append(w)
            lines.append(_seg(seg))
        res[pi + 1] = rows_from_lines(lines)
    return res


def _seg(ws):
    return (ws[0]["x0"], min(w["top"] for w in ws), max(w["bottom"] for w in ws), " ".join(w["text"] for w in ws))


def main(pdfp, outp, title):
    data = open(pdfp, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    doc = pymupdf.open(pdfp)
    a = pass_a(doc)
    with pdfplumber.open(pdfp) as pdf:
        b = pass_b(pdf)
    rows, held, diffs, embedded = [], [], [], []
    seen = {}
    for p in sorted(a):
        sa, sb = a[p], b.get(p, [])
        if sa != sb:
            diffs.append({"page": p, "a_only": [r for r in sa if r not in sb], "b_only": [r for r in sb if r not in sa]})
        for num, d in sa:
            if (num, d) not in sb:
                held.append({"page": p, "number": num, "reason": "passes disagree", "text": d})
                continue
            if not d:
                held.append({"page": p, "number": num, "reason": "no description on the number's baseline"})
                continue
            if num in seen and seen[num] != d:
                held.append({"page": p, "number": num, "reason": "printed with two descriptions",
                             "text": d, "other": seen[num]})
                continue
            if num in seen:
                continue
            seen[num] = d
            rows.append((p, num, d))
        row_nums = {n for n, _ in sa}
        for m in ANY.finditer(doc[p - 1].get_text()):
            if m.group(0) not in row_nums:
                embedded.append({"page": p, "number": m.group(0)})
    # a number held on one page for two descriptions is held everywhere
    bad = {h["number"] for h in held if h["reason"] == "printed with two descriptions"}
    keep = [r for r in rows if r[1] not in bad]
    body = "\n".join(f"{p}|{i + 1}|{n}|{d}|0" for i, (p, n, d) in enumerate(keep))
    out = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "rows": body,
           "sections": {"0": title}, "n_rows": len(keep), "held": held, "embedded": embedded}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": not diffs, "rows": len(keep), "held": len(held),
                      "diff_pages": [d["page"] for d in diffs], "embedded": len(embedded)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

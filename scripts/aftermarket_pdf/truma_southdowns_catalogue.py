"""Two-pass reader for the Truma catalogue pages of the UK "Truma spares" compilation hosted as Southdowns /
carmall.ro "Spares Truma.pdf" (InDesign CS4, 29 pages; Michael's batch 4 "Truma - Southdowns UK Numbered Spares
Catalogue"): Truma's own "Product | Part no. | Description" pages with a "Grove No." column added on the right.

Row rule (both passes): a Truma number (NNNNN-NN or NNNNN-NNNNN, regular weight) whose left edge is in the Part no.
column (x 125-150 pt) and, on the same baseline (2.5 pt), at least one bold word in the Description column (right of the
number, left of x 385). The row's description is the whole first line of that cell (bold name + regular text on the
same baseline, e.g. "Front case, sepia brown" / "Front case, agate grey"); continuation lines are not kept.
The Grove No. column (bold 6-digit numbers at x ~ 398) is the distributor's stock number and is never read.
Pass A: pymupdf dict spans (font names). Pass B: pdfplumber words with font names. Only rows on which both passes give
the same number and description are kept; a number printed with two different descriptions is not loaded.

The "Ref | TRUMA | DESCRIPTION | GROVE No." tables (two per page on pdf pp 1, 4, 6, 7, 11, 27, 28: upper-case
descriptions, Truma numbers at x ~ 70 / ~ 320) are not read by this reader; their numbers are reported as `other_layout`.

usage: python3 -I truma_southdowns_catalogue.py <pdf> <out.json> "<section prefix>"
"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM = re.compile(r"^\d{5}-\d{2}(?:\d{3})?$")
ANY = re.compile(r"(?<![\d-])(\d{5}-\d{2}(?:\d{3})?)(?![\d-])")
COL = (125, 150)
DESC_MAX_X = 385


def norm(t):
    t = t.replace("\xa0", " ").replace(" ", " ").replace(" ", " ")
    return " ".join(t.split()).strip(" ,;")


def bold(font):
    return "Bold" in font


def _rows(items):
    """items: (x0, x1, bottom, text, font). Returns sorted [(number, description)]."""
    rows = []
    for x0, x1, y, t, f in items:
        if NUM.match(t.strip()) and COL[0] <= x0 <= COL[1] and not bold(f):
            line = sorted((v for v in items if abs(v[2] - y) < 2.5 and v[0] > x1 + 5 and v[0] < DESC_MAX_X),
                          key=lambda v: v[0])
            if not any(bold(v[4]) for v in line):
                continue
            rows.append((round(y), t.strip(), norm(" ".join(v[3] for v in line))))
    rows.sort()
    return [(n, d) for _, n, d in rows]


def pass_a(page):
    items = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    items.append((s["bbox"][0], s["bbox"][2], s["bbox"][3], s["text"], s["font"]))
    return _rows(items)


def pass_b(pl_page):
    W = pl_page.extract_words(extra_attrs=["fontname"], keep_blank_chars=False, use_text_flow=False)
    return _rows([(w["x0"], w["x1"], w["bottom"], w["text"], w["fontname"]) for w in W])


def ref_rows(words):
    """'Ref | TRUMA | DESCRIPTION | GROVE No.' tables (pdf p1). Only a number column headed TRUMA is read (tables headed
    'Part No' on the other compilation pages name no maker in the column and are not read). words: (x0, x1, bottom,
    text). Returns (rows [(number, description)], held [...])."""
    lines = []
    for w in sorted(words, key=lambda w: (w[2], w[0])):
        if lines and abs(lines[-1][0] - w[2]) <= 2.0:
            lines[-1][1].append(w)
        else:
            lines.append([w[2], [w]])
    heads = []
    for y, ln in lines:
        ln.sort(key=lambda w: w[0])
        t = [w[3].upper() for w in ln]  # pdfplumber reads this font's capital E as "e" ("DeSCRIPTION", "GROVe")
        if "TRUMA" in t and "DESCRIPTION" in t and "GROVE" in t:
            tr = ln[t.index("TRUMA")]; de = ln[t.index("DESCRIPTION")]; gr = ln[t.index("GROVE")]
            heads.append({"y": y, "nx": (tr[0] - 6, de[0] - 3), "dx": (de[0] - 3, gr[0] - 3)})
    rows, held = [], []
    for h in heads:
        last = None
        for y, ln in lines:
            if y <= h["y"] + 1:
                continue
            nums = [w for w in ln if h["nx"][0] <= w[0] < h["nx"][1] and NUM.match(w[3])]
            desc = norm(" ".join(w[3] for w in ln if h["dx"][0] <= w[0] < h["dx"][1]))
            if nums:
                if len(nums) > 1 or not desc:
                    held.append({"numbers": [w[3] for w in nums], "why": "two numbers or no description on the baseline"})
                    last = None; continue
                last = (nums[0][3], desc); rows.append(last)
            elif desc and last is not None:
                held.append({"number": last[0], "why": "description wraps onto the next line", "text": desc})
                rows.remove(last); last = None
    return rows, held


def main_ref(pdf, outp, prefix, pages):
    """Read the TRUMA-headed Ref tables on the given 1-based pages (both passes must agree)."""
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, held = [], [], []
    for pg in pages:
        a, ha = ref_rows([(w[0], w[2], w[3], w[4]) for w in d[pg - 1].get_text("words")])
        b, hb = ref_rows([(w["x0"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[pg - 1].extract_words()])
        # pdfplumber maps some capitals of this font to lower case and back ("ExHAUST", "50MBAR"), so the passes are
        # compared ignoring case and pass A's text (checked against the page image) is kept.
        fa = [(n, x.casefold()) for n, x in a]; fb = [(n, x.casefold()) for n, x in b]
        if fa != fb:
            diffs.append({"page": pg, "only_a": [x for x in a if (x[0], x[1].casefold()) not in fb][:6],
                          "only_b": [x for x in b if (x[0], x[1].casefold()) not in fa][:6]})
        keep += [(pg, n, desc) for n, desc in a if (n, desc.casefold()) in fb]
        held += [dict(x, page=pg) for x in ha]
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
           "numbers": len(seen), "sections": {"0": prefix}, "rows": "\n".join(lines), "conflicts": sorted(conflict),
           "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "rows": len(keep), "numbers": len(seen), "diffs": diffs,
                      "conflicts": sorted(conflict), "held": held}, ensure_ascii=False)[:4000])


def main(pdf, outp, prefix):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, other = [], [], []
    for i, p in enumerate(d):
        a, b = pass_a(p), pass_b(pl.pages[i])
        if a != b:
            diffs.append({"page": i + 1, "only_a": [x for x in a if x not in b][:6], "only_b": [x for x in b if x not in a][:6]})
        got = {n for n, _ in a} | {n for n, _ in b}
        for m in ANY.finditer(p.get_text()):
            if m.group(1) not in got:
                other.append({"page": i + 1, "number": m.group(1)})
        keep += [(i + 1, n, desc) for n, desc in a if (n, desc) in b]
    names = {}
    for pg, n, desc in keep:
        names.setdefault(n, set()).add(desc.casefold())
    conflict = {n for n, v in names.items() if len(v) > 1}
    lines, seen, per_page = [], set(), {}
    for pg, n, desc in keep:
        if n in conflict or n in seen or not desc:
            continue
        seen.add(n)
        per_page[pg] = per_page.get(pg, 0) + 1
        lines.append(f"{pg}|{per_page[pg]}|{n}|{desc.replace('|', '/')}|0")
    out = {"doc": sha, "pages": d.page_count, "agree": not diffs and bool(lines), "diffs": diffs, "rows_total": len(keep),
           "numbers": len(seen), "sections": {"0": prefix}, "rows": "\n".join(lines),
           "conflicts": sorted(conflict), "other_layout": other}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "rows": len(keep), "numbers": len(seen), "diffs": diffs[:4],
                      "conflicts": sorted(conflict), "other_layout": len(other)}, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[1] == "--ref":
        main_ref(sys.argv[2], sys.argv[3], sys.argv[4], [int(x) for x in sys.argv[5].split(",")])
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3])

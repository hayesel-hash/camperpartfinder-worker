"""Two-pass reader for the TriMark "Service & Replacement Parts" catalogue (Rev5): one product sheet per product family
("030-1400 Paddle Handle"), each with one or more small tables whose header line starts "Part #" and whose other columns
vary per product (Handing / Description / Finish / Key Code / Keying / Mounting Stud / Actuation / Trip Lever ...).

Layout facts (checked on the rendered pages, 30 Nov 2026):
  - header labels and cell values are CENTRED in their columns, so a word belongs to the column whose label centre is
    nearest (boundaries half-way between label centres; the table's right edge is as far right of the last centre as the
    last boundary is left of it - the product prose beside the table starts further out);
  - a row is a TriMark part number in the "Part #" column (nnnnn-nn, optional suffixes "-E", "-2001"); cell values that
    wrap onto two lines are centred VERTICALLY on their row ("Customer / Install" around 15647-04), so every other word
    of the table goes to the part-number line whose centre is nearest;
  - the table ends at the first non-part-number word in the "Part #" column ("MATERIAL:", a page number) or at a
    vertical gap > 22 pt;
  - the product name is the line above the header that starts with the product code (ddd-dddd), cut at the table edge.
Name stored: "<product line> - <label>: <value>, ..." (empty and "N/A" cells left out).
Pass A: pymupdf words.  Pass B: pdfplumber words.  The row assembly is the same; only rows both passes give identically
are kept, and a number printed with two different names is held.  Tables printed as images (pp 6-7, 9) are not read.
usage: python3 -I trimark_product_tables.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

PN = re.compile(r"^\d{5}-\d{2}(-[A-Z0-9]{1,4})*$")
CODE = re.compile(r"^\d{3}-\d{4}$")


def yc(w):
    return (w[1] + w[3]) / 2


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: (yc(w), w[0])):
        if out and abs(out[-1][0] - yc(w)) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc(w), [w]])
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in out]


def header_labels(line_words):
    groups = []
    for w in line_words:
        if groups and w[0] - groups[-1][-1][2] < 6:
            groups[-1].append(w)
        else:
            groups.append([w])
    return [(" ".join(x[4] for x in g), (g[0][0] + g[-1][2]) / 2, g[0][0], g[-1][2]) for g in groups]


def read_words(words):
    out, held = [], []
    ls = lines_of(words)
    for hi, (hy, hw) in enumerate(ls):
        starts = [i for i in range(len(hw) - 1) if hw[i][4] == "Part" and hw[i + 1][4] == "#"]
        if not starts:
            continue
        labs = header_labels(hw[starts[0]:])
        keep = [labs[0]]
        for lb in labs[1:]:
            if lb[2] - keep[-1][3] > 45:  # prose sharing the header baseline
                break
            keep.append(lb)
        labs = keep
        if len(labs) < 2:
            continue
        cents = [c for _, c, _, _ in labs]
        bounds = [(cents[i] + cents[i + 1]) / 2 for i in range(len(cents) - 1)]
        left = labs[0][2] - 12
        right = cents[-1] + (cents[-1] - bounds[-1])

        def col(w):
            c = (w[0] + w[2]) / 2
            if c < left or c > right:
                return None
            k = 0
            while k < len(bounds) and c > bounds[k]:
                k += 1
            return k

        prod = ""
        for y, lw in reversed(ls[:hi]):
            if hy - y > 40:
                break
            lw2 = [w for w in lw if left - 60 < w[0] and w[2] < right + 5]
            if lw2 and CODE.match(lw2[0][4]):
                prod = " ".join(w[4] for w in lw2)
                break
        if not prod:
            held.append((None, "no product line above the table", " ".join(w[4] for w in hw)))
            continue
        zone, pns, prev_y = [], [], hy
        for y, lw in ls[hi + 1:]:
            tw = [(col(w), w) for w in lw]
            tw = [(k, w) for k, w in tw if k is not None]
            if not tw:
                continue
            if y - prev_y > 22:
                break
            first = [w for k, w in tw if k == 0]
            if first and not PN.match(first[0][4]):
                break
            if first:
                if len(first) > 1:
                    held.append((first[0][4], "two words in the Part # cell", prod))
                pns.append((y, first[0][4]))
            zone += [(k, w) for k, w in tw if k > 0]
            prev_y = y
        if not pns:
            continue
        cells = {n: [[] for _ in labs] for _, n in pns}
        for k, w in zone:
            y = yc(w)
            near = min(pns, key=lambda p: abs(p[0] - y))
            if y < pns[0][0] - 8:  # a value line above the first row belongs to no row
                held.append((near[1], "value above the first row", w[4]))
                continue
            cells[near[1]][k].append(w)
        for _, n in pns:
            parts = []
            for lab, cell in zip([lb[0] for lb in labs][1:], cells[n][1:]):
                v = " ".join(w[4] for w in sorted(cell, key=lambda w: (round(yc(w)), w[0]))).strip()
                if v and v.upper() != "N/A":
                    parts.append(f"{lab}: {v}")
            out.append((n, prod + (" - " + ", ".join(parts) if parts else "")))
    return out, held


def pass_a(pdf):
    import pymupdf
    doc = pymupdf.open(pdf)
    return [(p.number + 1,) + read_words([(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]) for p in doc]


def pass_b(pdf):
    import pdfplumber
    out = []
    with pdfplumber.open(pdf) as doc:
        for i, p in enumerate(doc.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5)]
            out.append((i + 1,) + read_words(ws))
    return out


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    agree, diffs, held = [], [], []
    for (pg, ra, ha), (_, rb, hb) in zip(a, b):
        sa, sb = set(ra), set(rb)
        agree += [(pg,) + r for r in ra if r in sb]
        if sa != sb:
            diffs.append({"page": pg, "only_a": sorted(sa - sb), "only_b": sorted(sb - sa)})
        held += [{"page": pg, "number": h[0], "why": h[1], "text": h[2]} for h in ha]
    names = {}
    for pg, n, nm in agree:
        names.setdefault(n, set()).add(nm)
    conflicts = sorted(n for n, s in names.items() if len(s) > 1)
    lines, seen = [], set()
    for pg, n, nm in agree:
        if n in conflicts or n in seen:
            continue
        seen.add(n)
        lines.append(f"{pg}|{len(lines) + 1}|{n}|{nm.replace('|', '/')[:200]}|0")
    res = {"doc": sha, "pages": len(a), "agree": not diffs, "diffs": diffs, "held": held, "conflicts": conflicts,
           "sections": {"0": "TriMark Service & Replacement Parts (Rev5)"}, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"doc": sha[:16], "rows": len(lines), "diff_pages": len(diffs), "held": len(held),
                      "conflicts": len(conflicts)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

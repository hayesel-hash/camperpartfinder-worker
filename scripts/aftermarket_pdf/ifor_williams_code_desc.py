"""Ifor Williams trailer parts catalogue (Michael's folder: "Parts Catalogue - undated" in 20-page splits and the same
catalogue as "Trailer Parts Catalogue 2017" in 40-page splits): "<CODE> <Name.> <description...>" rows, two columns per
page. Measured geometry: code x0 ~45 (left) / ~312 (right), Univers-Bold 6.3 pt; the description starts on the code's
baseline (up to ~1 pt lower) ~36 pt right of the code (x0 ~83 / ~348); wrapped lines at the description indent. Drawing
callout numbers (5.4 pt), sidebar captions, size matrices (IWT clothing) and the INDEX pages do not have this shape.

A row: a bold 6.3 pt code-shaped word at the page half's code column (most common x0 of such words) whose line has a
description word starting 18-45 pt right of the code's x0 (26 pt on some brake pages, 36 pt on most). Its description: the words right of the code on that line, then every following line whose x0 is
within 2.5 pt of the description x0, whose top is within 4.5 pt of the previous line's bottom and which carries no row
code of its own. A code printed at the description indent ("Requires P00939 packing shim.") is description text.
Section: printed page number (bottom corner, 12 pt) + the page's top headings (>= 14 pt, y < 70).
Pass A pymupdf "dict" lines, pass B pdfplumber words (with fontname / size) grouped by baseline. Only rows both passes
give identically are returned. Held (reported, not loaded): rows with
text on the same baseline further right (table cells such as Inner / Outer cable lengths), rows whose description has
no word (tyre spec cells), descriptions with a doubled word (text drawn twice), and a code printed under two different
names.
A code printed several times under the same name keeps every printed wording ("[also printed on pdf page N as: ...]"):
the canopy pages print one door / tailgate code under several vehicle makes with different model lists. The "fi"/"fl" ligature is printed followed by a space in the text layer ("fi tted") - joined.
usage: python3 -I ifor_williams_code_desc.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^(?=.*\d)[A-Z][A-Z0-9/.-]{2,19}$")
STORABLE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$")


def norm(s):
    s = s.replace("ﬁ ", "fi").replace("ﬂ ", "fl").replace("ﬁ", "fi").replace("ﬂ", "fl")
    s = " ".join(s.split())
    # the 2017 copy maps the ligature glyph to "fi" / "fl" but keeps the space after it ("Retrofi t", "fi tted"); the
    # undated copy of the same pages has no plain "fi "/"fl " before a lower-case letter anywhere, so this is safe here
    s = re.sub(r"(fi|fl) (?=[a-z])", r"\1", s)
    return s.replace("( ", "(").replace(" )", ")").replace(" .", ".").replace(" ,", ",")


def rows_from_lines(lines_sizes):
    """lines_sizes: ([(x0, top, bottom, first_word, first_bold, first_size, text_after_first, x_second)], (lo, hi)).
    Returns [(code, description, top, table_cells)]; table_cells = text printed on the code's baseline further right in
    the same page half (Inner / Outer cable lengths, prices ...), which this reader does not attach to the row."""
    lines, (lo, hi) = lines_sizes
    rows = []
    lines = sorted(lines, key=lambda r: (r[1], r[0]))

    def is_code_line(ln):
        x0, top, bot, w1, bold1, size1, rest, x2 = ln
        return bold1 and lo <= size1 <= hi and CODE.match(w1) and x2 is not None and 18 <= x2 - x0 <= 45
    # the code column of each page half: the most common x0 of code-shaped first words (codes printed as the first
    # bold word of a description sit further right and are not rows)
    colx = {}
    for half in (False, True):
        xs = [round(ln[0]) for ln in lines if is_code_line(ln) and (ln[0] >= 297) == half]
        if xs:
            colx[half] = max(set(xs), key=xs.count)
    anchors = [i for i, ln in enumerate(lines) if is_code_line(ln) and abs(ln[0] - colx.get(ln[0] >= 297, -99)) <= 4]
    anchor_set = set(anchors)
    for i in anchors:
        x0, top, bot, code, _, _, rest, xd = lines[i]
        cells = [ln[3] + (" " + ln[6] if ln[6] else "") for ln in lines
                 if ln is not lines[i] and (ln[0] >= 297) == (x0 >= 297) and abs(ln[2] - bot) <= 1.6 and ln[0] > xd]
        parts = [rest]
        last_bot = bot
        for j in range(i + 1, len(lines)):
            lx0, ltop, lbot, lw1, lb, ls, lrest, lx2 = lines[j]
            if ltop > last_bot + 4.5:
                break
            if j in anchor_set and abs(lx0 - x0) < 4:
                break
            if abs(lx0 - xd) <= 2.5 and lo <= ls <= hi:
                parts.append((lw1 + " " + lrest).strip())
                last_bot = lbot
        desc = norm(" ".join(parts))
        rows.append((code, desc, round(top), " | ".join(cells)))
    return rows


def lines_mupdf(page):
    out = []
    words = page.get_text("words")  # x0, y0, x1, y1, text, block, line, wno
    # font info per word from rawdict spans
    spans = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][0] - 1) > 0.01:
                continue
            for s in l["spans"]:
                spans.append((pymupdf.Rect(s["bbox"]), "Bold" in s["font"], round(s["size"], 1)))

    def font_of(w):
        cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        for r, bold, size in spans:
            if r.x0 - 0.5 <= cx <= r.x1 + 0.5 and r.y0 - 0.5 <= cy <= r.y1 + 0.5:
                return bold, size
        return False, 0
    ws = [(w[0], w[1], w[2], w[3], w[4]) + font_of(w) for w in words]
    return group(ws, 6.0), (6.0, 6.7)


def group(ws, min_size):
    """ws: (x0, top, x1, bottom, text, bold, size). Words smaller than min_size (drawing callouts) are dropped. Lines =
    words in one page half (split at x 297) on one baseline (bottom within 1.6 pt), x-sorted, cut where the gap between
    neighbours is 40 pt or more (drawing labels)."""
    ws = sorted((w for w in ws if w[6] >= min_size), key=lambda w: (w[0] >= 297, w[3], w[0]))
    lines = []
    for w in ws:
        for ln in lines:
            if (ln[0][0] >= 297) == (w[0] >= 297) and abs(ln[0][3] - w[3]) <= 1.6:
                ln.append(w); break
        else:
            lines.append([w])
    cut = []
    for ln in lines:
        ln.sort(key=lambda w: w[0])
        cur = [ln[0]]
        for w in ln[1:]:
            if w[0] - cur[-1][2] >= 40:
                cut.append(cur); cur = [w]
            else:
                cur.append(w)
        cut.append(cur)
    out = []
    for ln in cut:
        first = ln[0]
        x2 = ln[1][0] if len(ln) > 1 else None
        rest = " ".join(w[4] for w in ln[1:])
        out.append((first[0], min(w[1] for w in ln), max(w[3] for w in ln), first[4], first[5], first[6], rest, x2))
    return out


def lines_plumber(pp):
    ws = pp.extract_words(x_tolerance=1.5, keep_blank_chars=False, expand_ligatures=False,
                          extra_attrs=["fontname", "size"])
    ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"], "Bold" in w["fontname"], round(w["size"], 1)) for w in ws]
    return group(ws, 6.6), (6.6, 7.4)  # pdfplumber reports these fonts ~1.11x larger (6.3 pt -> 7.0, callouts 5.4 -> 6.0)


def name_of(desc):
    """The bold product name: the description up to its first full stop, lower-cased."""
    return desc.split(". ")[0].rstrip(".").lower()


def section(page, pno):
    heads, printed = [], None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if not t:
                    continue
                if s["size"] >= 11.5 and s["bbox"][1] > 800 and t.isdigit():
                    printed = t
                elif s["size"] >= 14 and s["bbox"][1] < 70 and t not in heads and not re.match(r"^[®\W]+$", t):
                    heads.append(t)
    lab = f"printed p{printed}" if printed else f"page {pno}"
    return lab + (": " + " / ".join(norm(h) for h in heads[:3]) if heads else "")


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    rows, diffs, sections, unstorable, table_cells = [], [], {}, [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            pg = doc[pno]
            a = rows_from_lines(lines_mupdf(pg))
            b = rows_from_lines(lines_plumber(pl.pages[pno]))
            sa = {(c, d, t) for c, d, _, t in a}
            sb = {(c, d, t) for c, d, _, t in b}
            if sa != sb:
                diffs.append({"page": pno + 1, "only_a": sorted(sa - sb)[:5], "only_b": sorted(sb - sa)[:5]})
            sec_label = f"{label}: {section(pg, pno + 1)}"
            k = 0
            for c, d, top, cells in sorted(a, key=lambda r: r[2]):
                if (c, d, cells) not in sb:
                    continue
                if cells:
                    table_cells.append({"page": pno + 1, "code": c, "description": d, "cells": cells})
                    continue
                if not STORABLE.match(c):
                    unstorable.append({"page": pno + 1, "code": c, "description": d})
                    continue
                sec = next((s for s, v in sections.items() if v == sec_label), None)
                if sec is None:
                    sec = str(len(sections)); sections[sec] = sec_label
                k += 1
                rows.append([pno + 1, k, c, d, sec])
    # spec-table cells (tyre sizes: "145R10C 8PR 84N / 82N 500 4.5 65") have no header in the row: held
    # spec-table cells and one-word cells ("Black.", "Yellow." under a product shown elsewhere) are not descriptions
    spec = [r for r in rows if not re.search(r"[A-Za-z]{3}", r[3]) or len(r[3].split()) < 2]
    rows = [r for r in rows if r not in spec]
    # text drawn twice (fake bold) can repeat words in a text layer ("function function"): held
    doubled = [r for r in rows if re.search(r"\b(\w{3,}) \1\b", r[3])]
    rows = [r for r in rows if r not in doubled]
    descs = {}
    for r in rows:
        descs.setdefault(r[2], []).append(r)
    held, first = [], {}
    for n, rs in descs.items():
        names = {name_of(r[3]) for r in rs}
        if len(names) > 1:
            held.append(n)  # one code printed under two different names
            continue
        first[n] = rs[0]
    out_rows, cnt = [], {}
    for n, r in sorted(first.items(), key=lambda kv: (kv[1][0], kv[1][1])):
        rs = descs[n]
        same = sorted({x[0] for x in rs[1:] if x[3] == r[3]} - {r[0]})
        # the same code printed again (same name) with other wording or another model list: every printed wording is kept
        other = []
        for x in rs[1:]:
            if x[3] != r[3] and (x[0], x[3]) not in other:
                other.append((x[0], x[3]))
        desc = r[3]
        if same:
            desc += f" (also printed on pdf page {', '.join(map(str, same))})"
        for pg, d in other:
            desc += f" [also printed on pdf page {pg} as: {d}]"
        cnt[r[0]] = cnt.get(r[0], 0) + 1
        out_rows.append(f"{r[0]}|{cnt[r[0]]}|{r[2]}|{desc}|{r[4]}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "held_table_cells": table_cells, "held_two_names": {n: sorted({r[3] for r in descs[n]}) for n in sorted(held)}, "unstorable": unstorable,
           "held_spec_table": [[r[0], r[2], r[3]] for r in spec], "held_doubled_words": [[r[0], r[2], r[3]] for r in doubled],
           "rows_read": len(rows), "rows": "\n".join(out_rows)}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows_read": len(rows), "rows": len(out_rows),
                      "held": len(held), "spec": len(spec), "cells": len(table_cells), "unstorable": len(unstorable), "diff_pages": [d["page"] for d in diffs]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

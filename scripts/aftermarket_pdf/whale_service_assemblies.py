"""Two-pass reader for the Whale "Service Assemblies Catalogue 1999" (Whale Water Systems, Ref 180.36 V 06/99).

Layout: a 13.8 pt product heading ("Whale "V" Pump Mk.6"), "When ordering, please quote ASSEMBLY or KIT NUMBER.", then blocks
"<number at x ~70> <title at x ~114>" followed by "Containing:" and "<qty> <component>" lines (components carry no numbers).
Two-column pages are split into column segments at wide gaps; number lines in the left (x0 65-76) or right (x0 285-300)
number column are read; the number must have Whale's two-letter + four-digit shape
(AS0626, AK0618, RT1234, BP1234B) and a title on the same baseline.  Name = title + " (" + product heading + ")" where the
heading is the nearest 13.8 pt line above the number on the page (several products can share a page).  Numbers printed
elsewhere (model-identification tables "GP0650 introduced 1993", right-hand columns) are counted as unread, not loaded.
Holds: a title that continues on the next line (the next line at the title x is not "Containing:"), no heading above,
small glyphs (inch fractions drawn as superscripts) near the title, a number printed with different titles.  A number
printed with the same title under several product headings is one row naming every heading.
Pass A: pymupdf rawdict characters joined into words (span sizes); pass B: pdfplumber words with sizes; both grouped by baseline.
usage: python3 -I whale_service_assemblies.py <pdf> <out.json>
"""
import hashlib, json, re, sys

NUM = re.compile(r"^[A-Z]{2}\d{4}[A-Z]?$")
NUMX = ((65, 76), (285, 300))  # left and right number columns
GAP = 20  # a gap wider than this between two words on one baseline starts a new column segment
HEAD_SIZE = (13.0, 15.0)


def clean(s):
    return " ".join(s.replace("“", '"').replace("”", '"').split())


def group(words):
    """words [(x0, top, bottom, size, text, x1)] -> segments [(x0, bottom, max_size, [(x0, text)], words)]: words on one
    baseline (any size), split where the gap to the next word is wider than GAP (two-column pages)"""
    out = []
    for w in sorted(words, key=lambda w: (round(w[2], 1), w[0])):
        if out and abs(out[-1][0] - w[2]) < 1.5:
            out[-1][1].append(w)
        else:
            out.append([w[2], [w]])
    res = []
    for y, ws in out:
        ws = sorted(ws, key=lambda w: w[0])
        seg = [ws[0]]
        for w in ws[1:]:
            if w[0] - seg[-1][5] > GAP:
                res.append(seg); seg = []
            seg.append(w)
        res.append(seg)
    return [(sg[0][0], sg[0][2], max(w[3] for w in sg), [(w[0], w[4]) for w in sg], sg) for sg in res]


def rows_from_words(words):
    """words of one page -> rows [(number, title)], held, unread, heads"""
    lines = group(words)
    rows, held, unread = [], [], []
    heads = [(y, clean(" ".join(t for _, t in ws))) for x0, y, size, ws, _ in lines if HEAD_SIZE[0] <= size <= HEAD_SIZE[1]]
    for k, (x0, y, size, ws, raw) in enumerate(lines):
        first = ws[0][1]
        if not NUM.match(first):
            for _, t in ws:
                if NUM.match(t.rstrip(",")):
                    unread.append(t.rstrip(","))
            continue
        if not any(a <= ws[0][0] <= b for a, b in NUMX):
            unread.append(first)
            continue
        title = clean(" ".join(t for _, t in ws[1:]))
        above = [h for hy, h in heads if hy < y]
        if not title or not above:
            held.append({"number": first, "reason": "no title" if not title else "no product heading above", "text": title})
            continue
        tx, tend = ws[1][0], raw[-1][5]
        small = [w for w in words if w[3] < 7.5 and tx - 1 <= w[0] <= tend + 30 and y - 9 <= w[2] <= y + 5]
        if small or any(w[3] < 7.5 for w in raw):
            held.append({"number": first, "reason": "small glyphs (fractions / superscripts) in the title", "text": title})
            continue
        if len([1 for hy, h in heads if 0 < y - hy and abs(hy - max(hy2 for hy2, _ in heads if hy2 < y)) < 2]) > 1:
            held.append({"number": first, "reason": "two product headings side by side above", "text": title})
            continue
        nxt = sorted((l for l in lines if l[1] > y + 1 and abs(l[0] - tx) < 3), key=lambda l: l[1])
        if nxt and nxt[0][1] - y < 14 and not clean(" ".join(t for _, t in nxt[0][3])).startswith("Containing"):
            cont = clean(" ".join(t for _, t in nxt[0][3]))
            # a two-line title (29 Nov): the continuation line is directly followed (same x, < 14 pt) by "Containing:",
            # is in the title's type size, holds no number-shaped word / leading quantity and no small glyphs
            after = nxt[1] if len(nxt) > 1 else None
            if (after is not None and after[1] - nxt[0][1] < 14
                    and clean(" ".join(t for _, t in after[3])).startswith("Containing")
                    and not re.match(r"^\d", cont) and not any(NUM.match(t) for _, t in nxt[0][3])
                    and all(w[3] >= 7.5 for w in nxt[0][4]) and abs(nxt[0][2] - max(w[3] for w in raw[1:] or raw)) < 0.6):
                rows.append((first, title + " " + cont, above[-1]))
                continue
            held.append({"number": first, "reason": "title may continue on the next line", "text": title + " / " + cont})
            continue
        rows.append((first, title, above[-1]))
    return rows, held, unread


def pass_a(doc):
    out = []
    for p in doc:
        words = []
        for b in p.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    cur = []
                    for c in s["chars"]:
                        if c["c"].isspace():
                            if cur:
                                words.append(cur); cur = []
                            continue
                        cur.append((c["bbox"], c["c"], s["size"]))
                    if cur:
                        words.append(cur)
        ws = [(w[0][0][0], min(c[0][1] for c in w), max(c[0][3] for c in w), w[0][2], "".join(c[1] for c in w), w[-1][0][2])
              for w in words]
        out.append(rows_from_words(ws))
    return out


def pass_b(path):
    import pdfplumber
    out = []
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            words = pg.extract_words(x_tolerance=1.5, y_tolerance=2, extra_attrs=["size"], split_at_punctuation=False)
            out.append(rows_from_words([(w["x0"], w["top"], w["bottom"], w["size"], w["text"], w["x1"]) for w in words]))
    return out


def main(pdf, outp):
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    A, B = pass_a(doc), pass_b(pdf)
    agree, held, unread, diffs = [], [], [], []
    for i, ((ra, ha, ua), (rb, hb, ub)) in enumerate(zip(A, B)):
        sb, sa = set(rb), set(ra)
        agree += [(i + 1, n, t, h) for n, t, h in ra if (n, t, h) in sb]
        if sa != sb:
            diffs.append({"page": i + 1, "only_a": sorted(sa - sb)[:5], "only_b": sorted(sb - sa)[:5]})
            held += [{"page": i + 1, "number": r[0], "reason": "passes disagree", "text": r[1] + " (" + r[2] + ")"} for r in sorted(sa ^ sb)]
        held += [dict(h, page=i + 1) for h in ha]
        unread += ua
    titles, heads = {}, {}
    for pg, n, t, h in agree:
        titles.setdefault(n, set()).add(t)
        heads.setdefault(n, [])
        if h not in heads[n]:
            heads[n].append(h)
    lines, seen, cnt = [], set(), {}
    for pg, n, t, h in agree:
        if len(titles[n]) > 1:
            if n not in seen:
                held.append({"page": pg, "number": n, "reason": "number printed with different titles", "text": " | ".join(sorted(titles[n]))})
                seen.add(n)
            continue
        if n in seen:
            continue
        seen.add(n)
        name = f"{t} ({'; '.join(heads[n])})"
        if len(name) > 200:
            held.append({"page": pg, "number": n, "reason": "name over 200 characters with every product heading", "text": name})
            continue
        cnt[pg] = cnt.get(pg, 0) + 1
        lines.append(f"{pg}|{cnt[pg]}|{n}|{name.replace('|', '/')}|1")
    out = {"doc": sha, "pages": doc.page_count, "rows": "\n".join(lines), "n_rows": len(lines), "agree": len(agree),
           "pass_a": sum(len(a[0]) for a in A), "pass_b": sum(len(b[0]) for b in B), "held": held, "unread": sorted(set(unread)),
           "diffs": diffs}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "pass_a": out["pass_a"], "pass_b": out["pass_b"], "agree": len(agree), "rows": len(lines),
                      "held": len(held), "unread": len(out["unread"]), "diff_pages": [d["page"] for d in diffs]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

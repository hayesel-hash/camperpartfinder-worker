"""Knott / Autóflex-Knott Kft. product catalogue chapters (2017, www.autoflex.hu): ruled tables with an
"Article number" / "Article №" / "Artikel-Nr." column.

Layouts read (all from word positions; the header band is the lines from the "Article" header line down to
the first row holding an article number, plus contiguous header lines just above it):
  * one Article column at the right or left: Type | Joint size | ECE number | Article number
  * side-by-side copies of one table on a line (two Article columns): each copy is read on its own
  * matrix: one spanning "Article number" label over model columns (F160 F200 F200ET0 F250); each number
    gets its row name + the model column label(s) it is printed under.
Description = page heading (largest text below the banner) + the row's name cell (Type / Description / Spare
part name / Name) + "label: value" for the other cells (item / pcs columns dropped).

Holds (reported, never loaded): a number with no Article header above it, a number outside an Article
column, a table copy with no name column (e.g. U-bolt dimension tables named only by a heading beside the
table), a number printed with two different descriptions.

Pass A = pymupdf words + span sizes, pass B = pdfplumber words + char sizes. Only rows on which both passes
give the same number and description are kept.

usage: python3 -I knott_autoflex_tables.py <pdf> [--drop <out.json>]
"""
import json
import re
import sys
from collections import defaultdict

NUM = re.compile(r"^(?:[0-9][A-Z]{1,2}[0-9]{3,4}\.[0-9]{3}|[0-9]{6}\.[0-9]{3}|98[0-9]{6})$")
NUMLIKE = re.compile(r"^[0-9][A-Z0-9]{4,}[.C]?[0-9]*$")
ART = re.compile(r"^(Article|Artikel|Art\.)", re.I)
NAME = re.compile(r"^(Type|Description|Spare part name|Name|Designation|Bezeichnung|Typ)\b", re.I)
DROP = re.compile(r"^(Item|№|Pcs|Qty|Pos)(?=\s|$|\W)", re.I)
GLYPHS = {"": "Ø", "∅": "Ø", "Ø": "Ø", "⌀": "Ø", "–": "-", " ": " ", "‐": "-"}


def norm(s):
    for a, b in GLYPHS.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def lines_of(words, tol=2.5):
    """words: dicts x0,x1,top,bottom,text -> list of lines (sorted by y, words by x)."""
    ws = sorted(words, key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"]))
    out = []
    for w in ws:
        yc = (w["top"] + w["bottom"]) / 2
        if out and abs(out[-1]["yc"] - yc) <= tol:
            out[-1]["words"].append(w)
            n = len(out[-1]["words"])
            out[-1]["yc"] = (out[-1]["yc"] * (n - 1) + yc) / n
        else:
            out.append(dict(yc=yc, words=[w]))
    for ln in out:
        ln["words"].sort(key=lambda w: w["x0"])
        ln["top"] = min(w["top"] for w in ln["words"])
        ln["bottom"] = max(w["bottom"] for w in ln["words"])
    return out


def phrases(ws, gap=4.5):
    """join words on one line closer than gap into phrases."""
    out = []
    for w in sorted(ws, key=lambda w: w["x0"]):
        if out and w["x0"] - out[-1]["x1"] < gap:
            out[-1]["text"] += " " + w["text"]
            out[-1]["x1"] = w["x1"]
            out[-1]["words"].append(w)
        else:
            out.append(dict(text=w["text"], x0=w["x0"], x1=w["x1"], words=[w]))
    return out


def ov(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


def header_columns(band):
    """band: list of lines (top to bottom). Returns columns [{x0,x1,label,art,span}].
    An Article label with two or more short labels on the line below it that sit under no other label
    (model columns F160 F200 ...) is a spanning label: the short labels become the Article columns."""
    rows = [phrases(ln["words"]) for ln in band]
    subs_used, span_cols = set(), []
    for li, r in enumerate(rows[:-1]):
        for ph in r:
            if not ART.match(ph["text"]) or ph.get("spanning"):
                continue
            for L in rows[li + 1:]:
                others = [q for rr in rows if rr is not L for q in rr if q is not ph]
                left = max([o["x1"] for o in others if o["x1"] <= ph["x0"] + 1] or [-1e9])
                right = min([o["x0"] for o in others if o["x0"] >= ph["x1"] - 1] or [1e9])
                subs = [q for q in L if left < q["x0"] and q["x1"] < right and
                        not any(ov(o["x0"], o["x1"], q["x0"], q["x1"]) > 0 for o in others)]
                if len(subs) >= 2 and any(ov(ph["x0"], ph["x1"], q["x0"], q["x1"]) > 0 for q in subs):
                    ph["spanning"] = True
                    for q in subs:
                        subs_used.add(id(q))
                        span_cols.append(dict(x0=q["x0"], x1=q["x1"], label=norm(q["text"]), art=True, span=norm(ph["text"])))
                    break
    cols = []
    for r in rows:
        for ph in r:
            if id(ph) in subs_used or ph.get("spanning"):
                continue
            hit = [c for c in cols if ov(c["x0"], c["x1"], ph["x0"], ph["x1"]) > 0]
            if len(hit) > 1 and " " in ph["text"]:
                # a phrase under several labels ("(mm) (mm) (mm)"): split it back into words, placed one by one
                ws = ph["words"]
                for w in ws:
                    wh = [c for c in cols if ov(c["x0"], c["x1"], w["x0"], w["x1"]) > 0]
                    if len(wh) == 1:
                        wh[0]["parts"].append(dict(text=w["text"], x0=w["x0"], x1=w["x1"]))
                    else:
                        cols.append(dict(x0=w["x0"], x1=w["x1"], parts=[dict(text=w["text"], x0=w["x0"], x1=w["x1"])]))
                continue
            if hit:
                c = hit[0]
                c["parts"].append(ph)
                c["x0"], c["x1"] = min(c["x0"], ph["x0"]), max(c["x1"], ph["x1"])
            else:
                cols.append(dict(x0=ph["x0"], x1=ph["x1"], parts=[ph]))
    out = []
    for c in cols:
        label = norm(" ".join(p["text"] for p in c["parts"]))
        out.append(dict(x0=c["x0"], x1=c["x1"], label=label, art=bool(ART.match(label)), span=None))
    return sorted(out + span_cols, key=lambda c: c["x0"])


def assign(words, cols, where=None):
    """cells by column index; where (optional dict) receives the phrases placed in each column."""
    cells = defaultdict(list)
    for w in phrases(words, gap=4.0):
        xc = (w["x0"] + w["x1"]) / 2
        best, bd = None, 1e9
        texty = len(re.findall(r"[A-Za-z]", w["text"])) >= 2
        for i, c in enumerate(cols):
            if texty and DROP.match(c["label"]) and not (c["x0"] - 3 <= xc <= c["x1"] + 3):
                continue  # a left-aligned name next to an item-number column belongs to the name column
            if c["x0"] - 3 <= xc <= c["x1"] + 3:
                d = 0
            else:
                d = min(abs(xc - c["x0"]), abs(xc - c["x1"]))
            if d < bd:
                best, bd = i, d
        cells[best].append(w)
    if where is not None:
        where.update(cells)
    return {i: norm(" ".join(w["text"] for w in sorted(ws, key=lambda w: w["x0"]))) for i, ws in cells.items()}


def in_col(w, c, slack=15):
    xc = (w["x0"] + w["x1"]) / 2
    return c["x0"] - slack <= xc <= c["x1"] + slack


def _cluster(ws, gap=40):
    out = []
    for w in sorted(ws, key=lambda w: w["x0"]):
        if out and w["x0"] - out[-1][-1]["x1"] < gap:
            out[-1].append(w)
        else:
            out.append([w])
    return out


def header_rect(rects, w):
    """the filled header background behind word w: touching filled rects on the same band are merged."""
    xc, yc = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
    hit = [r for r in rects if r[0] - 1 <= xc <= r[2] + 1 and r[1] - 1 <= yc <= r[3] + 1 and 8 < r[3] - r[1] < 90]
    if not hit:
        return None
    r = min(hit, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    x0, top, x1, bottom = r
    grown = True
    while grown:
        grown = False
        for q in rects:
            if abs(q[1] - top) < 1.5 and abs(q[3] - bottom) < 1.5 and (q[0] < x0 or q[2] > x1) and \
                    q[0] <= x1 + 3 and q[2] >= x0 - 3:
                x0, x1 = min(x0, q[0]), max(x1, q[2])
                grown = True
    return x0, top, x1, bottom


def _rows(lines, k, band, x0, x1, cols, big, page, rows, holds, used, exact=False):
    def inside(ln, a, b, gap=40):
        if exact:
            return [w for w in ln["words"] if a <= (w["x0"] + w["x1"]) / 2 <= b]
        return [w for cl in _cluster(ln["words"], gap) if cl[-1]["x1"] > a and cl[0]["x0"] < b for w in cl]
    heading = heading_for(big, band[0]["top"])
    bad = None
    if len(band) > 5:
        bad = "header of %d stacked lines (labels not read reliably)" % len(band)
    elif any(re.search(r"\([^)]*\)\s*\([^)]*\)", c["label"]) or c["label"].startswith("(") for c in cols):
        bad = "merged or unit-only header labels"
    last_bottom = band[-1]["bottom"]
    while k < len(lines) and lines[k]["top"] - last_bottom < 14:
        data = inside(lines[k], x0, x1)
        if not data:
            k += 1
            continue
        if any(ART.match(w["text"]) for w in data):
            break
        if bad:
            for w in data:
                if NUM.match(w["text"]):
                    holds.append(dict(number=w["text"], page=page, reason=bad))
        else:
            rows += read_row(data, cols, heading, page, holds)
        used.update(id(w) for w in data if NUM.match(w["text"]))
        last_bottom = lines[k]["bottom"]
        k += 1
    return k


def read_page(words, big, page, rects=()):
    lines = lines_of(words)
    for ln in lines:
        ln["nums"] = [w for w in ln["words"] if NUM.match(w["text"])]
        ln["art"] = any(ART.match(w["text"]) for w in ln["words"])
    rows, holds, used = [], [], set()

    def inside(ln, a, b, gap=40):
        """words of the line's word clusters (gap < 40 pt) that overlap [a, b]"""
        return [w for cl in _cluster(ln["words"], gap) if cl[-1]["x1"] > a and cl[0]["x0"] < b for w in cl]

    for i, ln in enumerate(lines):
        done_rects = set()
        for cl in _cluster(ln["words"], 70):
            if not any(ART.match(w["text"]) for w in cl) or any(NUM.match(w["text"]) for w in cl):
                continue
            hr = header_rect(rects, next(w for w in cl if ART.match(w["text"])))
            if hr:
                if hr in done_rects:
                    continue
                done_rects.add(hr)
                band = []
                k = 0
                for k2, l2 in enumerate(lines):
                    if hr[1] - 1 <= l2["yc"] <= hr[3] + 1:
                        ws = [w for w in l2["words"] if hr[0] - 2 <= (w["x0"] + w["x1"]) / 2 <= hr[2] + 2]
                        if ws:
                            band.append(dict(l2, words=ws))
                        k = k2 + 1
                if not band or any(NUM.match(w["text"]) for l2 in band for w in l2["words"]):
                    continue
                x0, x1 = hr[0] - 4, hr[2] + 4
                cols = header_columns(band)
                if len(cols) < 2:
                    continue
                k = _rows(lines, k, band, x0, x1, cols, big, page, rows, holds, used, exact=True)
                continue
            cx0, cx1 = cl[0]["x0"] - 6, cl[-1]["x1"] + 6
            band = [dict(ln, words=cl)]
            j = i - 1
            while j >= 0 and i - j <= 2:
                ws = inside(lines[j], cx0 - 60, cx1 + 60, 70)
                if not ws or any(NUM.match(w["text"]) for w in ws) or band[0]["top"] - lines[j]["bottom"] > 6:
                    break
                band.insert(0, dict(lines[j], words=ws)); j -= 1
                cx0, cx1 = min(cx0, ws[0]["x0"]), max(cx1, ws[-1]["x1"])
            k = i + 1
            while k < len(lines) and k - i <= 4:
                ws = inside(lines[k], cx0 - 60, cx1 + 60, 70)
                if not ws:
                    k += 1
                    continue
                if any(NUM.match(w["text"]) for w in ws) or lines[k]["top"] - band[-1]["bottom"] > 6:
                    break
                band.append(dict(lines[k], words=ws)); k += 1
                cx0, cx1 = min(cx0, ws[0]["x0"]), max(cx1, ws[-1]["x1"])
            x0 = min(w["x0"] for l in band for w in l["words"]) - 4
            x1 = max(w["x1"] for l in band for w in l["words"]) + 4
            cols = header_columns(band)
            if len(cols) < 2:
                continue
            _rows(lines, k, band, x0, x1, cols, big, page, rows, holds, used)
    for ln in lines:
        for w in ln["nums"]:
            if id(w) not in used:
                holds.append(dict(number=w["text"], page=page, reason="Article label and number on one line (caption / transposed table)"
                                  if ln["art"] else "not in a table under an Article header"))
    return rows, holds


def read_row(data, cols, heading, page, holds):
    where = {}
    cells = assign(data, cols, where)
    for i, c in enumerate(cols):
        if c["art"] and NUM.match(cells.get(i, "")):
            if not all(in_col(w, c) for w in where[i]):
                cells[i] = ""
    arts = [i for i, c in enumerate(cols) if c["art"]]
    matrix = any(cols[i]["span"] for i in arts)
    out = []
    if matrix:
        names = [cells.get(i, "") for i, c in enumerate(cols) if NAME.match(c["label"])]
        name = "; ".join(n for n in names if n)
        others = ["%s: %s" % (c["label"], cells[i]) for i, c in enumerate(cols)
                  if i in cells and not c["art"] and not NAME.match(c["label"]) and not DROP.match(c["label"])]
        by = defaultdict(list)
        for i in arts:
            v = cells.get(i, "")
            if NUM.match(v):
                by[v].append(cols[i]["label"])
            elif v and NUMLIKE.match(v.replace(" ", "")):
                holds.append(dict(number=v, page=page, reason="not an article number shape (drawing / colour number)"))
        for v, models in by.items():
            if not name:
                holds.append(dict(number=v, page=page, reason="no name column"))
                continue
            desc = "; ".join(x for x in [heading, name] + others + ["%s column: %s" % (cols[arts[0]]["span"], ", ".join(models))] if x)
            out.append(dict(number=v, page=page, description=desc, section="matrix"))
    else:
        # split into table copies: copies start at an Article column when the first column is one
        if not arts:
            return out
        starts = arts if arts[0] == 0 else None
        segs = []
        if starts:
            for n, a in enumerate(arts):
                segs.append(range(a, arts[n + 1] if n + 1 < len(arts) else len(cols)))
        else:
            prev = 0
            for a in arts:
                segs.append(range(prev, a + 1))
                prev = a + 1
        for seg in segs:
            a = [i for i in seg if cols[i]["art"]][0]
            v = cells.get(a, "")
            if not NUM.match(v):
                if v and NUMLIKE.match(v.replace(" ", "")):
                    holds.append(dict(number=v, page=page, reason="not an article number shape (drawing / colour number)"))
                continue
            names = [cells[i] for i in seg if i in cells and NAME.match(cols[i]["label"])]
            if not names:
                holds.append(dict(number=v, page=page, reason="no name column"))
                continue
            others = ["%s: %s" % (cols[i]["label"], cells[i]) for i in seg
                      if i in cells and i != a and not NAME.match(cols[i]["label"]) and not DROP.match(cols[i]["label"])]
            desc = "; ".join(x for x in [heading] + names + others if x)
            out.append(dict(number=v, page=page, description=desc, section="table"))
    # numbers on the row that were not read from an Article cell
    got = {r["number"] for r in out}
    held = {h["number"] for h in holds}
    for w in data:
        if NUM.match(w["text"]) and w["text"] not in got and w["text"] not in held:
            holds.append(dict(number=w["text"], page=page, reason="number outside an Article column"))
    return out


# ---------------------------------------------------------------- passes
BANNER_Y = 55


def pass_a(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    res = []
    for p in d:
        words = [dict(x0=w[0], top=w[1], x1=w[2], bottom=w[3], text=w[4]) for w in p.get_text("words")]
        spans = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for sp in l["spans"]:
                    if sp["size"] >= 15 and sp["bbox"][1] > BANNER_Y and sp["text"].strip():
                        spans.append(dict(x0=sp["bbox"][0], x1=sp["bbox"][2], top=sp["bbox"][1], bottom=sp["bbox"][3],
                                          text=sp["text"], size=round(sp["size"])))
        big = []
        for ln in lines_of(spans, tol=3):
            big.append(dict(top=ln["top"], bottom=ln["bottom"], size=max(w["size"] for w in ln["words"]),
                            text=norm(" ".join(w["text"] for w in ln["words"]))))
        rects = []
        for dr in p.get_drawings():
            f = dr.get("fill")
            if f and not all(c > 0.9 for c in f[:3]):
                r = dr["rect"]
                rects.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
        res.append((p.number + 1, words, big, rects))
    return res


def pass_b(pdf):
    import pdfplumber
    res = []
    with pdfplumber.open(pdf) as d:
        for p in d.pages:
            words = [dict(x0=w["x0"], top=w["top"], x1=w["x1"], bottom=w["bottom"], text=w["text"])
                     for w in p.extract_words(x_tolerance=1.5, y_tolerance=2)]
            chars = [c for c in p.chars if c["size"] >= 15 and BANNER_Y < c["top"] and c["text"].strip()]
            big = []
            for ln in lines_of([dict(x0=c["x0"], x1=c["x1"], top=c["top"], bottom=c["bottom"], text=c["text"],
                                     size=round(c["size"])) for c in chars], tol=3):
                txt, prev = "", None
                for c in ln["words"]:
                    if prev is not None and c["x0"] - prev > 2.5:
                        txt += " "
                    txt += c["text"]
                    prev = c["x1"]
                big.append(dict(top=ln["top"], bottom=ln["bottom"], size=max(c["size"] for c in ln["words"]), text=norm(txt)))
            rects = []
            for r in p.rects:
                c = r.get("non_stroking_color")
                if r.get("fill") and c is not None:
                    c = c if isinstance(c, (list, tuple)) else (c,)
                    white = (len(c) == 1 and c[0] > 0.9) or (len(c) == 3 and all(x > 0.9 for x in c)) or \
                        (len(c) == 4 and all(x < 0.1 for x in c))
                    if not white:
                        rects.append((round(r["x0"], 1), round(r["top"], 1), round(r["x1"], 1), round(r["bottom"], 1)))
            res.append((p.page_number, words, big, rects))
    return res


def heading_for(big, y):
    """page title (first big line + lines right under it) and the nearest big line above the table;
    a sub-heading as large as the title replaces it (e.g. LOCKS FOR COUPLING HEADS lower on the page)."""
    big = [b for b in big if len(b["text"].replace(" ", "")) >= 2 and not re.fullmatch(r"[\d.]+", b["text"])]
    if not big:
        return ""
    title = [big[0]]
    for b in big[1:]:
        if b["top"] - title[-1]["bottom"] < 8:
            title.append(b)
        else:
            break
    above = [b for b in big[len(title):] if b["bottom"] <= y + 2]
    t = " ".join(b["text"] for b in title)
    if not above:
        return t
    sub = above[-1]
    # smaller sub-headings / picture captions ("K 7,5", "KFL 12") are not used: a caption near the
    # picture can sit above a table that also lists other types; the row's Type cell names the product
    if sub["text"].isupper() and len(re.findall(r"[A-Za-z]{2,}", sub["text"])) >= 3:
        return sub["text"]
    return t


def run(pdf):
    out = {}
    for name, fn in (("a", pass_a), ("b", pass_b)):
        rows, holds = [], []
        for page, words, big, rects in fn(pdf):
            r, h = read_page(words, big, page, rects)
            rows += r
            holds += h
        out[name] = (rows, holds)
    return out


def compare(out):
    A, HA = out["a"]
    B, HB = out["b"]
    ka = defaultdict(list)
    kb = defaultdict(list)
    for r in A:
        ka[(r["number"], r["page"])].append(r["description"])
    for r in B:
        kb[(r["number"], r["page"])].append(r["description"])
    agree, differ = [], []
    for k in sorted(set(ka) | set(kb)):
        a, b = sorted(set(ka.get(k, []))), sorted(set(kb.get(k, [])))
        if a and a == b:
            for d in a:
                sec = next(r["section"] for r in A if (r["number"], r["page"]) == k and r["description"] == d)
                agree.append(dict(number=k[0], page=k[1], description=d, section=sec))
        else:
            differ.append(dict(number=k[0], page=k[1], a=a, b=b))
    by = defaultdict(set)
    for r in agree:
        by[r["number"]].add(r["description"])
    two = [dict(number=n, reason="printed with two descriptions", descriptions=sorted(d)) for n, d in by.items() if len(d) > 1]
    same = defaultdict(set)
    for r in agree:
        if r["number"] not in by or len(by[r["number"]]) == 1:
            same[r["description"]].add(r["number"])
    for d, ns in same.items():
        if len(ns) > 1:
            for n in sorted(ns):
                two.append(dict(number=n, reason="two article numbers printed with the same description", descriptions=[d]))
    tn = {t["number"] for t in two}
    rows, seen = [], set()
    for r in agree:
        if r["number"] in tn or r["number"] in seen:
            continue
        seen.add(r["number"])
        rows.append(r)
    holds = sorted({(h["number"], h["page"], h["reason"]) for h in HA + HB})
    return rows, differ, two, holds


def drop_json(pdf, outp):
    import hashlib
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    out = run(pdf)
    rows, differ, two, holds = compare(out)
    lines = []
    for k, r in enumerate(sorted(rows, key=lambda r: r["page"]), 1):
        d = r["description"].replace("|", "/")
        if len(d) > 200:
            d = d[:200].rsplit(" ", 1)[0].rstrip(";,: ")
        lines.append(f'{r["page"]}|{k}|{r["number"]}|{d}|{r["section"]}')
    rn = {r["number"] for r in rows}
    held = [dict(number=h[0], page=h[1], reason=h[2]) for h in holds if h[0] not in rn] + two + \
        [dict(number=x["number"], page=x["page"], reason="passes differ", a=x["a"], b=x["b"]) for x in differ]
    res = {"file": pdf, "doc": sha, "pages": pymupdf.open(pdf).page_count,
           "sections": {"table": "catalogue table row with an Article number column (page heading + name cell + labelled cells)",
                        "matrix": "spare-parts matrix row: name + the model column(s) the article number is printed under"},
           "rows": "\n".join(lines), "n_rows": len(lines), "pass_a": len(out["a"][0]), "pass_b": len(out["b"][0]),
           "agree": bool(lines), "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "a": len(out["a"][0]), "b": len(out["b"][0]), "rows": len(lines),
                      "held": len(held), "differ": len(differ)}))


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[2] == "--drop":
        drop_json(sys.argv[1], sys.argv[3])
    else:
        rows, differ, two, holds = compare(run(sys.argv[1]))
        json.dump(dict(rows=rows, differ=differ, two=two, holds=holds), sys.stdout, ensure_ascii=False, indent=1)

"""Hofstad (Norwegian distributor, hjul1.no) light-trailer catalogues 2023 / 2024: rows whose designation names the maker.

Layout: per page a category title (y < 60) and tables headed "Betegnelse | ... | Pos | Artikkel-Nr." (or "Type | ... |
Artikkel-Nr."). In most rows the designation starts with the maker ("Knott bremseskosett 200x50 | 10 | 47276",
"AL-KO kulekobling | ... | 1730218"); the article number is then the maker's own number as printed. Rows whose
designation does not start with a maker are Hofstad's own numbers and are never read. Tables whose first column is
not a designation ("Passer til", "Til", "Sett bestående av" = fitment / kit content) are skipped entirely.

Rows = article-number words in the Artikkel column (>= 3 digits, no spaces); a row's designation = first-column words
inside the band between the midpoints to the neighbouring numbers (multi-line designations are vertically centred
against the number); per line only the run of words that starts at the designation margin and has no gap over 18 pt
(column values such as "Ø 40/30 mm" or a capacity are never part of the designation). A table ends at the next header or at a gap of more than 45 pt between number lines.

Pass A = pymupdf words, pass B = pdfplumber words; a row is kept only when both give the same maker, number and
designation (compared without spaces). Maker tokens with "/" (BPW/Knott, Knott/Avonride) are held, never split.

usage: python3 -I hofstad_maker_rows.py <pdf> <out.json>
"""
import json
import re
import sys
from collections import defaultdict

MAKERS = {"knott": "Knott", "al-ko": "AL-KO", "alko": "AL-KO", "bpw": "BPW", "wap": "WAP", "peitz": "Peitz",
          "winterhoff": "Winterhoff", "aspöck": "Aspöck", "aspock": "Aspöck", "jokon": "Jokon"}
ART = re.compile(r"^Artikkel[-.]?Nr\.?$")
NUM = re.compile(r"^(?=(?:.*\d){3})[A-Z0-9][A-Za-z0-9./-]{2,}$")
FIRST_OK = {"Betegnelse", "Type"}


def lines_of(words, tol=2.0):
    """words: (x0, top, x1, bottom, text). Group by baseline (bottom) within tol."""
    out = []
    for w in sorted(words, key=lambda w: (w[3], w[0])):
        if out and abs(out[-1][0] - w[3]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[3], [w]])
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in out]


def maker_of(desc):
    first = desc.split(" ", 1)[0]
    if "/" in first:
        return None, "maker token with '/': " + first
    m = MAKERS.get(first.lower().rstrip(","))
    if not m:
        return None, None
    others = {MAKERS[t] for t in re.findall(r"[a-zöA-ZÖ-]+", desc[len(first):].lower()) if t in MAKERS} - {m}
    if others:
        return None, "designation names another maker too: " + ", ".join(sorted(others))
    return m, None


def read_page(words, page_no):
    words = [w for w in words if w[4].strip()]
    lines = lines_of(words)
    top = [" ".join(w[4] for w in ws) for y, ws in lines if y < 60 and ws[0][0] < 60]
    title = " ".join(t for t in top if not re.fullmatch(r"\d+", t) and "Lett katalog" not in t).strip()
    headers = []
    for y, ws in lines:
        arts = [w for w in ws if ART.match(w[4])]
        if not arts:
            continue
        art = arts[0]
        band = [w for w in words if y - 22 <= w[3] <= y + 14 and w[0] < art[0] - 5]
        if not band:
            continue
        first = min(band, key=lambda w: (w[0], w[3]))
        xs = sorted({round(w[0]) for w in band if w[0] > first[0] + 25})
        col_end = xs[0] - 3 if xs else art[0] - 30
        headers.append({"y": y, "art_x": art[0], "first": first[4], "col_end": col_end, "x0": first[0] - 4})
    rows, holds = [], []
    for i, h in enumerate(headers):
        y_end = headers[i + 1]["y"] - 20 if i + 1 < len(headers) else 805
        nums = [w for w in words if h["y"] + 4 < w[3] < y_end and h["art_x"] - 20 <= w[0] <= h["art_x"] + 60
                and NUM.match(w[4])]
        nums.sort(key=lambda w: w[3])
        kept = []
        for w in nums:
            if kept and w[3] - kept[-1][3] > 45:
                break
            kept.append(w)
        if h["first"] not in FIRST_OK:
            continue
        for j, w in enumerate(kept):
            lo = h["y"] + 4 if j == 0 else (kept[j - 1][3] + w[3]) / 2
            hi = w[3] + 12 if j == len(kept) - 1 else (w[3] + kept[j + 1][3]) / 2
            dw = [x for x in words if lo < x[3] <= hi and h["x0"] <= x[0] < h["col_end"]]
            parts = []
            for _, lw in lines_of(dw, tol=3.0):
                if lw[0][0] > h["x0"] + 30:
                    continue  # a line that does not start at the designation margin is another column's value
                run = [lw[0]]
                for x in lw[1:]:
                    if x[0] - run[-1][2] > 18:
                        break  # gap -> next column
                    run.append(x)
                parts.append(" ".join(x[4] for x in run))
            desc = " ".join(parts).strip()
            if not desc:
                continue
            maker, why = maker_of(desc)
            if why:
                holds.append({"page": page_no, "number": w[4], "desc": desc, "why": why})
            if maker:
                rows.append({"page": page_no, "number": w[4], "maker": maker, "desc": desc, "title": title,
                             "header": h["first"]})
    return rows, holds


def pass_a(path):
    import pymupdf
    d = pymupdf.open(path)
    out, holds = [], []
    for i, p in enumerate(d):
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        r, h = read_page(ws, i + 1)
        out += r; holds += h
    return out, holds


def pass_b(path):
    import pdfplumber
    out, holds = [], []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5)]
            r, h = read_page(ws, i + 1)
            out += r; holds += h
    return out, holds


def key(r):
    return (r["page"], r["number"])


def main(pdf, out):
    a, ha = pass_a(pdf)
    b, hb = pass_b(pdf)
    A = defaultdict(list); B = defaultdict(list)
    for r in a: A[key(r)].append(r)
    for r in b: B[key(r)].append(r)
    agreed, disagree = [], []
    for k in sorted(set(A) | set(B)):
        ra, rb = A.get(k, []), B.get(k, [])
        if len(ra) == 1 and len(rb) == 1 and ra[0]["maker"] == rb[0]["maker"] and \
                ra[0]["desc"].replace(" ", "") == rb[0]["desc"].replace(" ", ""):
            agreed.append(ra[0])
        else:
            disagree.append({"key": k, "a": ra, "b": rb})
    json.dump({"agreed": agreed, "disagree": disagree, "holds": ha}, open(out, "w"), ensure_ascii=False, indent=1)
    by = defaultdict(int)
    for r in agreed: by[r["maker"]] += 1
    print(json.dumps({"agreed": len(agreed), "disagree": len(disagree), "slash_holds": len(ha), "by_maker": by},
                     ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""REMIS Mobil product catalogues (2024/2025 English, 2026-2027 German): tables with a dark header band
(white header text) over light rows, including the cab-blind application matrices
(Built / model rows x Front / sensor-package / side-window columns) and the size tables
(Frame exterior dimensions | Item number (Colour 1) | Item number (Colour 2)).

Every REMIS item number (8 digits, "10nnnnnn") printed in a table body gets a description built only from
what is printed around it:
  section heading (large text just above the header band) + the row's label cells (text left of the
  number on the same row) + the column path (parent header label / column header label).
The column header label is the lowest white label in the band whose extent contains the number's centre
(and whose centre is within 8 pt of it: a number in a wide merged cell is held); its parent is found by
splitting the column labels under the upper header row into contiguous groups, one per parent label,
so that each group's centre matches its parent label's centre (spanning labels are centred over their
columns).
A number printed in several rows under the same heading and column (e.g. one side-window blind for
three model years) gets all its row labels; a number printed under two different headings or columns is
held. Application rows are kept as the printed context of the item (fitment context only, never
interchangeability).

Pass A = pymupdf rawdict characters + drawings (dark filled header bands); pass B = pdfplumber words with
non_stroking_color + rects / curves. Only numbers on which both passes give the same description are kept.

usage: python3 -I remis_matrix.py <pdf> [--drop <out.json>]
"""
import json
import re
import sys
from collections import defaultdict

NUM = re.compile(r"^10[0-9]{6}$")
FOOT = re.compile(r"^\*+$")
DASH = {"-", "–", "—"}


def norm(s):
    s = s.replace(" ", " ").replace("–", "-").replace("‑", "-")
    return re.sub(r"\s+", " ", s).strip()


def lines_of(words, tol=2.0):
    ws = sorted(words, key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"]))
    out = []
    for w in ws:
        yc = (w["top"] + w["bottom"]) / 2
        if out and abs(out[-1]["yc"] - yc) <= tol:
            out[-1]["words"].append(w)
        else:
            out.append(dict(yc=yc, words=[w]))
    for ln in out:
        ln["words"].sort(key=lambda w: w["x0"])
        ln["top"] = min(w["top"] for w in ln["words"])
        ln["bottom"] = max(w["bottom"] for w in ln["words"])
        ln["x0"] = ln["words"][0]["x0"]
        ln["x1"] = max(w["x1"] for w in ln["words"])
    return out


def fragments(words, gap=5.0):
    """header words -> phrase fragments (same line, small gaps)."""
    out = []
    for ln in lines_of(words):
        cur = None
        for w in ln["words"]:
            if cur and w["x0"] - cur["x1"] <= gap:
                cur["text"] += " " + w["text"]
                cur["x1"] = max(cur["x1"], w["x1"])
                cur["top"] = min(cur["top"], w["top"])
                cur["bottom"] = max(cur["bottom"], w["bottom"])
                cur["size"] = max(cur["size"], w.get("size", 0))
            else:
                cur = dict(text=w["text"], x0=w["x0"], x1=w["x1"], top=w["top"], bottom=w["bottom"],
                           size=w.get("size", 0))
                out.append(cur)
    return out


def labels_of(frags):
    """stack fragments vertically into labels (centres within 12 pt, vertical gap < 4 pt). A fragment in a
    different type size is stacked only if no other fragment on its line reaches under the label above
    (a spanning parent label over several sub-labels is not stacked)."""
    frags = sorted(frags, key=lambda f: (f["top"], f["x0"]))
    labels = []
    for f in frags:
        cx = (f["x0"] + f["x1"]) / 2
        best = None
        sib = [g for g in frags if g is not f and abs((g["top"] + g["bottom"]) / 2 - (f["top"] + f["bottom"]) / 2) <= 2]
        for L in labels:
            lcx = (L["x0"] + L["x1"]) / 2
            if abs(lcx - cx) <= 12 and -4 <= f["top"] - L["bottom"] <= 4 and f["top"] > L["top"] + 2:
                if abs(L["size"] - f["size"]) > 0.3 and any(g["x1"] >= L["x0"] - 5 and g["x0"] <= L["x1"] + 5 for g in sib):
                    continue
                best = L
        if best:
            best["text"] += " " + f["text"]
            best["x0"] = min(best["x0"], f["x0"])
            best["x1"] = max(best["x1"], f["x1"])
            best["bottom"] = max(best["bottom"], f["bottom"])
        else:
            labels.append(dict(f))
    for L in labels:
        L["text"] = norm(L["text"])
        L["cx"] = (L["x0"] + L["x1"]) / 2
    return labels


def assign_parents(labels, band, unassigned=20.0):
    """return {id(column label): parent label or None}, or None when the header cannot be grouped.
    Parent labels = the upper header row (vertical centre more than 4 pt above the band's middle).
    Every other label that starts below the top of the parent row is a column candidate; the candidates
    (in x order) are split into contiguous groups, one per parent, so that each group's centre matches
    its parent's centre (spanning labels are centred over their columns); a candidate may stay without a
    parent at a fixed cost (full-height labels such as "Built" / "Product")."""
    mid = (band[1] + band[3]) / 2
    yc = lambda L: (L["top"] + L["bottom"]) / 2
    upper = [L for L in labels if yc(L) < mid - 4]
    ptop = min((P["top"] for P in upper), default=None)
    lower = [L for L in labels if L not in upper and ptop is not None and L["top"] >= ptop + 3]
    parents = sorted(upper, key=lambda P: P["cx"]) if lower else []
    res = {id(L): None for L in labels if L not in parents}
    if not parents:
        return res
    under = sorted(lower, key=lambda L: L["cx"])
    n, m = len(under), len(parents)
    INF = float("inf")
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    bk = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] == INF:
                continue
            if i < n and dp[i][j] + unassigned < dp[i + 1][j]:
                dp[i + 1][j] = dp[i][j] + unassigned
                bk[i + 1][j] = ("u", i)
            if j < m:
                P = parents[j]
                for k in range(i + 1, n + 1):
                    gx0, gx1 = under[i]["x0"], under[k - 1]["x1"]
                    if not gx0 - 10 <= P["cx"] <= gx1 + 10:
                        continue
                    c = dp[i][j] + abs((gx0 + gx1) / 2 - P["cx"])
                    if c < dp[k][j + 1]:
                        dp[k][j + 1] = c
                        bk[k][j + 1] = ("g", i)
    if dp[n][m] == INF:
        return None
    i, j = n, m
    while i > 0 or j > 0:
        kind, k = bk[i][j]
        if kind == "u":
            i = k
        else:
            for t in range(k, i):
                res[id(under[t])] = parents[j - 1]
            i, j = k, j - 1
    return res


def read_page(words, bands, page, cells=()):
    """words: x0,x1,top,bottom,text,white,size ; bands: list of (x0,top,x1,bottom) dark header rectangles;
    cells: light filled rectangles (row / cell backgrounds) used for the row's vertical extent."""
    rows, holds = [], []
    hdr = defaultdict(list)
    body = []
    for w in words:
        if w["white"]:
            cx, cy = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
            for bi, b in enumerate(bands):
                if b[0] - 1 <= cx <= b[2] + 1 and b[1] - 1 <= cy <= b[3] + 1:
                    hdr[bi].append(w)
                    break
        else:
            body.append(w)
    blabels = {}
    for bi, ws in hdr.items():
        labs = labels_of(fragments(ws))
        par = assign_parents(labs, bands[bi])
        blabels[bi] = (labs, par)
    big = [ln for ln in lines_of([w for w in body if w["size"] >= 12.5])]
    for w in body:
        if not NUM.match(w["text"]):
            continue
        cx, cy = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
        cand = [(bi, b) for bi, b in enumerate(bands) if b[0] - 1 <= cx <= b[2] + 1 and b[3] <= w["top"] + 1
                and bi in blabels]
        if not cand:
            holds.append(dict(number=w["text"], page=page, reason="not under a table header band"))
            continue
        bi, b = max(cand, key=lambda t: t[1][3])
        labs, par = blabels[bi]
        if par is None:
            holds.append(dict(number=w["text"], page=page, reason="header labels could not be grouped"))
            continue
        over = [L for L in labs if L["x0"] - 8 <= cx <= L["x1"] + 8 and id(L) in par]
        if not over:
            holds.append(dict(number=w["text"], page=page, reason="no column header above the number"))
            continue
        col = max(over, key=lambda L: L["bottom"])
        if abs(col["cx"] - cx) > 8:
            holds.append(dict(number=w["text"], page=page, reason="number not centred under a column header (merged cell)"))
            continue
        path = [col["text"]]
        if par.get(id(col)):
            path.insert(0, par[id(col)]["text"])
        # row extent: the smallest light cell / row rectangle holding the number, else +-10 pt
        inside = [c for c in cells if c[0] - 0.5 <= cx <= c[2] + 0.5 and c[1] - 0.5 <= cy <= c[3] + 0.5
                  and c[3] - c[1] < 80]
        if inside:
            c = min(inside, key=lambda c: (c[2] - c[0]) * (c[3] - c[1]))
            ry0, ry1 = c[1] - 0.5, c[3] + 0.5
        else:
            ry0, ry1 = cy - 10, cy + 10
        # row labels: dark text left of the number on the same row, inside the band's width,
        # grouped by the header label of the column they sit under ("label: value")
        rl = [v for v in body if v is not w and ry0 <= (v["top"] + v["bottom"]) / 2 <= ry1
              and v["x1"] <= w["x0"] - 2 and v["x0"] >= b[0] - 5 and v["top"] > b[3]
              and not NUM.match(v["text"]) and not FOOT.match(v["text"])]
        groups = {}
        for fr in fragments(rl):
            if fr["text"] in DASH:
                continue
            vx = (fr["x0"] + fr["x1"]) / 2
            ov = [L for L in labs if L["x0"] - 8 <= vx <= L["x1"] + 8 or fr["x0"] <= L["cx"] <= fr["x1"]]
            key = max(ov, key=lambda L: (L["bottom"], -abs(L["cx"] - vx)))["text"] if ov else ""
            g = groups.setdefault(key, dict(x=fr["x0"], parts=[]))
            g["x"] = min(g["x"], fr["x0"])
            g["parts"].append(fr["text"])
        rlab = "; ".join((k + ": " if k else "") + " ".join(g["parts"])
                         for k, g in sorted(groups.items(), key=lambda t: t[1]["x"]))
        # heading: big lines above the band, closest group (gap <= 30 pt), within 70 pt
        near = [ln for ln in big if ln["bottom"] <= b[1] + 1 and b[1] - ln["bottom"] <= 70]
        hs = [ln for ln in near if b[0] - 30 <= ln["x0"] <= b[2] - 20] or [ln for ln in near if ln["x0"] < b[0] - 30]
        hs.sort(key=lambda ln: -ln["bottom"])
        grp = []
        for ln in hs:
            if not grp and b[1] - ln["bottom"] > 70:
                break
            if grp and grp[-1]["top"] - ln["bottom"] > 30:
                break
            grp.append(ln)
        head = norm(" ".join(" ".join(x["text"] for x in ln["words"]) for ln in reversed(grp)))
        if not head:
            holds.append(dict(number=w["text"], page=page, reason="no section heading above the table"))
            continue
        rows.append(dict(number=w["text"], page=page, head=head, path=norm(" / ".join(path)), row=norm(rlab)))
    return rows, holds


def dark(c):
    if c is None:
        return False
    if isinstance(c, (int, float)):
        c = (c,)
    c = tuple(c)
    if len(c) == 1:
        return c[0] < 0.5
    if len(c) == 3:
        return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] < 0.5
    if len(c) == 4:
        return (1 - c[3]) * (1 - max(c[:3])) < 0.5
    return False


def white(c):
    if c is None:
        return False
    if isinstance(c, (int, float)):
        c = (c,)
    c = tuple(c)
    if len(c) == 1:
        return c[0] > 0.95
    if len(c) == 3:
        return min(c) > 0.95
    if len(c) == 4:
        return max(c) < 0.05
    return False


def pages_a(pdf):
    import pymupdf
    doc = pymupdf.open(pdf)
    for pno, p in enumerate(doc, 1):
        words = []
        for b in p.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    col = s["color"]
                    wt = col == 0xFFFFFF
                    cur = None
                    for ch in s["chars"]:
                        c = ch["c"]
                        x0, y0, x1, y1 = ch["bbox"]
                        if c.isspace():
                            cur = None
                            continue
                        if cur is None:
                            cur = dict(text="", x0=x0, x1=x1, top=s["bbox"][1], bottom=s["bbox"][3],
                                       white=wt, size=s["size"])
                            words.append(cur)
                        cur["text"] += c
                        cur["x1"] = x1
        seen, uniq = set(), []
        for w in words:
            w["text"] = norm(w["text"])
            k = (w["text"], round(w["x0"]), round(w["top"]))
            if w["text"] and k not in seen:
                seen.add(k)
                uniq.append(w)
        words = uniq
        bands, cells = [], []
        for d in p.get_drawings():
            f = d.get("fill")
            r = d["rect"]
            if f is None:
                continue
            if dark(f):
                if r.width > 60 and 8 < r.height < 120:
                    bands.append((r.x0, r.y0, r.x1, r.y1))
                continue
            res = [it[1] for it in d["items"] if it[0] == "re"]
            for q in (res or [r]):
                if q.width > 10 and q.height > 8:
                    cells.append((q.x0, q.y0, q.x1, q.y1))
        yield pno, words, bands, cells


def pages_b(pdf):
    import pdfplumber
    with pdfplumber.open(pdf) as doc:
        for pno, p in enumerate(doc.pages, 1):
            p = p.dedupe_chars()
            ws = p.extract_words(extra_attrs=["non_stroking_color", "size"], use_text_flow=False, keep_blank_chars=False)
            words = [dict(text=norm(w["text"]), x0=w["x0"], x1=w["x1"], top=w["top"], bottom=w["bottom"],
                          white=white(w["non_stroking_color"]), size=w["size"]) for w in ws]
            bands, cells = [], []
            for o in list(p.rects) + list(p.curves):
                if not o.get("fill"):
                    continue
                wdt, hgt = o["x1"] - o["x0"], o["bottom"] - o["top"]
                if dark(o.get("non_stroking_color")):
                    if wdt > 60 and 8 < hgt < 120:
                        bands.append((o["x0"], o["top"], o["x1"], o["bottom"]))
                elif wdt > 10 and hgt > 8:
                    cells.append((o["x0"], o["top"], o["x1"], o["bottom"]))
            yield pno, words, bands, cells


def run(pdf):
    out = {}
    for name, fn in (("a", pages_a), ("b", pages_b)):
        rows, holds = [], []
        for pno, words, bands, cells in fn(pdf):
            r, h = read_page(words, bands, pno, cells)
            rows += r
            holds += h
        out[name] = (rows, holds)
    return out


def describe(rs):
    """occurrences of one number -> (description, None) or (None, hold reason)."""
    first = min(rs, key=lambda r: r["page"])
    rs = [r for r in rs if r["page"] == first["page"] and r["head"] == first["head"]]
    keys = {(r["head"], r["path"]) for r in rs}
    if len(keys) > 1:
        return None, "printed under two different headings / columns: " + " | ".join(sorted(f"{h} / {p}" for h, p in keys))
    (head, path), = keys
    rws = []
    for r in sorted(rs, key=lambda r: (r["page"], r["row"])):
        if r["row"] and r["row"] not in rws:
            rws.append(r["row"])
    d = f"{head}: {path}"
    if rws:
        d += " - " + "; ".join(rws)
    return d, None


def compare(out):
    res = {}
    for k in ("a", "b"):
        by = defaultdict(list)
        for r in out[k][0]:
            by[r["number"]].append(r)
        res[k] = {n: (describe(rs), sorted({r["page"] for r in rs})) for n, rs in by.items()}
    rows, differ, two = [], [], []
    for n in sorted(set(res["a"]) | set(res["b"])):
        a, b = res["a"].get(n), res["b"].get(n)
        if a and b and a == b:
            (d, why), pages = a
            if d:
                rows.append(dict(number=n, page=pages[0], pages=pages, description=d))
            else:
                two.append(dict(number=n, page=pages[0], reason=why))
        else:
            differ.append(dict(number=n, a=a, b=b))
    same = defaultdict(list)
    for r in rows:
        same[r["description"]].append(r["number"])
    dup = {n for d, ns in same.items() if len(ns) > 1 for n in ns}
    for r in [r for r in rows if r["number"] in dup]:
        two.append(dict(number=r["number"], page=r["page"],
                        reason="two item numbers printed with the same description: " + r["description"]))
    rows = [r for r in rows if r["number"] not in dup]
    held_nums = {r["number"] for r in rows} | {t["number"] for t in two}
    holds = sorted({(h["number"], h["page"], h["reason"]) for h in out["a"][1] + out["b"][1]
                    if h["number"] not in held_nums})
    return rows, differ, two, holds


def drop_json(pdf, outp):
    import hashlib
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    out = run(pdf)
    rows, differ, two, holds = compare(out)
    lines = []
    for k, r in enumerate(sorted(rows, key=lambda r: (r["page"], r["number"])), 1):
        d = r["description"].replace("|", "/")
        if len(d) > 200:
            d = d[:200].rsplit(" ", 1)[0].rstrip(";,: -")
        sec = "matrix" if " / " in d.split(":", 1)[1].split(" - ", 1)[0] else "table"
        lines.append(f'{r["page"]}|{k}|{r["number"]}|{d}|{sec}')
    held = [dict(number=h[0], page=h[1], reason=h[2]) for h in holds] + two + \
        [dict(number=x["number"], reason="passes differ", a=str(x["a"]), b=str(x["b"])) for x in differ]
    res = {"file": pdf, "doc": sha, "pages": pymupdf.open(pdf).page_count,
           "sections": {"matrix": "REMIS table cell under a two-level header (heading: parent / column - row labels)",
                        "table": "REMIS table cell under a one-level header (heading: column - row labels)"},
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

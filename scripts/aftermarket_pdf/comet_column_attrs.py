"""COMET-Pumpen tap catalogues: spec tables whose columns are headed by article numbers.

Layout (COMET "Armaturen" catalogues, e.g. katalog_messing_2019.indd): a left heading block
("Einhebelmischer" / "single lever mixer" / model), then a ruled table. The article numbers sit in
the row just above the top rule, one per data column. Each table row has a German label (left
column) and an English label (grey, second column); every cell is bounded by drawn rule segments.
A row whose cells are article numbers ("mit Schalter / with microswitch", "für Kolbenschalter /
for microswitch") gives the switch variant of the column's product; rows below it belong to the
variant only. A "Variante / other versions" row ends the table (its numbers are held).

Each number's description = heading (DE / EN) + the column's Bezeichnung cell + every labelled
row's cell ("<DE label> / <EN label>: <cell>"); unlabelled rows give their cell text only. Cells
that run across several columns (shared "Anschluss" text) are left out. A switch variant keeps
only the identity rows above the switch row (Bezeichnung, bold-labelled rows, Farbe) + the switch
label + the rows printed below it.

Holds: a column that is not closed by rule segments at every row boundary (a tall cell running over
several rows, e.g. the 3015.05.22 Kolbenschalter column), a cell whose text crosses a rule, a
table whose first row is not "Bezeichnung", numbers in a "Variante" row, a number printed with two
different descriptions in one document.

Pass A: pymupdf spans + drawings. Pass B: pdfplumber words (font from chars) + line / rect objects.
Only numbers on which both passes agree are kept.

usage: python3 -I comet_column_attrs.py <pdf> [pages e.g. 2-7] > out.json
       python3 -I comet_column_attrs.py <pdf> --drop <out.json> [pages]   (drop layout for to_drop_json.py)
"""
import json
import re
import sys
from collections import defaultdict

NUM = re.compile(r"^[A-Z]?\d{1,4}\.\d{2,4}\.\d{2}$")
LABEL_X_MAX = 150.0   # label columns end here; data columns start at the first segment boundary >= this


def _norm(s):
    s = re.sub(r"\s+", " ", s.replace("­", "").replace("ﬂ", "fl").replace("ﬁ", "fi")).strip()
    s = re.sub(r" +([)\]])", r"\1", s)   # extraction spacing only ("tilted )" -> "tilted)")
    # 2024 catalogue text layer: fi / fl ligatures come out as "fi " / "fl " ("Nylonfl exschläuche", "Auslaufl änge")
    return re.sub(r"(fi|fl) (?=[a-zäöüß])", r"\1", s)


def _join(parts):
    """Join wrapped lines; a line ending in '-' is joined without a space (hyphen kept as printed)."""
    out = ""
    for p in parts:
        if not p:
            continue
        out = (out + p) if out.endswith("-") else (out + " " + p if out else p)
    return out


# ---------------------------------------------------------------- pass A (pymupdf)
def lines_a(page):
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                # a space glyph with no advance (InDesign "Untertisch anschluss") is not a printed space
                ch = sp["chars"]
                sp["text"] = "".join(c["c"] for k, c in enumerate(ch)
                                     if not (c["c"] == " " and k + 1 < len(ch) and ch[k + 1]["bbox"][0] - c["bbox"][0] < 0.3))
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            # split a pymupdf line into runs separated by > 6 pt horizontal gaps
            run = [spans[0]]
            for s in spans[1:]:
                if s["bbox"][0] - run[-1]["bbox"][2] > 6:
                    out.append(_mk(run)); run = [s]
                else:
                    run.append(s)
            out.append(_mk(run))
    return out


def _mk(run):
    x0 = min(s["bbox"][0] for s in run); x1 = max(s["bbox"][2] for s in run)
    y0 = min(s["bbox"][1] for s in run); y1 = max(s["bbox"][3] for s in run)
    text = _norm("".join(s["text"] for s in run))
    bold = all("Bold" in s["font"] for s in run)
    size = max(s["size"] for s in run)
    color = run[0]["color"]
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, text=text, bold=bold, size=size, color=color, grey=color == 0x6D6E71)


def rules_a(page):
    segs = []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.6 and abs(a.x - b.x) > 15:
                    segs.append((round((a.y + b.y) / 2, 1), min(a.x, b.x), max(a.x, b.x)))
            elif it[0] == "re":
                r = it[1]
                if r.height < 1.6 and r.width > 15:
                    segs.append((round((r.y0 + r.y1) / 2, 1), r.x0, r.x1))
    return segs


# ---------------------------------------------------------------- pass B (pdfplumber)
def lines_b(page):
    words = page.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], keep_blank_chars=False,
                               use_text_flow=False, x_tolerance=1.5)
    rows = defaultdict(list)
    for w in words:
        rows[round(w["top"] * 2) / 2].append(w)
    # merge baselines within 1 pt
    keys = sorted(rows)
    merged = []
    for k in keys:
        if merged and k - merged[-1][0] <= 1.0:
            merged[-1][1].extend(rows[k])
        else:
            merged.append([k, list(rows[k])])
    out = []
    for _, ws in merged:
        ws.sort(key=lambda w: w["x0"])
        run = [ws[0]]
        for w in ws[1:]:
            if w["x0"] - run[-1]["x1"] > 6:
                out.append(_mkb(run)); run = [w]
            else:
                run.append(w)
        out.append(_mkb(run))
    return out


def _mkb(run):
    # big letter-spaced titles ("LO N D O N" in pdfplumber words): join pieces closer than 0.2 x font size
    t = run[0]["text"]
    for prev, w in zip(run[:-1], run[1:]):
        big = min(prev["size"], w["size"]) >= 20
        gap = w["x0"] - prev["x1"]
        touching = -0.3 < gap < 0.3          # words split only by a zero-advance space glyph
        t += ("" if touching or (big and gap < 0.2 * w["size"]) else " ") + w["text"]
    text = _norm(t)
    col = run[0].get("non_stroking_color")
    return dict(x0=min(w["x0"] for w in run), x1=max(w["x1"] for w in run), y0=min(w["top"] for w in run),
                y1=max(w["bottom"] for w in run), text=text, bold=all("Bold" in w["fontname"] for w in run),
                size=max(w["size"] for w in run), color=str(col), grey=str(col) == "(0.0, 0.0, 0.0, 0.7)")


def rules_b(page):
    segs = []
    for l in page.lines:
        if abs(l["top"] - l["bottom"]) < 0.6 and l["x1"] - l["x0"] > 15:
            segs.append((round((l["top"] + l["bottom"]) / 2, 1), l["x0"], l["x1"]))
    for r in page.rects:
        if r["height"] < 1.6 and r["width"] > 15:
            segs.append((round((r["top"] + r["bottom"]) / 2, 1), r["x0"], r["x1"]))
    return segs


# ---------------------------------------------------------------- shared table logic
def group_rules(segs):
    by = defaultdict(list)
    for y, a, b in segs:
        k = None
        for kk in by:
            if abs(kk - y) <= 0.8:
                k = kk; break
        by[k if k is not None else y].append((a, b))
    return sorted((y, sorted(v)) for y, v in by.items())


def covers(seglist, a, b):
    """True if the rule segments (merged) cover [a, b] (2 pt slack)."""
    cur = None
    for s0, s1 in seglist:
        if cur is None:
            cur = [s0, s1]
        elif s0 <= cur[1] + 1.5:
            cur[1] = max(cur[1], s1)
        else:
            if cur[0] <= a + 2 and cur[1] >= b - 2:
                return True
            cur = [s0, s1]
    return cur is not None and cur[0] <= a + 2 and cur[1] >= b - 2


def _new_table(lines, ya, yb):
    """A gap between two rule rows starts a new table unless it is one tall table row (e.g. the 2024
    "Montagedetails" cells, ~80 pt): gaps over 130 pt always split; 70-130 pt split when the gap holds no
    text, heading-size text (>= 10.5 pt), an article number or a footnote line ("* ...")."""
    gap = yb - ya
    if gap <= 70:
        return False
    if gap > 130:
        return True
    inside = [ln for ln in lines if ya < (ln["y0"] + ln["y1"]) / 2 < yb]
    if not inside:
        return True
    return any(ln["size"] >= 10.5 or ln["text"].startswith("*") or
               any(NUM.match(tok.rstrip("*")) for tok in ln["text"].split()) for ln in inside)


def tables(rule_rows, lines=()):
    """Split rule rows into tables (rows starting at the label column)."""
    rr = [(y, s) for y, s in rule_rows if s and s[0][0] < 60]
    out, cur = [], []
    for y, s in rr:
        if cur and _new_table(lines, cur[-1][0], y):
            out.append(cur); cur = []
        cur.append((y, s))
    if cur:
        out.append(cur)
    return [t for t in out if len(t) >= 3]


def read_page(lines, segs, pageno):
    res, holds = [], []
    rule_rows = group_rules(segs)
    for t in tables(rule_rows, lines):
        top_y, top_segs = t[0]
        # column boundaries from the top rule's segments
        bounds = sorted({round(a, 0) for a, b in top_segs} | {round(top_segs[-1][1], 0)})
        bounds = [x for i, x in enumerate(bounds) if i == 0 or x - bounds[i - 1] > 5]
        if len(bounds) < 3:
            continue
        # layout mode, from the first band
        y_1 = t[1][0]
        first = [ln for ln in lines if top_y - 0.5 <= (ln["y0"] + ln["y1"]) / 2 < y_1 + 0.5]
        c0 = [ln for ln in first if bounds[0] - 2 <= ln["x0"] < bounds[1] - 5]
        if c0 and c0[0]["text"].startswith("Artikelnr"):
            mode = "one_label"            # 2024 plastic catalogue: one label column (DE dark over EN grey)
            label_cols = (bounds[0], bounds[1]); data_bounds = bounds[1:]
        elif c0 and all(NUM.match(tok.rstrip("*")) for ln in c0 for tok in ln["text"].split()):
            mode = "no_label"             # unlabelled table: numbers in the first row, data from the left rule
            label_cols = None; data_bounds = bounds
        else:
            mode = "two_label"            # 2019 brass catalogue: DE label column + grey EN label column
            data_bounds = [x for x in bounds if x >= LABEL_X_MAX - 5]
            label_cols = (bounds[0], bounds[1], data_bounds[0])
        cols = list(zip(data_bounds[:-1], data_bounds[1:]))
        if not cols:
            continue
        # heading block (left, big type) above the table
        heads = [ln for ln in lines if ln["x0"] < LABEL_X_MAX and ln["size"] >= 12 and top_y - 260 < ln["y0"] < top_y]
        # keep only the nearest block (stop at a gap > 60 pt going upwards)
        heads.sort(key=lambda l: -l["y0"])
        blk = []
        for h in heads:
            if blk and blk[-1]["y0"] - h["y1"] > 60:
                break
            blk.append(h)
        blk.sort(key=lambda l: l["y0"])

        def cell_text(cl):
            cl = sorted(cl, key=lambda l: (l["y0"], l["x0"]))
            if mode == "two_label":
                return _join(ln["text"] for ln in cl)
            de_ = _join(ln["text"] for ln in cl if not ln["grey"])
            en_ = _join(ln["text"] for ln in cl if ln["grey"])
            return de_ if de_ == en_ else " / ".join(x for x in (de_, en_) if x)
        # rows
        rows = []
        for (ya, sa), (yb, sb) in zip(t[:-1], t[1:]):
            band = [ln for ln in lines if ya - 0.5 <= (ln["y0"] + ln["y1"]) / 2 < yb + 0.5]
            straddle = [ln for ln in lines if ln["y0"] < ya - 1.0 < ln["y1"] - 2.0 and ln["x0"] < bounds[-1]]
            srt = sorted(band, key=lambda l: l["y0"])
            if mode == "two_label":
                lab = [ln for ln in srt if label_cols[0] - 2 <= ln["x0"] < label_cols[1] - 2]
                de = _join(ln["text"] for ln in lab)
                en = _join(ln["text"] for ln in srt if label_cols[1] - 2 <= ln["x0"] < label_cols[2] - 2)
            elif mode == "one_label":
                lab = [ln for ln in srt if label_cols[0] - 2 <= ln["x0"] < label_cols[1] - 5]
                de = _join(ln["text"] for ln in lab if not ln["grey"])
                en = _join(ln["text"] for ln in lab if ln["grey"])
            else:
                lab, de, en = [], "", ""
            de_bold = any(ln["bold"] for ln in lab)
            cells, span = {}, False
            for i, (a, b) in enumerate(cols):
                cl = [ln for ln in band if a - 2 <= ln["x0"] < b - 5]
                if any(ln["x1"] > b + 3 for ln in cl):
                    span = True
                cells[i] = cell_text(cl)
            closed = {i: covers(sa, a, b) and covers(sb, a, b) for i, (a, b) in enumerate(cols)}
            strad = {i for i, (a, b) in enumerate(cols) for ln in straddle if a - 2 <= ln["x0"] < b - 5}
            rows.append(dict(y=ya, de=_norm(de), en=_norm(en), bold=de_bold, cells=cells, span=span, closed=closed,
                             strad=strad))
        head = {}
        if mode == "two_label":
            # header numbers: within 22 pt above the top rule
            percol = defaultdict(list)
            for ln in lines:
                if top_y - 22 <= ln["y0"] < top_y and NUM.match(ln["text"]):
                    for i, (a, b) in enumerate(cols):
                        if a - 2 <= ln["x0"] < b - 5:
                            percol[i].append(ln["text"])
            for i, ns in percol.items():
                if len(ns) == 1:
                    head[i] = ns[0]
                else:   # two numbers over one ruled column (sub-columns, e.g. C5.0505.04 / C5.0505.06)
                    holds.extend(dict(number=n, page=pageno, reason="two numbers over one ruled column") for n in ns)
            ident_ok = bool(rows) and rows[0]["de"].startswith("Bezeichnung")
        else:
            r0 = rows.pop(0) if rows else None
            for i, c in (r0["cells"] if r0 else {}).items():
                if c and NUM.match(c):
                    head[i] = c
                elif c:
                    holds.append(dict(number=c, page=pageno, reason="article-number cell not a single number"))
            ident_ok = bool(rows) and (rows[0]["de"].startswith("Modell") if mode == "one_label" else
                                       not any(NUM.match(tok.rstrip("*")) for c in rows[0]["cells"].values()
                                               for tok in c.split()))
        if not head:
            continue
        if not ident_ok:
            for i, n in head.items():
                holds.append(dict(number=n, page=pageno, reason="no Bezeichnung / Modell row under the numbers"))
            continue
        if mode == "two_label":
            bez_cells = {c for c in rows[0]["cells"].values() if c}
            blk = [h for h in blk if h["text"] not in bez_cells]
            colours = []
            for h in blk:
                if h["color"] not in colours:
                    colours.append(h["color"])
            head_parts = [" ".join(h["text"] for h in blk if h["color"] == c) for c in colours]
            heading = " / ".join(p for p in head_parts if p)
        else:
            # 2024 layout: page title (36 pt model name) + the nearest 11 pt sub-heading (DE over grey EN) above the table
            titles = [ln for ln in lines if ln["size"] >= 30 and ln["y1"] <= top_y]
            title = max(titles, key=lambda l: l["y0"]) if titles else None
            subs = [ln for ln in lines if ln["x0"] < LABEL_X_MAX and 10.5 <= ln["size"] < 12 and top_y - 200 < ln["y0"] < top_y
                    and (title is None or ln["y0"] > title["y0"])]
            subs.sort(key=lambda l: -l["y0"])
            sb = []
            for h in subs:
                if sb and sb[-1]["y0"] - h["y1"] > 6:
                    break
                sb.append(h)
            sb.sort(key=lambda l: l["y0"])
            sde, sen = _join(h["text"] for h in sb if not h["grey"]), _join(h["text"] for h in sb if h["grey"])
            sub = sde if sde == sen else " / ".join(x for x in (sde, sen) if x)
            ttl = title["text"] if title else ""
            heading = sub if (ttl and sub.startswith(ttl)) else " ".join(x for x in (ttl, sub) if x)
        bad_cols = {i for r in rows for i in r["strad"]} | {i for r in rows for i, ok in r["closed"].items() if not ok}
        # walk rows
        upper, switch, lower, stop = [], None, [], False
        for r in rows:
            nums = {i: c for i, c in r["cells"].items() if c and all(NUM.match(tok.rstrip("*")) for tok in c.split())}
            label = " / ".join(p for p in (r["de"], r["en"]) if p)
            if stop:
                for i, c in r["cells"].items():
                    for tok in c.split():
                        if NUM.match(tok.rstrip("*")):
                            holds.append(dict(number=tok, page=pageno, reason="number in a 'Variante / other versions' row"))
                continue
            if r["de"].startswith("Variante"):
                stop = True
                for i, c in r["cells"].items():
                    for tok in c.replace("(", " ").split():
                        if NUM.match(tok):
                            holds.append(dict(number=tok, page=pageno, reason="number in a 'Variante / other versions' row"))
                continue
            if nums and switch is None and mode != "no_label" and not label:
                # a number row with no label (colour / version rows of the 2019 accessories catalogue): not read
                stop = True
                for c in nums.values():
                    for tok in c.split():
                        holds.append(dict(number=tok.rstrip("*"), page=pageno, reason="number row with no label"))
                continue
            if nums and switch is None:
                starred = all(c.endswith("*") for c in nums.values())
                if mode == "no_label" and not label:
                    # unlabelled switch row: label only from a "* mit Mikroschalter" footnote under the table
                    fn = [ln for ln in lines if t[-1][0] < ln["y0"] < t[-1][0] + 40 and ln["text"].startswith("*")]
                    de_fn = [ln["text"].lstrip("* ") for ln in fn if not ln["grey"]]
                    en_fn = [ln["text"].lstrip("* ") for ln in fn if ln["grey"]]
                    if starred and de_fn and en_fn and de_fn[0].startswith("mit Mikroschalter") and \
                            en_fn[0].startswith("with microswitch"):
                        label = "mit Mikroschalter / with microswitch"
                    else:
                        stop = True
                        for c in nums.values():
                            holds.append(dict(number=c.rstrip("*"), page=pageno, reason="unlabelled number row"))
                        continue
                if any(c.endswith("*") for c in nums.values()) and not starred:
                    stop = True
                    for c in nums.values():
                        holds.append(dict(number=c.rstrip("*"), page=pageno, reason="switch row mixes starred numbers"))
                    continue
                switch = dict(label=label, nums={i: c.rstrip("*") for i, c in nums.items() if len(c.split()) == 1},
                              cells=r["cells"])
                for i, c in nums.items():
                    if len(c.split()) > 1:
                        holds.append(dict(number=c, page=pageno, reason="several numbers in one switch cell"))
                continue
            if nums and switch is not None:
                stop = True
                for i, c in nums.items():
                    holds.append(dict(number=c, page=pageno, reason="second number row in one table"))
                continue
            (lower if switch else upper).append(r)
        for i, n in head.items():
            if i in bad_cols:
                holds.append(dict(number=n, page=pageno, reason="column not closed by rules at every row (tall cell)"))
                if switch and i in switch["nums"]:
                    holds.append(dict(number=switch["nums"][i], page=pageno, reason="column not closed by rules"))
                continue
            bez = upper[0]["cells"][i] if upper else ""
            if not bez:
                holds.append(dict(number=n, page=pageno, reason="empty Bezeichnung cell")); continue

            def rowtxt(r):
                c = r["cells"][i]
                if not c or r["span"]:
                    return None
                lab = " / ".join(p for p in (r["de"], r["en"]) if p)
                return f"{lab}: {c}" if lab else c
            parts = [rowtxt(r) for r in upper[1:]]
            desc = "; ".join([f"{heading} {bez}".strip()] + [p for p in parts if p])
            res.append(dict(number=n, page=pageno, description=desc, column=i + 1))
            if switch and i in switch["nums"]:
                if mode == "two_label":
                    ident = [rowtxt(r) for r in upper[1:] if r["bold"] or r["de"].startswith("Farbe")]
                elif mode == "one_label":
                    ident = [rowtxt(r) for r in upper[1:] if r["de"].startswith(("Besonderheit", "Farbe"))]
                else:
                    ident = [rowtxt(r) for r in upper[1:]][:2]
                low = [rowtxt(r) for r in lower]
                d2 = "; ".join([f"{heading} {bez}".strip()] + [p for p in ident if p] + [switch["label"]] +
                               [p for p in low if p])
                res.append(dict(number=switch["nums"][i], page=pageno, description=d2, column=i + 1, variant=True))
        for i, c in (switch or {}).get("nums", {}).items():
            if i not in head:
                holds.append(dict(number=c, page=pageno, reason="switch number in a column with no header number"))
    return res, holds


def run(pdf, pages=None):
    import pymupdf
    import pdfplumber
    da = pymupdf.open(pdf)
    db = pdfplumber.open(pdf)
    pages = pages or range(1, da.page_count + 1)
    A, B, HA, HB = [], [], [], []
    for p in pages:
        ra, ha = read_page(lines_a(da[p - 1]), rules_a(da[p - 1]), p)
        pb = db.pages[p - 1]
        rb, hb = read_page(lines_b(pb), rules_b(pb), p)
        A += ra; B += rb; HA += ha; HB += hb
    return A, B, HA, HB


def compare(A, B, HA, HB):
    ka = {(r["number"], r["page"]): r for r in A}
    kb = {(r["number"], r["page"]): r for r in B}
    agree, differ = [], []
    for k in sorted(set(ka) | set(kb)):
        a, b = ka.get(k), kb.get(k)
        if a and b and a["description"] == b["description"]:
            agree.append(a)
        else:
            differ.append(dict(number=k[0], page=k[1], a=a and a["description"], b=b and b["description"]))
    # a number printed with two different descriptions in the document is held
    by = defaultdict(set)
    for r in agree:
        by[r["number"]].add(r["description"])
    held = [dict(number=n, reason="printed with two descriptions") for n, d in by.items() if len(d) > 1]
    hn = {h["number"] for h in held}
    rows, seen = [], set()
    for r in agree:
        if r["number"] in hn or r["number"] in seen:
            continue
        seen.add(r["number"]); rows.append(r)
    holds = {(h["number"], h["reason"]) for h in HA + HB}
    return rows, differ, held, sorted(holds)


def _main():
    if len(sys.argv) > 2 and sys.argv[2] == "--drop":
        pages = None
        if len(sys.argv) > 4:
            a, b = sys.argv[4].split("-")
            pages = range(int(a), int(b) + 1)
        drop_json(sys.argv[1], sys.argv[3], pages)
        return
    pdf = sys.argv[1]
    pages = None
    if len(sys.argv) > 2:
        a, b = sys.argv[2].split("-")
        pages = range(int(a), int(b) + 1)
    A, B, HA, HB = run(pdf, pages)
    rows, differ, held, holds = compare(A, B, HA, HB)
    json.dump(dict(rows=rows, differ=differ, held_two_texts=held, holds=holds), sys.stdout, ensure_ascii=False, indent=1)


def drop_json(pdf, outp, pages=None):
    """Write the reader output in the layout to_drop_json.py expects (rows: page|n|number|description|section)."""
    import hashlib
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    A, B, HA, HB = run(pdf, pages)
    rows, differ, held2, holds = compare(A, B, HA, HB)
    lines = []
    for k, r in enumerate(sorted(rows, key=lambda r: (r["page"], r["column"], r.get("variant", False))), 1):
        d = r["description"].replace("|", "/")
        if len(d) > 200:
            d = d[:200].rsplit(" ", 1)[0].rstrip(";,: ")
        lines.append(f'{r["page"]}|{k}|{r["number"]}|{d}|{"switch" if r.get("variant") else "column"}')
    held = [dict(number=h[0], reason=h[1]) for h in holds] + held2 + \
        [dict(number=x["number"], page=x["page"], reason="passes differ", a=x["a"], b=x["b"]) for x in differ]
    res = {"file": pdf, "doc": sha, "pages": pymupdf.open(pdf).page_count,
           "sections": {"column": "spec-table column headed by the article number (heading + Bezeichnung + labelled rows)",
                        "switch": "switch variant row of a spec-table column (identity rows + switch label + rows below)"},
           "rows": "\n".join(lines), "n_rows": len(lines), "pass_a": len(A), "pass_b": len(B), "agree": len(rows) + len(held2),
           "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "a": len(A), "b": len(B), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    _main()

"""Two-pass reader for the Schlegl "II. Ersatzteile" spare-parts catalogue (2015 PDF, Section II: axles, overrun devices,
drawbars, winches): one ruled box per page "Pos. | Bezeichnung | Artikel-Nr." under a heading line such as
"SF10   Rundrohr   II.02.01.01.02"; the rows themselves are NOT ruled; Schlegl numbers are printed in two groups
("101 214"; a few unspaced, "101254").

Row assembly (the same in both passes; only the word source and rule source differ):
  - columns from the vertical rules crossing the header row: left edge | Pos | Bezeichnung | Artikel-Nr. | right edge;
    the box ends at the bottom of the rule between Bezeichnung and Artikel-Nr.;
  - text lines inside the box are grouped by baseline; a number cell must read "ddd ddd" or "dddddd" exactly (stored
    without the space: the supplied lane allows none), anything else in the number cell holds the line;
  - a line with a number: name = the Bezeichnung text on that baseline (gaps collapsed, e.g. "Handbremshebel kpl.
    Pos.3+4+13");
  - a number with no Bezeichnung text on its baseline (vertically centred SET cells, "Federspeicher - SET" / "bestehend
    aus Pos. 12, 22, 2x23, 24, 25"): name = the lines within 9 pt above / below that have neither a number nor a Pos
    token of their own, top-down; none -> held;
  - lines with a Pos token and no number ("Gehäuse   Austausch nicht rentabel") are not parts and are skipped;
  - a number printed with two different names on one page is held; across pages the first page's name is used
    (later pages count as repeats).
Pages without the "Pos. | Bezeichnung | Artikel-Nr." header (the Schwinghebel Links / Rechts matrices, drawings, the
contents page) are reported as unread.
Pass A: pymupdf words + pymupdf drawings.  Pass B: pdfplumber words + pdfplumber edges.  Rows are kept only when both
passes give the same (page, number, name).
usage: python3 -I schlegl_parts_tables.py <pdf> <out.json> "<label>"
"""
import hashlib
import json
import re
import sys

NUMCELL = re.compile(r"^(\d{3}) ?(\d{3})$")
POSTOK = re.compile(r"^\d{1,3}[a-z]?$")
CODE = re.compile(r"^II\.\d\d(\.\d\d){3}$")


def clean(s):
    return " ".join(s.split())


def lines_of(words, tol=2.5):
    ws = sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    out = []
    for w in ws:
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(r, key=lambda w: w[0])) for yc, r in out]


def read_band(band, xa, xb):
    """one ruled band of the table body -> (rows, held).  A band holding exactly one number cell and several lines is one
    cell (SET rows: "Set 1 | SET Bremsbackensatz ... / bestehend aus ... / 4x Pos. ... | 105 887"); otherwise lines."""
    L = []
    for yc, l in lines_of(band):
        pos = [w for w in l if (w[0] + w[2]) / 2 < xa]
        desc = [w for w in l if xa <= (w[0] + w[2]) / 2 < xb]
        num = [w for w in l if (w[0] + w[2]) / 2 >= xb]
        L.append({"y": yc, "pos": clean(" ".join(w[4] for w in pos)), "desc": clean(" ".join(w[4] for w in desc)),
                  "num": clean(" ".join(w[4] for w in num))})
    rows, held = [], []
    nl = [l for l in L if l["num"]]
    if len(nl) == 1 and len(L) > 1:
        m = NUMCELL.match(nl[0]["num"])
        desc = clean(" ".join(l["desc"] for l in L))
        pos = clean(" ".join(l["pos"] for l in L))
        if not m:
            return [], [{"number": nl[0]["num"], "reason": "number cell is not ddd ddd", "text": desc}]
        if not desc:
            return [], [{"number": m.group(1) + m.group(2), "reason": "empty description cell", "text": ""}]
        name = desc if POSTOK.match(pos) or not pos else f"{pos} - {desc}"
        return [(m.group(1) + m.group(2), name)], []
    used = set()
    for i, l in enumerate(L):
        if not l["num"]:
            continue
        m = NUMCELL.match(l["num"])
        if not m:
            held.append({"number": l["num"], "reason": "number cell is not ddd ddd", "text": l["desc"]})
            used.add(i)
            continue
        n = m.group(1) + m.group(2)
        if l["desc"]:
            if l["pos"] and not POSTOK.match(l["pos"]):
                held.append({"number": n, "reason": "Pos cell is not a position number", "text": l["pos"] + " | " + l["desc"]})
                used.add(i)
                continue
            rows.append((n, l["desc"], l["y"])); used.add(i)
            continue
        near = [j for j, k in enumerate(L) if j != i and abs(k["y"] - l["y"]) <= 9 and not k["num"] and not k["pos"] and k["desc"]]
        if not near:
            held.append({"number": n, "reason": "no description on or around the number's line", "text": ""})
            continue
        used.update(near); used.add(i)
        rows.append((n, clean(" ".join(L[j]["desc"] for j in sorted(near, key=lambda j: L[j]["y"]))), l["y"]))
    orphans = [l for i, l in enumerate(L) if i not in used and not l["pos"] and l["desc"] and not l["num"]]
    for o in orphans:
        held.append({"number": None, "reason": "description line without number or Pos", "text": o["desc"]})
    # a number line next to an unassigned description line may have lost a continuation line: hold it
    keep = []
    for n, nm, y in rows:
        if any(abs(o["y"] - y) <= 12 for o in orphans):
            held.append({"number": n, "reason": "next to a description line without number (possible continuation)", "text": nm})
        else:
            keep.append((n, nm))
    return keep, held


def read_page(words, V, H):
    """words (x0, y0, x1, y1, text); V / H = vertical (x, y0, y1) / horizontal (y, x0, x1) rules
    -> (section, rows[(number, name)], held, unread)"""
    hdr = None
    for yc, ln in lines_of(words):
        t = [w[4] for w in ln]
        if "Pos." in t and "Bezeichnung" in t and "Artikel-Nr." in t:
            hdr = (yc, ln)
            break
    if not hdr:
        return None, [], [], "no Pos. | Bezeichnung | Artikel-Nr. header"
    yh, ln = hdr
    p = next(w for w in ln if w[4] == "Pos."); b = next(w for w in ln if w[4] == "Bezeichnung")
    a = next(w for w in ln if w[4] == "Artikel-Nr.")
    xs = sorted({round(x, 1) for x, y0, y1 in V if y0 - 1 <= yh <= y1 + 1})
    left = [x for x in xs if x < p[0]]; m1 = [x for x in xs if p[2] < x < b[0]]
    m2 = [x for x in xs if b[2] < x < a[0]]; right = [x for x in xs if x > a[2]]
    if not (left and m1 and m2 and right):
        return None, [], [], "header rules not found"
    x0, xa, xb, x1 = max(left), max(m1), max(m2), min(right)
    # the header row is its own ruled box and the body box starts just below it: the table ends at the lowest rule at
    # the Bezeichnung / Artikel-Nr. boundary that starts below the header, as long as the rules follow each other with
    # gaps < 20 pt
    segs = sorted((y0, y1) for x, y0, y1 in V if abs(x - xb) < 1.5 and y1 > yh - 10)
    bottom = None
    for y0, y1 in segs:
        if bottom is None:
            if y0 - 1 <= yh <= y1 + 1:
                bottom = y1
        elif y0 - bottom < 20:
            bottom = max(bottom, y1)
    if bottom is None:
        return None, [], [], "header rules not found"
    # heading line with the II.xx.xx.xx.xx code
    sec = ""
    for yc2, l2 in lines_of(words):
        if yc2 < yh and any(CODE.match(w[4]) for w in l2):
            sec = clean(" ".join(w[4] for w in l2))
    body = [w for w in words if yh + 4 < (w[1] + w[3]) / 2 < bottom and x0 <= (w[0] + w[2]) / 2 <= x1]
    xm = (xa + xb) / 2
    cuts = sorted({round(y, 1) for y, h0, h1 in H if h0 - 1 <= xm <= h1 + 1 and yh + 4 < y < bottom - 1})
    edges = [yh + 4] + cuts + [bottom]
    rows, held = [], []
    for ya, yb in zip(edges, edges[1:]):
        band = [w for w in body if ya < (w[1] + w[3]) / 2 < yb]
        if band:
            r, h = read_band(band, xa, xb)
            rows += r; held += h
    names = {}
    for n, nm in rows:
        names.setdefault(n, set()).add(nm)
    two = {n for n, s in names.items() if len(s) > 1}
    held += [{"number": n, "reason": "number printed with two names on the page", "text": " / ".join(sorted(names[n]))} for n in sorted(two)]
    out, seen = [], set()
    for n, nm in rows:
        if n in two or n in seen:
            continue
        seen.add(n); out.append((n, nm))
    return sec, out, held, None


def pass_a(doc):
    res = []
    for pg in doc:
        words = [tuple(w[:5]) for w in pg.get_text("words")]
        V, H = [], []
        for dr in pg.get_drawings():
            for it in dr["items"]:
                if it[0] == "re":
                    r = it[1]
                    if r.width < 2 and r.height > 2:
                        V.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
                    elif r.height < 2 and r.width > 2:
                        H.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
                elif it[0] == "l":
                    p, q = it[1], it[2]
                    if abs(p.x - q.x) < 0.5 and abs(p.y - q.y) > 2:
                        V.append((p.x, min(p.y, q.y), max(p.y, q.y)))
                    elif abs(p.y - q.y) < 0.5 and abs(p.x - q.x) > 2:
                        H.append((p.y, min(p.x, q.x), max(p.x, q.x)))
        res.append(read_page(words, V, H))
    return res


def pass_b(path):
    import pdfplumber
    res = []
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pg.extract_words(x_tolerance=1.5, y_tolerance=2)]
            V = [(e["x0"], e["top"], e["bottom"]) for e in pg.edges if e["orientation"] == "v" and e["bottom"] - e["top"] > 2]
            H = [(e["top"], e["x0"], e["x1"]) for e in pg.edges if e["orientation"] == "h" and e["x1"] - e["x0"] > 2]
            res.append(read_page(words, V, H))
    return res


def main(pdf, outp, label):
    import pymupdf
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    A, B = pass_a(doc), pass_b(pdf)
    lines, sections, held, unread, diffs, seen, repeats = [], {}, [], [], [], {}, 0
    for i, (ra, rb) in enumerate(zip(A, B), 1):
        if ra[3] or rb[3]:
            unread.append({"page": i, "reason": ra[3] or rb[3]})
            continue
        sb, sa = set(rb[1]), set(ra[1])
        diffs += [{"page": i, "pass": "A only", "row": r} for r in ra[1] if r not in sb]
        diffs += [{"page": i, "pass": "B only", "row": r} for r in rb[1] if r not in sa]
        held += [dict(h, page=i) for h in ra[2]]
        sk = str(len(sections) + 1)
        sections[sk] = f"{label}: {ra[0]} (pdf p{i})"
        for n, nm in ra[1]:
            if (n, nm) not in sb:
                continue
            if n in seen:
                repeats += 1
                continue
            seen[n] = nm
            lines.append(f"{i}|{len(lines) + 1}|{n}|{nm.replace('|', '/')[:200]}|{sk}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "rows": "\n".join(lines), "sections": sections,
           "held": held, "unread": unread, "diffs": diffs, "repeats": repeats}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "rows": len(lines), "held": len(held), "unread": len(unread), "diffs": len(diffs),
                      "repeats": repeats}))


if __name__ == "__main__":
    main(*sys.argv[1:])

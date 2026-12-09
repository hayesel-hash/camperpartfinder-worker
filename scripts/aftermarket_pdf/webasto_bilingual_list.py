"""Two-pass reader for Webasto German / English "Ersatzteilliste / Spare Parts List" PDFs of the 2012 InDesign CS5 layout
(e.g. HL 90, 70962F 07/2012; ButlerTechnik-hosted copy): portrait table pages with the header "Pos. Item | Stück Quantity
(one sub-column per heater version, e.g. 12V / 24V) | Bestell-Nr. Part number | Benennung | Description | Bemerkung
Remark", German and English each in their own column, footnotes "[1] ... / ..." under the table.

Columns come from each page's header words; version sub-columns = the words under "Stück" left of "Bestell-Nr.". A row
band runs from a part number's top to the next number's top (the last one to the first footnote line or the page's
bottom margin). In each band: English = every line of the Description column (a wrapped cell is joined), German = every
line of the Benennung column, quantities = the cells under the version sub-columns, remark = the Bemerkung column.
A remark that is only a footnote marker "[n]" is replaced by that footnote's text; other remarks are kept verbatim, except
remarks naming another item ("alternative for Pos. 15") or cut by a cell merged over two rows, which hold the row.
A group label printed across the German and English columns ("Steckhülsengehäuse / Plug connector:") is prefixed to the
English of the rows below it on the page ("Plug connector 2,8 with 2 poles").
Rows are held when the remark or description holds another part number ("Ersatz für / Replacement for 157895": a
same-maker renumbering lead, not loaded), when a line in the band crosses a column boundary (a note printed across the table), when a footnote
marker has no footnote, or when the English or German cell is empty.
Pass A: pymupdf dict lines (each line assigned to the column holding its left edge). Pass B: pdfplumber words grouped
into lines per column. A row is kept only when both passes give the same Pos, quantities, number, German, English and
remark. Description = English, then " [models: ...]" when not every version has a quantity, then " [remark: ...]".
Output: supplied-documents JSON (rows page|n|number|description|section).
usage: python3 -I webasto_bilingual_list.py <pdf> <out.json>"""
import hashlib, json, re, sys

NUM = re.compile(r"^(\d{6,8}[A-Z]?|\d{5}[A-Z])$")
FOOT = 40.0
FN = re.compile(r"^\[(\d+)\]\s*(.+)$")
SUB = re.compile(r"^([^/]+) / ([^/]+):$")


def norm(s):
    return " ".join(s.replace("­", "").split())


def group(items, tol=2.0):
    """items (x0, top, x1, bottom, text) -> lines [(top, x0, x1, text)] grouped by top, sorted by x"""
    out = []
    for w in sorted(items, key=lambda w: (w[1], w[0])):
        if out and abs(out[-1][0] - w[1]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(t, min(x[0] for x in ws), max(x[2] for x in ws), norm(" ".join(x[4] for x in sorted(ws, key=lambda x: x[0]))))
            for t, ws in out]


def header(words):
    h = {}
    for k, name in (("pos", "Pos."), ("qty", "Stück"), ("num", "Bestell-Nr."), ("de", "Benennung"), ("en", "Description"),
                    ("rem", "Bemerkung")):
        c = [w for w in words if w[4] == name]
        if not c:
            return None
        h[k] = min(c, key=lambda w: w[1])
    top = h["num"][1]
    first = min([w[1] for w in words if NUM.match(w[4]) and h["num"][0] - 5 <= w[0] < h["de"][0] - 3 and w[1] > top + 10]
                or [top + 60])
    vers = sorted([w for w in words if h["qty"][0] - 3 <= w[0] < h["num"][0] - 3 and top + 14 < w[1] < first - 3
                   and not w[4].isdigit() and w[4] not in ("Quantity", "Stück")], key=lambda w: w[0])
    hy = max([w[3] for w in vers] + [w[3] for w in words if w[4] in ("Item", "Quantity", "number", "Remark")
                                     and top - 2 <= w[1] < top + 20])
    return {k: w[0] for k, w in h.items()}, vers, hy


def col_of(x, c):
    if x < c["qty"] - 3:
        return "pos"
    if x < c["num"] - 3:
        return "qty"
    if x < c["de"] - 3:
        return "num"
    if x < c["en"] - 3:
        return "de"
    if x < c["rem"] - 3:
        return "en"
    return "rem"


def read_page(lines_by_col, words, height):
    """lines_by_col: [(top, x0, x1, text)] of the page body (one engine); words: (x0, top, x1, bottom, text) for the header"""
    hd = header(words)
    if not hd:
        return None
    c, vers, hy = hd
    body = [l for l in lines_by_col if l[0] > hy + 1 and l[0] < height - FOOT]
    foot = {}
    fy = height - FOOT
    for t, x0, x1, s in body:
        m = FN.match(s)
        if m and x0 < c["qty"]:
            foot[m.group(1)] = m.group(2); fy = min(fy, t)
    body = [l for l in body if l[0] < fy - 1]
    nums = sorted([l for l in body if col_of(l[1], c) == "num" and NUM.match(l[3])], key=lambda l: l[0])
    rows, held = [], []
    bounds = [c["qty"], c["num"], c["de"], c["en"], c["rem"]]

    def crosses(l):
        return any(l[1] < b - 3 < l[2] - 4 for b in bounds[2:])

    # a group label printed across the German and English columns ("Steckhülsengehäuse / Plug connector:") names the
    # rows below it on the page (English part prefixed) until the next line printed across the table
    subs = [(l[0], re.match(SUB, l[3])) for l in body if crosses(l)]
    for i, nl in enumerate(nums):
        # cells are centred vertically on the row: a band runs half-way to the neighbouring numbers
        ya = (nums[i - 1][0] + nl[0]) / 2 if i else hy + 1
        yb = (nl[0] + nums[i + 1][0]) / 2 if i + 1 < len(nums) else fy - 1
        band = [l for l in body if ya <= l[0] < yb]
        cell = {k: [l for l in band if col_of(l[1], c) == k] for k in ("pos", "qty", "de", "en", "rem")}
        crossing = [l[3] for l in band if crosses(l) and not re.match(SUB, l[3])]
        above = [m for t, m in subs if t < nl[0]]
        label = above[-1].group(2) if above and above[-1] else ""
        qty = [l for l in cell["qty"]]
        marks = [min(range(len(vers)), key=lambda k: abs(vers[k][0] - q[1])) for q in qty] if vers else []
        rem = norm(" ".join(l[3] for l in cell["rem"]))
        m = re.fullmatch(r"\[(\d+)\]", rem)
        r = {"pos": " ".join(l[3] for l in cell["pos"]), "qty": " ".join(l[3] for l in qty), "number": nl[3],
             "de": norm(" ".join(l[3] for l in cell["de"])),
             "en": norm((label + " " if label else "") + " ".join(l[3] for l in cell["en"])),
             "rem": (foot.get(m.group(1), "") if m else rem), "marks": tuple(sorted(set(marks))),
             "versions": tuple(v[4] for v in vers)}
        if any(NUM.match(t) for t in re.findall(r"[\w]+", r["rem"] + " " + r["en"])):
            held.append({**r, "reason": "another part number in the remark / description (replacement or reference)"})
        elif re.search(r"Pos\b|-$|^[a-zäöü]", r["rem"]):
            held.append({**r, "reason": "remark refers to another item or is cut by a merged cell: " + r["rem"]})
        elif crossing:
            held.append({**r, "reason": "a line crosses the columns (note across the table): " + crossing[0][:80]})
        elif m and m.group(1) not in foot:
            held.append({**r, "reason": "footnote %s not found" % rem})
        elif not r["en"] or not r["de"]:
            held.append({**r, "reason": "no English / German"})
        else:
            rows.append(r)
    return rows, held


def pass_a(pdf):
    import pymupdf
    out = []
    for p in pymupdf.open(pdf):
        ls = []
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = norm("".join(s["text"] for s in ln["spans"]))
                if t:
                    ls.append((ln["bbox"][1], ln["bbox"][0], ln["bbox"][2], t))
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        out.append(read_page(ls, ws, p.rect.height))
    return out


def pass_b(pdf):
    import pdfplumber
    out = []
    with pdfplumber.open(pdf) as d:
        for p in d.pages:
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"])
                  for w in p.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False)]
            hd = header(ws)
            if not hd:
                out.append(None); continue
            # lines per column: a word gap wider than 12 pt starts a new line segment
            ls = []
            for t, x0, x1, s in group(ws):
                seg = []
                for w in sorted([w for w in ws if abs(w[1] - t) <= 2.0], key=lambda w: w[0]):
                    if seg and w[0] - seg[-1][2] > 12:
                        ls.append(_seg(seg)); seg = []
                    seg.append(w)
                if seg:
                    ls.append(_seg(seg))
            out.append(read_page(sorted(set(ls)), ws, float(p.height)))
    return out


def _seg(ws):
    return (min(w[1] for w in ws), ws[0][0], ws[-1][2], norm(" ".join(w[4] for w in ws)))


def key(r):
    return (r["pos"], r["qty"], r["number"], r["de"], r["en"], r["rem"], r["marks"])


def main(pdf, outp):
    import pymupdf
    raw = open(pdf, "rb").read()
    d = pymupdf.open(pdf)
    if not d.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a, b = pass_a(pdf), pass_b(pdf)
    rows, held, sections, body, seen = [], [], {}, [], set()
    sec = ""
    for pg, (pa, pb) in enumerate(zip(a, b), 1):
        txt = d[pg - 1].get_text()
        m = re.search(r"\n([A-ZÄÖÜ][^\n/]+?) / ([A-Z][^\n]+?)\n", txt)
        if m and ("Teile" in m.group(1) or "Normteile" in m.group(1) or "Zubehör" in m.group(1)):
            sec = norm(m.group(2))
        if pa is None and pb is None:
            continue
        ra, ha = pa or ([], [])
        rb, hb = pb or ([], [])
        kb = {key(r) for r in rb}
        n = 0
        for r in ra:
            if key(r) in kb:
                n += 1
                rows.append((pg, n, r, sec))
            else:
                held.append({"page": pg, "number": r["number"], "reason": "passes disagree"})
        held += [{"page": pg, "number": h["number"], "reason": h["reason"]} for h in ha]
    for pg, n, r, s in rows:
        if r["number"] in seen:
            continue
        seen.add(r["number"])
        desc = r["en"]
        if r["versions"] and len(r["marks"]) < len(r["versions"]):
            desc += " [models: " + ", ".join(r["versions"][k] for k in r["marks"]) + "]"
        if r["rem"]:
            desc += " [remark: " + r["rem"] + "]"
        sid = sections.setdefault(s, str(len(sections) + 1))
        body.append(f"{pg}|{n}|{r['number']}|{desc.replace('|', '/')}|{sid}")
    out = {"doc": hashlib.sha256(raw).hexdigest(), "pages": d.page_count, "agree": bool(body), "rows": "\n".join(body),
           "sections": {v: k for k, v in sections.items()}, "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": out["doc"][:16], "rows": len(body), "held": len(held), "sections": out["sections"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])

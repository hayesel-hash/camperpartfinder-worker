"""Two-pass reader for Webasto multilingual "Spare parts list" PDFs (InDesign layout, e.g. Air Top Evo 40/55, Thermo Top
Evo 4/5/5+): landscape table pages "Pos. | one rotated column per heater version (filled square glyph = fitted) |
Part no. | Description | Beschreibung | Description | Descrizione | Beskrivning". Chapter headings ("2 Parts for heater /
Teile zum Heizgerät / ...") sit on the drawing page before the table.

Pass A: text-line order: Pos line, one glyph line per marked version (blank cells write nothing), the part number,
then the English description line(s): lines that follow and start inside the English column (x0 of the dict line
between the "Description" and "Beschreibung" header lines) are its wrapped continuation. Pass B: word boxes: number under "Part no.", English words between the first
"Description" header and "Beschreibung" whose centre lies in the row band (half-way to the neighbouring rows; cells are
vertically centred), glyphs on the number's line mapped to the nearest rotated version header.
A row is kept only when both passes give the same Pos, number, English description and number of marks. The versions
marked (from pass B, checked against the header names read in pass A) are appended as " [models: ...]" when not all
are marked. Section = English part of the nearest chapter heading above the row (on this or an earlier page;
headings below the last row of a table page are footnotes and ignored).
Output: supplied-documents JSON (rows page|n|number|description|section).
usage: python3 -I webasto_spare_parts_list.py <pdf> <out.json>"""
import hashlib, json, re, sys
import pymupdf

POS = re.compile(r"^(\d{1,3}[a-z]?|-)$")
NUM = re.compile(r"^(\d{6,8}[A-Z]?|\d{5}[A-Z])$")  # 5 digits + letter: older Webasto numbers (98234B)
NUMF = re.compile(r"^(\d{6,8}[A-Z]?|\d{5}[A-Z])\[(\d)\]$")  # number with a footnote marker glued on: 1326524A[1]
GLYPH = ""
CHAPTER = re.compile(r"(?:^|\n)[ \t]*(\d{1,2})[ \t]*\n?[ \t]*([A-Z][^/\n]+?)[ \t]*/[ \t]*[A-ZÄÖÜ]")


def norm(s):
    return " ".join(s.split())


def header_a(L):
    """-> (index after the 5 language headers, version names) from text lines"""
    if "Pos." not in L or "Part no." not in L:
        return None, []
    i, j = L.index("Pos."), L.index("Part no.")
    names = L[i + 1:j]
    k = j + 1
    while k < len(L) and L[k] in ("Description", "Beschreibung", "Descrizione", "Beskrivning"):
        k += 1
    return k, names


def text_lines(page):
    """text lines in get_text() order with the x0 and y0 of each line (dict layer)"""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = norm("".join(s["text"] for s in ln["spans"]))
            if t:
                out.append((t, ln["bbox"][0], ln["bbox"][1]))
    if not out:  # a page without a dict layer (test fixtures of word boxes): plain lines, positions unknown
        out = [(norm(l), None, None) for l in page.get_text().splitlines() if norm(l)]
    return out


def text_lines_dir(page):
    """dict lines as (text, x0, y0, rotated) - rotated = the line runs vertically (dir y != 0); None when no dict layer"""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = norm("".join(s["text"] for s in ln["spans"]))
            if t:
                out.append((t, ln["bbox"][0], ln["bbox"][1], abs(ln.get("dir", (1, 0))[1]) > 0.5))
    return out or None


def version_names_a(page, L):
    """version column names from the dict lines (pass A).
    One-level header: the lines between "Pos." and "Part no." (rotated labels, or plain lines without a dict layer).
    Two-level header (Air Top 2000 ST / STC): horizontal group lines between "Pos." and "Part no." ("Air Top" / "2000 ST",
    joined when they start at the same x) and rotated sub-labels ("Petrol", "Diesel") either between them or right after
    the language headers -> "Air Top 2000 ST Petrol"; each sub-label belongs to the group starting at or left of it."""
    i, j = L.index("Pos."), L.index("Part no.")
    between = L[i + 1:j]
    TD = text_lines_dir(page)
    if TD is None:
        return between
    T = [x for x in TD]
    try:
        ti = next(k for k, x in enumerate(T) if x[0] == "Pos.")
        tj = next(k for k, x in enumerate(T) if x[0] == "Part no." and k > ti)
    except StopIteration:
        return between
    horiz = [x for x in T[ti + 1:tj] if not x[3]]
    rot = [x for x in T[ti + 1:tj] if x[3]]
    k = tj + 1
    while k < len(T) and T[k][0] in ("Description", "Beschreibung", "Descrizione", "Beskrivning", "Denominación",
                                     "For Heater"):
        k += 1
    while k < len(T) and T[k][3] and T[k][0] != GLYPH and not POS.match(T[k][0]):
        rot.append(T[k]); k += 1
    if not horiz:
        return between
    groups = []
    for t, x, y, r in sorted(horiz, key=lambda v: (round(v[1]), v[2])):
        if groups and abs(groups[-1][0] - x) < 2:
            groups[-1][1].append(t)
        else:
            groups.append([x, [t]])
    if not rot:
        return [" ".join(g[1]) for g in groups]
    names = []
    for t, x, y, r in sorted(rot, key=lambda v: v[1]):
        g = [gg for gg in groups if gg[0] <= x + 3]
        names.append((" ".join(g[-1][1]) + " " + t) if g else t)
    return names


def headings(page):
    """chapter headings on the page as (y0, English name), from the dict text lines"""
    TL = text_lines(page)
    txt, starts, o = "", [], 0
    for t, x, y in TL:
        starts.append(len(txt)); txt += t + "\n"
    out = []
    for m in CHAPTER.finditer(txt):
        i = max(k for k, st in enumerate(starts) if st <= m.start(2))
        out.append((TL[i][2], norm(m.group(2))))
    return out


def footnotes_a(page):
    """{"1": English footnote text} from the dict lines: "[1]" marker line + the line starting on its baseline to the right"""
    TD = text_lines_dir(page) or []
    out = {}
    for t, x, y, r in TD:
        m = re.fullmatch(r"\[(\d)\]", t)
        if m:
            nxt = sorted((v for v in TD if abs(v[2] - y) < 1 and v[1] > x + 3), key=lambda v: v[1])
            if nxt:
                out[m.group(1)] = nxt[0][0].split(" / ")[0]  # English first; other languages may follow on the line
    return out


def footnotes_b(W):
    """same from the word boxes: words on the marker's baseline, right of it, up to a gap > 15 pt"""
    out = {}
    for w in W:
        m = re.fullmatch(r"\[(\d)\]", w[4])
        if m:
            line = sorted((v for v in W if abs(v[3] - w[3]) < 1 and v[0] > w[2]), key=lambda v: v[0])
            txt, last = [], w[2]
            for v in line:
                if v[0] - last > 15:
                    break
                txt.append(v[4]); last = v[2]
            if txt:
                out[m.group(1)] = " ".join(txt).split(" / ")[0]
    return out


def heater_note(cell):
    """Thermo Pro 50 "For Heater" cell: a heater number is kept; "fits all" / "fits all TP50E" restate the version marks"""
    cell = norm(cell)
    return "" if not cell or cell.startswith("fits all") else f" [for heater: {cell}]"


def pass_a(page):
    TL = text_lines(page)
    L = [t for t, x, y in TL]
    k, names = header_a(L)
    if k is None:
        return [], names
    names = version_names_a(page, L)
    # English column: from the first "Description" header line to the "Beschreibung" header line (x0 of the lines)
    en_x = next((x for t, x, y in TL if t == "Description"), None)
    de_x = next((x for t, x, y in TL if t == "Beschreibung"), None)
    fh_x = next((x for t, x, y in TL if t == "For Heater"), None)  # Thermo Pro 50: heater number column
    fns = footnotes_a(page)
    rows = []
    while k < len(L):
        if POS.match(L[k]):
            j, marks = k + 1, 0
            while j < len(L) and L[j] == GLYPH:
                marks += 1; j += 1
            fnm = NUMF.match(L[j]) if j < len(L) else None
            if fnm and fnm.group(2) not in fns:
                k += 1; continue  # footnote text not found: held
            if j + 1 < len(L) and (NUM.match(L[j]) or fnm):
                number = fnm.group(1) if fnm else L[j]
                fnote = f" [note: {norm(fns[fnm.group(2)])}]" if fnm else ""
                heater, d0 = "", j + 1
                if (fh_x is not None and en_x is not None and TL[j + 1][1] is not None
                        and fh_x - 3 <= TL[j + 1][1] < en_x - 3):
                    heater, d0 = L[j + 1], j + 2
                if d0 >= len(L):
                    break
                en, e = [L[d0]], d0 + 1
                # wrapped English text: further lines that start inside the English column
                while (en_x is not None and de_x is not None and e < len(L) and en_x - 3 <= TL[e][1] < de_x - 3
                       and not NUM.match(L[e])):
                    en.append(L[e]); e += 1
                rows.append((L[k], number, norm(" ".join(en)) + heater_note(heater) + fnote, marks)); k = e; continue
        k += 1
    return rows, names


def row_rules(page, x0, x1):
    """y of the horizontal table rules crossing the English column (cell borders), or None (no drawings layer)"""
    try:
        dr = page.get_drawings()
    except AttributeError:
        return None
    ys = set()
    for g in dr:
        for it in g["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.5 and min(it[1].x, it[2].x) < x0 + 5 and max(it[1].x, it[2].x) > x1 - 5:
                ys.add(round(it[1].y, 1))
            elif it[0] == "re" and it[1].x0 < x0 + 5 and it[1].x1 > x1 - 5:
                ys.update((round(it[1].y0, 1), round(it[1].y1, 1)))
    return sorted(ys) or None


def pass_b(page):
    W = page.get_text("words")
    pos_h = next((w for w in W if w[4] == "Pos."), None)
    part_h = next((w for w in W if w[4] == "Part" and any(v[4] == "no." and abs(v[3] - w[3]) < 2 for v in W)), None)
    if not pos_h or not part_h:
        return [], []
    desc_h = sorted([w for w in W if w[4] == "Description" and abs(w[3] - part_h[3]) < 3], key=lambda w: w[0])
    besch = next((w for w in W if w[4] == "Beschreibung" and abs(w[3] - part_h[3]) < 3), None)
    if not desc_h or not besch:
        return [], []
    en_x0, en_x1 = desc_h[0][0] - 3, besch[0] - 3
    fh = next((w for w in W if w[4] == "For" and abs(w[3] - part_h[3]) < 3
               and any(v[4] == "Heater" and abs(v[3] - w[3]) < 2 and 0 < v[0] - w[2] < 6 for v in W)), None)
    num_x1 = fh[0] - 3 if fh else en_x0  # Part no. column ends at "For Heater" (Thermo Pro 50) or at Description
    fnb = footnotes_b(W)
    nums = []
    for w in W:
        if part_h[0] - 5 <= w[0] < num_x1 and w[1] > part_h[3]:
            m = NUMF.match(w[4])
            if NUM.match(w[4]):
                nums.append(tuple(w[:4]) + (w[4], ""))
            elif m:
                nums.append(tuple(w[:4]) + (m.group(1), f" [note: {norm(fnb[m.group(2)])}]" if m.group(2) in fnb else " [note: ?]"))
    nums.sort(key=lambda w: w[1])
    if not nums:
        return [], []
    # version headers between Pos. and Part no.: rotated labels hang down from the header bar's top to just above the
    # first row, or end at the "Pos." line (Thermo Pro 50); a two-level header (Air Top 2000 ST / STC) has horizontal
    # group words ("Air Top" / "2000 ST") over rotated sub-labels ("Petrol", "Diesel").
    hv = [w for w in W if pos_h[2] < (w[0] + w[2]) / 2 < part_h[0] and w[1] >= pos_h[1] - 40 and w[3] >= pos_h[1] - 5
          and w[3] <= nums[0][1] - 1 and w[4] != GLYPH]

    def rotated(w):  # a rotated word box is taller than wide, or stacked on another box of exactly the same x extent
        return (w[3] - w[1]) > (w[2] - w[0]) + 1.5 or any(
            v is not w and abs(v[0] - w[0]) < 0.3 and abs(v[2] - w[2]) < 0.3 and abs(v[1] - w[1]) > 2 for v in hv)
    rv = [w for w in hv if rotated(w)]
    hz = [w for w in hv if not rotated(w)]
    cols = []
    for w in sorted(rv, key=lambda w: (w[0] + w[2]) / 2):
        cx = (w[0] + w[2]) / 2
        if cols and abs(cols[-1][0] - cx) < 3:
            cols[-1][1].append(w)
        else:
            cols.append([cx, [w]])
    names = [norm(" ".join(x[4] for x in sorted(ws, key=lambda w: -w[3]))) for cx, ws in cols]
    if hz:
        # horizontal group labels: words on one line split at gaps > 5 pt; lines below join the group starting at the same x
        lines = {}
        for w in sorted(hz, key=lambda w: (round(w[1]), w[0])):
            lines.setdefault(round(w[1]), []).append(w)
        groups = []
        for y in sorted(lines):
            segs = []
            for w in lines[y]:
                if segs and w[0] - segs[-1][-1][2] <= 5:
                    segs[-1].append(w)
                else:
                    segs.append([w])
            for sg in segs:
                g = next((gg for gg in groups if abs(gg[0] - sg[0][0]) < 2), None)
                txt = " ".join(w[4] for w in sg)
                if g:
                    g[1].append(txt)
                else:
                    groups.append([sg[0][0], [txt]])
        groups.sort(key=lambda g: g[0])
        if cols:
            names = [(" ".join(g[-1][1]) + " " + nm) if g else nm
                     for nm, g in ((nm, [gg for gg in groups if gg[0] <= min(w[0] for w in ws) + 3])
                                   for nm, (cx, ws) in zip(names, cols))]
        else:
            names = [" ".join(g[1]) for g in groups]
    cxs = [c[0] for c in cols]
    rules = row_rules(page, en_x0, en_x1)
    hdr_bot = max(w[3] for w in desc_h)
    rows = []
    for k, n in enumerate(nums):
        y = (n[1] + n[3]) / 2
        above = [r for r in (rules or []) if hdr_bot - 1 < r < y - 2]
        below = [r for r in (rules or []) if r > y + 2]
        if above and below:  # cell borders: tall cells hold vertically centred numbers and top-aligned Pos
            top, bot = above[-1], below[0]
        else:  # no drawings layer: half-way to the neighbouring rows
            top = (y + (nums[k - 1][1] + nums[k - 1][3]) / 2) / 2 if k else max(n[1] - 12, hdr_bot + 0.5)
            bot = (y + (nums[k + 1][1] + nums[k + 1][3]) / 2) / 2 if k + 1 < len(nums) else n[3] + 12
        pos = [w[4] for w in sorted(W, key=lambda w: w[1]) if w[2] <= pos_h[2] + 6 and POS.match(w[4])
               and top <= (w[1] + w[3]) / 2 < bot and (w[1] + w[3]) / 2 <= y + 3]
        en = sorted([w for w in W if en_x0 <= w[0] and w[2] <= en_x1 and top <= (w[1] + w[3]) / 2 < bot],
                    key=lambda w: (round(w[3]), w[0]))
        g = [w for w in W if w[4] == GLYPH and abs((w[1] + w[3]) / 2 - y) < 3 and pos_h[2] < w[0] < part_h[0]]
        marked = sorted({min(range(len(cxs)), key=lambda i: abs(cxs[i] - (w[0] + w[2]) / 2)) for w in g}) if cxs else []
        desc = norm(" ".join(w[4] for w in en))
        if fh:
            ht = sorted([w for w in W if fh[0] - 3 <= w[0] < en_x0 and top <= (w[1] + w[3]) / 2 < bot],
                        key=lambda w: (round(w[3]), w[0]))
            desc += heater_note(" ".join(w[4] for w in ht))
        rows.append(((pos[-1] if len(pos) == 1 else "?"), n[4], desc + n[5], len(g), tuple(marked), n[1]))
    return rows, names


def main(pdf, outp):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf)
    if not d.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    rows, diffs, sections, unread, chapter = [], [], {}, [], ""
    for i, p in enumerate(d):
        hs = headings(p)
        a, names_a = pass_a(p)
        b, names_b = pass_b(p)
        if not a and not b:
            for y, h in hs:
                chapter = h
            continue
        # a heading applies to the rows below it; one below the last row is a footnote ("1 The coloured parts differ ...")
        last_y = max(r[5] for r in b) if b else 1e9
        hs = sorted((y, h) for y, h in hs if y < last_y)
        carried = chapter
        if names_a != names_b:
            diffs.append({"page": i + 1, "names_a": names_a, "names_b": names_b}); continue
        bk = {(r[0], r[1], r[2], r[3]): (r[4], r[5]) for r in b}
        good = [r for r in a if r in bk]
        if len(good) != len(a) or len(good) != len(b):
            diffs.append({"page": i + 1, "only_a": [r for r in a if r not in bk][:4],
                          "only_b": [r[:4] for r in b if r[:4] not in set(a)][:4]})
        kept = {r[1] for r in good}
        unread += [{"page": i + 1, "number": r[1]} for r in b if r[1] not in kept]
        for n, r in enumerate(good, 1):
            marked, ry = bk[r]
            chapter = next((h for y, h in reversed(hs) if y < ry), carried)
            if chapter not in sections.values():
                sections[str(len(sections) + 1)] = chapter
            code = next(k for k, v in sections.items() if v == chapter)
            mods = "" if len(marked) == len(names_b) else " [models: " + ", ".join(names_b[x] for x in marked) + "]"
            rows.append((i + 1, n, r[1], r[2] + mods, code))
        for y, h in hs:
            chapter = h
    seen, lines = set(), []
    for pg, n, num, desc, code in rows:
        if num in seen:
            continue
        seen.add(num); lines.append(f"{pg}|{n}|{num}|{desc.replace('|', '/')}|{code}")
    out = {"doc": sha, "pages": d.page_count, "agree": bool(lines) and not any("names_a" in x for x in diffs),
           "diffs": diffs, "rows_total": len(rows), "numbers": len(seen), "unread": unread, "sections": sections,
           "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "rows": len(rows), "numbers": len(seen),
                      "sections": sections, "unread": unread[:6], "diffs": diffs[:3]}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

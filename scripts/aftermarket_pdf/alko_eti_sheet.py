"""Two-pass reader for AL-KO "ETI" spare-parts sheets (Ersatzteilinformation, one page: exploded drawing + one or two ruled
tables "Pos. | Bezeichnung | Material-Nr." (German) or "Item | Description | Part No." / "Drawing No." (English), e.g. ETI 811269,
811712, 811584).

A logical row is one Pos / Item cell (a merged Pos cell can span several number lines).  Naming rules, the same in both passes:
  - one number in the row: name = every description line of the row, joined;
  - several numbers: each number needs a description line on its own baseline (its variant, e.g. "iH=90:27") and the row
    needs at least one description line on no number's baseline (the base, e.g. "Umlenkhebel mit Gelenkkopf ... montiert");
    name = base + " - " + variant.  If there is no such base line, glued_base() accepts the case where the variants are printed
    RIGHT-aligned and the base only once, left of them on the first line ("MOUNTABLE BOWDEN CABLE 350 / 546 LONG" over
    "530 / 726 LONG"; added 30 Nov 2026).  Anything else (centred variants, two-line sub-cells) is held.
  - footnote markers ("*", "+", "++", "** **") in a description or number cell hold the row: their meaning is a sheet note.
  - rows with no number (order-by-stamp notes such as "Bestellung siehe Einprägung Zn.-Nr. AE") are skipped; rows whose
    description cell is empty are held.
Pass A: pymupdf words; columns from the vertical rules (thin filled rects) crossing the header row, logical rows from the
horizontal rules that cross the Pos column.  Pass B: pdfplumber find_tables (its own cell geometry); a logical row starts at
a row whose Pos cell exists and runs over the following rows whose Pos cell is merged (None); words from pdfplumber.  When
find_tables' header cells contradict the header words (ETI 811584: the exploded drawing's 79k line segments make it put the
Item / Description boundary at x 116 while "Description" starts at x 74), the column boundaries come from pdfplumber's own
vertical edges crossing the header row instead (row bands still from find_tables).
A header row with an empty description cell ("Pos. | | Material-Nr.", ETI 811544) is accepted when nothing is printed between
the Pos and number header words and exactly two vertical rules lie between them (added 30 Nov 2026).
Rows are kept only when both passes give the same (number, name).
9 Dec 2026: pass A takes the table bottom from the outer borders as well as the description / number rule (ETI 811486 /
811403: that rule is broken where a description spills into the number column); pass B merges the narrow spacer column of
a double rule between Pos and Bezeichnung (ETI 811166-811168, _drop_spacer_euro); a row whose ruled Pos cell holds two Pos
numbers is held (_two_pos_guard).
usage: python3 -I alko_eti_sheet.py <out.json> "<eti label>" <pdf> [<pdf> ...]
"""
import hashlib, json, re, sys

NUM = re.compile(r"^\d{5,10}$")
MARK = re.compile(r"^(\*+|\++)$")
# a marker glued to the end of a description word ("ABREISSEIL**", ETI 811040; added 6 Dec 2026)
GLUED_MARK = re.compile(r"[^*]\*+$")
POS_MARK = re.compile(r"[*+]")
HDR_NUM = {"Material-Nr.", "No."}
HDR_POS = {"Pos.", "Item"}
HDR_DESC = {"Bezeichnung", "Description"}


def clean(s):
    return " ".join(s.split())


def lines_of(words, tol=2.5):
    """words (x0, y0, x1, y1, text) -> [(yc, [words sorted by x])] grouped by vertical centre"""
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


GROUP = re.compile(r"^\d{2,3}$")


def join_spaced(num_words, gap=8.0):
    """Number cells printed in spaced digit groups ("370 558", ETI 811440 of 2004/2009; added 6 Dec 2026): a number-cell
    line made only of digit groups (first group 3 digits, then 2-3 digit groups, gaps < `gap` pt) becomes one word whose
    text is the groups joined ("370558").  Any other line is left as it is."""
    out = []
    for _, ws in lines_of(num_words):
        if (len(ws) > 1 and len(ws[0][4]) == 3 and all(GROUP.match(w[4]) for w in ws)
                and all(b[0] - a[2] < gap for a, b in zip(ws, ws[1:])) and NUM.match("".join(w[4] for w in ws))):
            out.append((ws[0][0], min(w[1] for w in ws), ws[-1][2], max(w[3] for w in ws), "".join(w[4] for w in ws)))
        else:
            out.extend(ws)
    return out


def name_row(desc_words, num_words, pos_words=()):
    """-> (rows [(number, name)], held [(number|None, reason, text)])"""
    num_words = join_spaced(num_words)
    nums =[w for w in num_words if NUM.match(w[4])]
    # a footnote marker in the Pos cell ("24*" / "25*" / "26*" with "* nicht bei drehbarer Ausführung", ETI 811050; added
    # 7 Dec 2026) is a sheet note about the row like a marker in the description, so the row is held too
    if nums and any(POS_MARK.search(w[4]) for w in pos_words):
        dtext = clean(" ".join(w[4] for w in desc_words))
        return [], [(w[4], "footnote marker in the Pos cell", dtext) for w in nums]
    other = [w for w in num_words if not NUM.match(w[4])]
    dl = lines_of(desc_words)
    dtext = clean(" ".join(" ".join(w[4] for w in ws) for _, ws in dl))
    if not nums:
        return [], ([] if not other else [(None, "no number in the row", clean(" ".join(w[4] for w in other)) + " | " + dtext)])
    if other or any(MARK.match(w[4]) or GLUED_MARK.search(w[4]) for w in desc_words):
        return [], [(w[4], "footnote marker or text in the number cell", dtext) for w in nums]
    if not dl:
        return [], [(w[4], "no description printed", "") for w in nums]
    if len(nums) == 1:
        return [(nums[0][4], dtext)], []
    rows, held = _name_multi(desc_words, nums, dl, dtext)
    # one number printed on two lines ("TENSION SPRING LEFT 2187370003" / "TENSION SPRING RIGHT 2187370003", ETI 811231;
    # 581043 under two Achsstummel variants, ETI 811237): the same part for both variants, so neither variant name may be given
    # to it; the row's other numbers keep their names
    seen = [w[4] for w in nums]
    dup = {x for x in seen if seen.count(x) > 1}
    if dup:
        held = [h for h in held if h[0] not in dup] + [(x, "same number printed on two lines of the row", dtext) for x in sorted(dup)]
        rows = [r for r in rows if r[0] not in dup]
    return rows, held


def _name_multi(desc_words, nums, dl, dtext):
    nl = lines_of(nums)
    if len(nl) != len(nums):
        return [], [(w[4], "two numbers on one line", dtext) for w in nums]
    used, var, idx = set(), {}, {}
    for yc, ws in nl:
        hit = [i for i, (dy, _) in enumerate(dl) if abs(dy - yc) <= 3]
        if len(hit) != 1:
            return [], [(w[4], "number without its own description line", dtext) for w in nums]
        used.add(hit[0]); var[ws[0][4]] = clean(" ".join(w[4] for w in dl[hit[0]][1])); idx[ws[0][4]] = hit[0]
    # a base line printed BETWEEN two number lines is a sub-heading for the numbers below it ("UMLENKHEBEL KOMPLETT" /
    # "DEICHSELPROFIL GEKRÖPFT" + 3 numbers / "DEICHSELPROFIL GERADE" + 3 numbers, ETI 811642): joining every base line into one
    # name would give both groups the same name, so the row is held (added 30 Nov 2026)
    lo, hi = min(idx.values()), max(idx.values())
    if any(lo < i < hi for i in range(len(dl)) if i not in used):
        return [], [(w[4], "sub-heading line between the number lines", dtext) for w in nums]
    base = clean(" ".join(" ".join(w[4] for w in ws) for i, (_, ws) in enumerate(dl) if i not in used))
    if not base:
        if full_lines(dl):
            return [(n, var[n]) for n in var], []
        glued = glued_base(dl)
        if glued is None:
            return [], [(w[4], "variant lines without a separate base line", dtext) for w in nums]
        base, variants = glued
        return [(n, f"{base} - {variants[idx[n]]}") for n in var], []
    return [(n, f"{base} - {v}") for n, v in var.items()], []


def full_lines(dl, tol=2.0):
    """Every number line repeats the item name in full ("Rückmatikhebel links" / "Rückmatikhebel rechts", "BRAKING PLATE WELDED
    LEFT" / "BRAKING PLATE WELDED RIGHT"): each line is that number's complete description.  Accepted only when there are at least
    two lines, all start at the same x (left-aligned, within tol), all begin with the same word of 3+ letters, and no two lines
    are identical (two numbers printed with one name are not told apart)."""
    if len(dl) < 2:
        return False
    starts = [ws[0][0] for _, ws in dl]
    first = {ws[0][4] for _, ws in dl}
    texts = [clean(" ".join(w[4] for w in ws)) for _, ws in dl]
    return (max(starts) - min(starts) <= tol and len(first) == 1 and sum(c.isalpha() for c in next(iter(first))) >= 3
            and len(set(texts)) == len(texts))


def glued_base(dl, tol=2.0, right_tol=6.0):
    """Variant text glued onto the base line (ETI 811712: "MOUNTABLE BOWDEN CABLE 350 / 546 LONG" over "530 / 726 LONG",
    "BRAKING PLATE LEFT 2051 AAA" over "RIGHT 2051 AAA").  Every description line is a number line, the variants are printed
    RIGHT-aligned in the cell and the base is printed once, left of the variant column, on the first line only.
    -> (base, [variant per description line]) or None.  Accepted only when: the lines' right edges agree within right_tol;
    the first line splits where its words reach the leftmost start of the other lines (within tol), with at least one word on
    each side; and the base's last word ends left of that start (no overlap, so no word could belong to either part)."""
    if len(dl) < 2:
        return None
    first, rest = dl[0][1], [ws for _, ws in dl[1:]]
    rights = [ws[-1][2] for _, ws in dl]
    if max(rights) - min(rights) > right_tol:
        return None
    m = min(ws[0][0] for ws in rest)
    k = next((i for i, w in enumerate(first) if w[0] >= m - tol), None)
    if not k:
        return None
    if first[k - 1][2] > m - 1.0:
        return None
    base = clean(" ".join(w[4] for w in first[:k]))
    return base, [clean(" ".join(w[4] for w in first[k:]))] + [clean(" ".join(w[4] for w in ws)) for ws in rest]


def headers(words):
    """-> list of tables {pos_x, desc_x, num_x0, num_x1, y1} from the header words"""
    tabs = []
    for w in words:
        if w[4] in HDR_NUM:
            if w[4] == "No." and not any(v[4] in ("Part", "Drawing") and abs(v[1] - w[1]) < 2 and 0 < w[0] - v[2] < 8 for v in words):
                continue
            row = [v for v in words if abs((v[1] + v[3]) / 2 - (w[1] + w[3]) / 2) < 3 and v[0] < w[0]]
            pos = [v for v in row if v[4] in HDR_POS]
            desc = [v for v in row if v[4] in HDR_DESC]
            if not pos:
                continue
            p = max(pos, key=lambda v: v[0])
            if not desc:
                # empty description header cell (ETI 811544, Kötz 2012 Excel sheet: "Pos. | | Material-Nr."): accepted only
                # when nothing at all is printed between the Pos and number header words; pass_a then needs exactly two
                # vertical rules between them
                if any(p[2] < v[0] < w[0] for v in row):
                    continue
                tabs.append({"pos_x": p[0], "desc_x": None, "hdr_x0": w[0], "hdr_x1": w[2], "y": (w[1] + w[3]) / 2})
                continue
            d = max(desc, key=lambda v: v[0])
            if not p[0] < d[0] < w[0]:
                continue
            tabs.append({"pos_x": p[0], "desc_x": d[0], "hdr_x0": w[0], "hdr_x1": w[2], "y": (w[1] + w[3]) / 2})
    return tabs


def pass_a(page):
    words = [tuple(w[:5]) for w in page.get_text("words")]
    H, V = [], []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "re":
                r = it[1]
                if r.height < 2 and r.width > 2:
                    H.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
                elif r.width < 2 and r.height > 2:
                    V.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
            elif it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.5:
                    H.append((a.y, min(a.x, b.x), max(a.x, b.x)))
                elif abs(a.x - b.x) < 0.5:
                    V.append((a.x, min(a.y, b.y), max(a.y, b.y)))
    out, held = [], []
    for t in headers(words):
        xs = sorted({round(x, 1) for x, y0, y1 in V if y0 - 1 <= t["y"] <= y1 + 1})
        left = [x for x in xs if x < t["pos_x"]]
        right = [x for x in xs if x > t["hdr_x1"]]
        if t["desc_x"] is None:
            mids = [x for x in xs if t["pos_x"] < x < t["hdr_x0"]]
            if len(mids) != 2:
                continue
            mid1, mid2 = [mids[0]], [mids[1]]
        else:
            mid1 = [x for x in xs if t["pos_x"] < x < t["desc_x"]]
            mid2 = [x for x in xs if t["desc_x"] < x < t["hdr_x0"]]
        if not (left and mid1 and mid2 and right):
            continue
        x0, xa, xb, x1 = max(left), max(mid1), max(mid2), min(right)
        # table bottom: the lowest of the outer borders and the description / number rule that cross the header row.
        # (ETI 811486 / 811403, 9 Dec 2026: the description / number rule is broken where a description spills into the
        # number column - "ZUGSTANGE Ø10 (Länge bei Bestellung angeben)" - so that rule alone ended the table after 2 rows)
        bottom = max(y1 for x, y0, y1 in V if any(abs(x - c) < 1 for c in (x0, xb, x1)) and y0 - 1 <= t["y"] <= y1 + 1)
        pmid = (x0 + xa) / 2
        ys = sorted({round(y, 1) for y, a, b in H if a - 1 <= pmid <= b + 1 and t["y"] < y <= bottom + 1})
        for ya, yb in zip(ys, ys[1:]):
            def cell(c0, c1):
                return [w for w in words if c0 <= (w[0] + w[2]) / 2 <= c1 and ya <= (w[1] + w[3]) / 2 <= yb]
            r, h = _two_pos_guard(cell(x0, xa), *name_row(cell(xa, xb), cell(xb, x1), cell(x0, xa)))
            out += r; held += h
    return out, held


def pass_b(pdf_path):
    import pdfplumber
    out, held = [], []
    with pdfplumber.open(pdf_path) as pdf:
        pg = pdf.pages[0]
        words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pg.extract_words(x_tolerance=1.5, y_tolerance=2)]
        for t0 in pg.find_tables():
            trows = _drop_spacer_euro(t0.rows)
            if trows and len(trows[0].cells) == 2:
                trows = _add_missing_num_col(trows, words, pg.edges)
            for rows in _column_groups(trows, words):
                if not rows or len(rows[0].cells) != 3:
                    continue
                hdr = clean(" ".join(w[4] for w in words if rows[0].cells[0] and _inside(w, rows[0].bbox)))
                if not any(h in hdr for h in HDR_NUM) or not any(h in hdr for h in HDR_POS):
                    continue
                xs = [c for c in rows[0].cells]
                xa, xb, x1 = xs[1][0], xs[2][0], xs[2][2]
                hw = [w for w in words if _inside(w, rows[0].bbox)]
                hp = [w for w in hw if w[4] in HDR_POS]
                hd = [w for w in hw if w[4] in HDR_DESC]
                hn = [w for w in hw if w[4] in HDR_NUM | {"Part", "Drawing"}]
                if hp and hd and hn and not (xs[0][0] <= (hp[0][0] + hp[0][2]) / 2 <= xs[0][2]
                                             and xs[1][0] <= (hd[0][0] + hd[0][2]) / 2 <= xs[1][2]):
                    yh = (hd[0][1] + hd[0][3]) / 2
                    ev = sorted({e["x0"] for e in pg.edges if e["orientation"] == "v" and e["top"] - 1 <= yh <= e["bottom"] + 1})
                    n0, n1 = min(w[0] for w in hn), max(w[2] for w in hn)
                    a = [x for x in ev if hp[0][2] < x < hd[0][0]]
                    b = [x for x in ev if hd[0][2] < x < n0]
                    c = [x for x in ev if x > n1]
                    if not (a and b and c):
                        continue
                    xa, xb, x1 = max(a), max(b), min(c)
                groups = []
                for r in rows[1:]:
                    if r.cells[0] is not None or not groups:
                        groups.append([r.bbox[1], r.bbox[3]])
                    else:
                        groups[-1][1] = r.bbox[3]
                for ya, yb in groups:
                    def cell(c0, c1):
                        return [w for w in words if c0 <= (w[0] + w[2]) / 2 <= c1 and ya <= (w[1] + w[3]) / 2 <= yb]
                    r, h = _two_pos_guard(cell(xs[0][0], xa), *name_row(cell(xa, xb), cell(xb, x1), cell(rows[0].bbox[0], xa)))
                    out += r; held += h
    return out, held


class _Row:
    def __init__(self, cells):
        self.cells = cells
        live = [c for c in cells if c is not None]
        self.bbox = (min(c[0] for c in live), min(c[1] for c in live), max(c[2] for c in live), max(c[3] for c in live)) \
            if live else None


def _two_pos_guard(pos_words, rows, held):
    """A logical row whose Pos cell holds two Pos numbers (ETI 811166-811168: Pos 20 "Nachstellschraube (nur mit Pos 21)"
    without a number and Pos 21 "Nachstellmutter kpl." 21873708 share one ruled cell) would name the number with both
    descriptions -> every number of that row is held.  Added 9 Dec 2026."""
    if len({w[4] for w in pos_words if re.match(r"^\d{1,3}[a-z]?$", w[4])}) < 2:
        return rows, held
    return [], held + [(n, "two Pos numbers in one ruled row", name) for n, name in rows]


def _drop_spacer_euro(rows):
    """Euro Plus drive-axle sheets (ETI 811166 / 811167 / 811168, 9 Dec 2026) draw a double rule between Pos and Bezeichnung:
    find_tables returns 4 cells per row - header [Pos, Bezeichnung, None, Material-Nr.], body [Pos, spacer (< 8 pt wide, the
    gap between the two rules), Bezeichnung, Material-Nr.].  -> 3-cell rows (spacer merged into the description cell).
    Anything else is returned unchanged.  (Renamed from _drop_spacer when main was merged into the handoff branch,
    9 Dec 2026: that branch's _drop_spacer(rows, words) for ETI 811069 runs later, inside _column_groups.)"""
    if not rows or len(rows[0].cells) != 4 or rows[0].cells[2] is not None or None in (rows[0].cells[0], rows[0].cells[1],
                                                                                         rows[0].cells[3]):
        return rows
    body = rows[1:]
    if not body or any(len(r.cells) != 4 for r in body):
        return rows
    if any(r.cells[1] is not None and r.cells[1][2] - r.cells[1][0] >= 8 for r in body):
        return rows

    def merge(a, b):
        if a is None or b is None:
            return a if b is None else b
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))

    h = rows[0].cells
    out = [_Row([h[0], h[1], h[3]])]
    for r in body:
        c = r.cells
        cells = [c[0], merge(c[1], c[2]), c[3]]
        if any(x is not None for x in cells):
            out.append(_Row(cells))
    return out


def _column_groups(rows, words):
    """find_tables may return both side-by-side halves of an ETI table as ONE table (ETI 811402: 7 cells per row =
    Pos | Bezeichnung | Material-Nr. | spacer | Pos | Bezeichnung | Material-Nr.).  -> one list of 3-cell rows per half,
    each half starting at a header cell that holds a Pos header word; a 3-cell table is returned unchanged.  Rows whose
    3 cells of a half are all None (the half's merged / empty part) are dropped; a row whose Pos cell is None but whose
    other cells exist stays a continuation row.  Added 30 Nov 2026."""
    if rows and len(rows[0].cells) == 4:
        rows = _drop_spacer(rows, words)
    if not rows or len(rows[0].cells) == 3:
        return [rows]
    hdr = rows[0].cells
    starts = []
    for i, c in enumerate(hdr):
        if c is None or i + 2 >= len(hdr) or None in hdr[i:i + 3]:
            continue
        if any(w[4] in HDR_POS and _inside(w, c) for w in words):
            starts.append(i)
    out = []
    for i in starts:
        sub = []
        for r in rows:
            cells = list(r.cells[i:i + 3])
            if all(c is None for c in cells):
                continue
            sub.append(_Row(cells))
        out.append(sub)
    return out


SPACER_MAX = 8.0


def _drop_spacer(rows, words):
    """ETI 811069 (1993 sheet, Rev A 2009): find_tables returns each half as 4 cells, Pos | spacer | Bezeichnung |
    Material-Nr., where the spacer is a ~4 pt column between a double vertical rule and the header's description cell
    spans spacer + Bezeichnung (cell 2 is None in the header row).  When the header looks like that, every body row's
    cell 1 is narrower than SPACER_MAX or None, and no word's centre lies in any spacer cell, cells 1 and 2 are merged
    into one description cell; otherwise the rows are returned unchanged (and the 4-cell table is skipped as before).
    Added 6 Dec 2026."""
    hdr = rows[0].cells
    if hdr[1] is None or hdr[2] is not None or hdr[0] is None or hdr[3] is None:
        return rows
    out = [_Row([hdr[0], hdr[1], hdr[3]])]
    for r in rows[1:]:
        c0, c1, c2, c3 = r.cells
        if c1 is not None:
            if c1[2] - c1[0] >= SPACER_MAX and c2 is None and r.bbox is not None \
                    and not any(_inside(w, r.bbox) for w in words):
                # ETI 811043: below the last used row the double rule stops, so an EMPTY row has one wide description
                # cell (spacer + Bezeichnung) and no cell 2.  Accepted only when the whole row holds no word.
                # Added 6 Dec 2026 (michael-claude-2026-12-06-1000).
                out.append(_Row([c0, c1, c3]))
                continue
            if c1[2] - c1[0] >= SPACER_MAX or any(_inside(w, c1) for w in words):
                return rows
        live = [c for c in (c1, c2) if c is not None]
        desc = (min(c[0] for c in live), min(c[1] for c in live), max(c[2] for c in live), max(c[3] for c in live)) \
            if live else None
        out.append(_Row([c0, desc, c3]))
    return out


def _add_missing_num_col(rows, words, edges):
    """ETI 811406 Rev B (2009): find_tables returns the left table as 2 cells, Pos | Bezeichnung, and drops the
    Material-Nr. column although its rules are drawn.  When the header row holds a Pos and a Bezeichnung header word, a
    number header word ("Material-Nr.") lies on the header line wholly right of the table, and pdfplumber has a vertical
    edge right of that word spanning the header line and the last row, each row gets a number cell from the table's right
    edge to the nearest such edge.  Anything else: rows returned unchanged (a 2-cell table is then skipped as before).
    Added 6 Dec 2026 (michael-claude-2026-12-06-1530)."""
    hdr = rows[0]
    if hdr.bbox is None or hdr.cells[0] is None or hdr.cells[1] is None:
        return rows
    hb = hdr.bbox
    hw = [w for w in words if _inside(w, hb)]
    if not any(w[4] in HDR_POS for w in hw) or not any(w[4] in HDR_DESC for w in hw):
        return rows
    yh = (hb[1] + hb[3]) / 2
    num = [w for w in words if w[4] in HDR_NUM and hb[1] <= (w[1] + w[3]) / 2 <= hb[3] and w[0] >= hb[2] - 0.5]
    if not num:
        return rows
    n = min(num, key=lambda w: w[0])
    ybot = max(r.bbox[3] for r in rows if r.bbox is not None)
    right = [e["x0"] for e in edges if e["orientation"] == "v" and e["x0"] > n[2]
             and e["top"] - 1 <= yh and e["bottom"] + 1 >= ybot]
    # the only rules allowed between the table and the number header are its own (double) right rule, within 3 pt
    if not right or any(e["orientation"] == "v" and hb[2] + 3 < e["x0"] < n[0] - 1 and e["top"] - 1 <= yh <= e["bottom"] + 1
                        for e in edges):
        return rows
    xr = min(right)
    out = []
    for r in rows:
        if r.bbox is None:
            out.append(_Row(list(r.cells) + [None]))
            continue
        y0, y1 = r.bbox[1], r.bbox[3]
        out.append(_Row(list(r.cells) + [(hb[2], y0, xr, y1)]))
    return out


def _inside(w, bb):
    cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
    return bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]


def read(pdf_path):
    import pymupdf
    doc = pymupdf.open(pdf_path)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    page = doc[0]
    title = clean(page.get_text().splitlines()[0])
    a, ha = pass_a(page)
    b, hb = pass_b(pdf_path)
    return title, a, b, ha, hb


def main(outp, label, *pdfs):
    res = []
    for f in pdfs:
        sha = hashlib.sha256(open(f, "rb").read()).hexdigest()
        title, a, b, ha, hb = read(f)
        sb, sa = set(b), set(a)
        agree = [r for r in a if r in sb]
        rows, seen, conflict = [], {}, set()
        for num, name in agree:
            if num in seen and seen[num] != name:
                conflict.add(num)
            seen.setdefault(num, name)
        n = 0
        lines = []
        for num, name in agree:
            if num in conflict or any(l.split("|")[2] == num for l in lines):
                continue
            n += 1
            lines.append(f"1|{n}|{num}|{name.replace('|', '/')[:200]}|1")
        held = [{"number": h[0], "reason": h[1], "text": h[2]} for h in ha]
        held += [{"number": r[0], "reason": "passes disagree (pass A only)", "text": r[1]} for r in a if r not in sb]
        held += [{"number": r[0], "reason": "passes disagree (pass B only)", "text": r[1]} for r in b if r not in sa]
        held += [{"number": c, "reason": "number printed with two names on the sheet", "text": ""} for c in sorted(conflict)]
        res.append({"file": f, "doc": sha, "pages": 1, "title": title, "rows": "\n".join(lines), "n_rows": len(lines),
                    "pass_a": len(a), "pass_b": len(b), "agree": len(agree), "held": held})
        print(json.dumps({"sha16": sha[:16], "title": title[:60], "a": len(a), "b": len(b), "agree": len(agree), "rows": len(lines),
                          "held": len(held)}, ensure_ascii=False))
    json.dump({"label": label, "sheets": res}, open(outp, "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main(*sys.argv[1:])

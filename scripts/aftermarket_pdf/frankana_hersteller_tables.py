"""Two-pass reader for the Frankana Freiko "Ersatzteilkatalog 2023 2024" (German distributor spare-parts catalogue; ChatGPT
splits "Frankana Freiko - Caravan and Motorhome Spare Parts Catalogue 2023-2024 - pp NNN-MMM.pdf", Michael's folder).

Layout: tables under exploded drawings with a tan header row "[für | Farbe | Ausführung | ... |] Hersteller-Nr. | Art-Nr.";
the first two columns (Pos | description) have no header label. Art-Nr. is Frankana's stock number (071/422) and is never a
part. Rows are bottom-aligned: a wrapped description or "für" cell ends on the line that carries the numbers; rows without a
Pos number are variants of the item above ("Endkappe titanium links").

Maker: the page running head names a category on most pages ("Heizen", "Kühlschränke"), so the maker is taken from the
catalogue's own contents page (Inhalt, printed p3), which prints each maker's page range ("Thetford 156 - 180"). Only entries
that name one maker that exists in rv_private.manufacturers are used (MAKER_PAGES); multi-maker or category entries
("Truma, Dometic 305", "Spiegel", "Sonstige") and makers not in the DB (GO2, Reich, MPK, Polyplastic, ...) are counted, not
read. Larry's 27 Nov decision on distributor catalogues: a maker's number printed under that maker's name is that maker's
part; nothing here is a replacement statement.

Pass A: pymupdf spans; table = header labels on one baseline (white bold text), columns start at the label x positions,
description = non-Pos words left of the first label; a row closes on the line with an Art-Nr. token.
Pass B: pdfplumber words; table = the tan header cells (column boundaries from the filled cell rectangles) and row bands
from the horizontal rules drawn under each row of the description column.
Only rows both passes give identically (number + description) are kept. A row is read only when its Hersteller-Nr. cell is
one token of part-number shape on the closing line; empty / multi-token cells are counted as unread. Description =
description cell + " [<label>: <value>; ...]" for the attribute columns + " [<product heading>]".
usage: python3 -I frankana_hersteller_tables.py <pdf> <out.json> [2023|2021|2026|2020]

Edition 2021 (Ersatzteilkatalog 2021/2022, mf-campingwelt.de EKAT_2021 copy, ChatGPT splits "... 2021-2022 - pp NNN-MMM"): same
table layout; some header rows print "Hersteller Nr." (no hyphen), read as "Hersteller-Nr."; maker pages from that edition's own
contents page (printed p3), MAKER_PAGES_2021. The default (2023) reads exactly as before.
Edition 2020 (Ersatzteilkatalog 2020, hosted as 2020-2021; added 30 Nov 2026): read like 2021 (same header-row fallback), maker
pages from its own contents page, MAKER_PAGES_2020.
"""
import collections, hashlib, json, re, sys
import pdfplumber, pymupdf

NUM = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$")
ART = re.compile(r"^(\d{3}/\d{2,4}(-[0-9A-Z]{1,2})?[A-Z]?|[A-Z]{1,3}-\d{3,7}[A-Z]{0,3})$")  # 071/422, 071/370-L, DO-71450, TH-12345, CAN-123
POS = re.compile(r"^\d{1,3}[a-z]?$")

# Inhalt (contents) page of the catalogue, printed p3: maker -> printed page ranges (DB manufacturer name).
MAKER_PAGES = {
    "Fiamma": [(5, 28), (29, 60), (61, 61), (65, 69), (154, 155)],
    "Dometic": [(76, 89), (90, 94), (181, 182), (276, 278), (306, 325), (340, 350)],
    "Thule": [(250, 269), (270, 275), (279, 285), (286, 298), (299, 299), (304, 304)],
    "REMIS": [(70, 72)],
    "Maxxair": [(302, 303)],
    "Truma": [(103, 114), (186, 227), (228, 229)],
    "AL-KO": [(121, 122)],
    "Thetford": [(156, 180), (326, 339), (354, 359)],
    "CAN": [(351, 353)],
}
# Ersatzteilkatalog 2021/2022, contents page (Inhalt, printed p3). "Kühlschränke" Dometic 234-251 / Thetford 252-261 and
# "Kochen, Backen, Spülen" Dometic 262-271 / Thetford 272-277 / CAN 278-281 as printed; Maxxair has no entry in this edition.
MAKER_PAGES_2021 = {
    "Fiamma": [(5, 23), (24, 53), (54, 54), (56, 60), (139, 140)],
    "Dometic": [(68, 80), (81, 85), (166, 167), (234, 251), (262, 271), (284, 287)],
    "Thule": [(288, 309), (310, 315), (316, 332), (333, 333), (334, 338), (339, 339)],
    "REMIS": [(61, 63)],
    "Truma": [(94, 105), (170, 213), (214, 215)],
    "AL-KO": [(111, 111), (112, 112)],
    "Thetford": [(141, 165), (252, 261), (272, 277)],
    "CAN": [(278, 281)],
}
# Ersatzteilkatalog 2026 (b2b.frankana.de EKAT_2026_DE.pdf, 374 pp, ChatGPT splits "Complete Caravan and Motorhome Spare Parts
# Catalogue 2026 - pp NNN-MMM"), contents page (Inhalt, printed p1 = pdf p3). Single-maker DB entries only. Left out: "Remis,
# PREMtec 68-70" and "Kupplungen AL-KO, Winterhoff 119" (two makers in one entry), "Trittstufen, Thule Trittstufen 126, 277-283"
# (the entry does not say which pages are Thule's), "Rollosysteme 96-98, 298-299" (no maker); printed p63 is listed under both
# EuroCarry 60-63 and Fiamma Dachhauben 63-67, so Fiamma starts at 64.
MAKER_PAGES_2026 = {
    "Fiamma": [(3, 26), (27, 56), (59, 59), (64, 67), (153, 154)],
    "Dometic": [(74, 87), (88, 92), (180, 181), (274, 276), (302, 302), (304, 325), (340, 354)],
    "Thule": [(248, 267), (268, 273), (284, 296), (297, 297), (301, 301)],
    "Maxxair": [(300, 300)],
    "Truma": [(101, 111), (186, 187), (188, 231), (303, 303)],
    "AL-KO": [(118, 118)],
    "Reich": [(115, 117)],
    "Thetford": [(155, 179), (326, 339), (358, 363)],
    "CAN": [(355, 357)],
}
# Ersatzteilkatalog 2020 (cover "2020 Ersatzteilkatalog", hosted as "Ersatzteilkatalog 2020-2021.pdf"; ChatGPT splits "Complete
# Caravan and Motorhome Spare Parts Catalogue 2020-2021 - pp NNN-MMM"), contents page (Inhalt, printed p3), single-maker DB
# entries only. Left out: "Gasversorgung 212-213" (no maker in the entry), GO2 / Winterhoff / Hartal / Polyplastic / Gok /
# Vulkana / Cadac (not in the DB), category entries (Spiegel, Hubtische, Pumpen und Armaturen, Rollosysteme without a maker ...).
# "Thule Trittstufen 294-297" lies inside "Thule Omnistor Markisen 286-307" as printed (same maker either way).
MAKER_PAGES_2020 = {
    "Fiamma": [(5, 20), (21, 23), (24, 53), (54, 54), (56, 60), (139, 140)],
    "Dometic": [(68, 80), (81, 85), (89, 93), (166, 167), (230, 247), (258, 267), (282, 285)],
    "Thule": [(286, 307), (308, 313), (320, 336), (337, 337)],
    "REMIS": [(61, 63), (280, 281)],
    "MPK": [(66, 67)],
    "Truma": [(94, 105), (170, 170), (171, 171), (172, 177), (178, 185), (186, 195), (196, 197), (198, 201), (202, 211)],
    "Reich": [(108, 110)],
    "AL-KO": [(111, 111), (112, 112)],
    "Thetford": [(141, 165), (248, 257), (268, 273)],
    "CAN": [(274, 277)],
}
MAKER_PAGES_2023 = MAKER_PAGES
EDITION = "2023"
PRINTED_AS = {"Fiamma": "Fiamma / Fiamma Carry-Bike / Fiamma Safe Door", "Thule": "Thule / Thule Omnistor / Thule Trittstufen",
              "REMIS": "Remis", "Maxxair": "MaxxAir", "Truma": "Truma Mover / Heizen Truma / Truma", "AL-KO": "AL-KO Mover / AL-KO"}


def maker_of(printed):
    for m, rr in MAKER_PAGES.items():
        if any(a <= printed <= b for a, b in rr):
            return m
    return None


def sp(s):
    return " ".join((s or "").split())


def norm_label(t):
    """2021 edition header rows print "Hersteller Nr." (two words) as well as "Hersteller-Nr."."""
    return "Hersteller-Nr." if t in ("Hersteller Nr.", "Hersteller-Nr") else t


def printed_page(words):
    """Footer page number: bold ~9 pt integer below y 800."""
    for x0, y0, x1, y1, t, bold, size, col in words:
        if y0 > 800 and re.fullmatch(r"\d{1,3}", t) and 8.5 <= size <= 9.6:
            return int(t)
    return None


def headings(words):
    """Blue bold product headings (>= 11.5 pt): (x0, y0, x1, text, size) merged per line."""
    hs = collections.defaultdict(list)
    for x0, y0, x1, y1, t, bold, size, col in words:
        if size >= 11.5 and bold and y0 > 40:
            hs[(round(y0), int(x0 // 250))].append((x0, x1, t, size))
    lines = []
    for (y, _), ws in hs.items():
        ws.sort()
        lines.append((ws[0][0], y, ws[-1][1], sp(" ".join(w[2] for w in ws)), max(w[3] for w in ws)))
    # A heading that wraps ("Bedienknopf schwarz für Kocher und" / "Kombinationen", CAN p352) is one heading: join a line
    # to the line above when it starts at the same x (+-2 pt), has the same size and sits within 1.5 x size below it.
    # The joined heading keeps the LAST line's y, so "nearest heading above the table" still finds it.
    lines.sort(key=lambda h: (h[1], h[0]))
    out = []
    for h in lines:
        prev = next((o for o in reversed(out) if abs(o[0] - h[0]) <= 2 and abs(o[4] - h[4]) < 0.3
                     and 0 < h[1] - o[1] <= 1.5 * h[4]), None)
        if prev is not None:
            out.remove(prev)
            h = (prev[0], h[1], max(prev[2], h[2]), prev[3] + " " + h[3], h[4])
        out.append(h)
    return out


def heading_for(hs, x0, x1, top):
    """Nearest heading above the table in its column, prefixed with the page title (>= 14 pt heading above, any column)
    when that is a different line: "Truma S 5004 - Abgasführung"."""
    best = title = None
    for h in hs:
        if h[1] < top and h[0] < x1 and h[2] > x0 and (best is None or h[1] > best[1]):
            best = h
        if h[1] < top and h[4] >= 14 and (title is None or h[1] > title[1]):
            title = h
    if best is None:  # a table beside another one under a heading that spans only the first column
        near = [h for h in hs if top - 40 < h[1] < top]
        best = max(near, key=lambda h: h[1]) if near else None
    sub = best[3] if best else ""
    if title and title[3] != sub:
        return f"{title[3]} - {sub}" if sub else title[3]
    return sub


def make_row(cells, labels, head, has_desc):
    """cells: {col: [words in reading order]} -> (number, desc) or (None, reason). Tables without a description column
    (Pos | für | Farbe | Hersteller-Nr. | Art-Nr. under a part-name heading, fridge pages) use the heading as the name."""
    hn = cells.get("Hersteller-Nr.", [])
    if len(hn) != 1 or not NUM.match(hn[0]):
        return None, "hersteller cell: " + " ".join(hn)
    desc = sp(" ".join(cells.get("_desc", []))) if has_desc else head
    if not desc:
        return None, "no description"
    attrs = [f"{l}: {sp(' '.join(cells[l]))}" for l in labels if l not in ("Hersteller-Nr.", "Art-Nr.") and cells.get(l)]
    return hn[0], desc + (f" [{'; '.join(attrs)}]" if attrs else "") + (f" [{head}]" if has_desc and head else "")


# ---------------- pass A (pymupdf) ----------------
def items_a(page):
    """Words built from rawdict characters (real x positions), with their span's font, size and colour."""
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][0] - 1) > 0.01:
                continue
            for s in l["spans"]:
                bold = "Bold" in s["font"]
                cur = []
                for ch in s["chars"] + [{"c": " ", "bbox": None}]:
                    if ch["c"].isspace() or ch["c"] == "‌":
                        if cur:
                            t = "".join(c["c"] for c in cur)
                            out.append((cur[0]["bbox"][0], s["bbox"][1], cur[-1]["bbox"][2], s["bbox"][3], t, bold,
                                        s["size"], s["color"]))
                        cur = []
                    else:
                        cur.append(ch)
    return out


def read_a(page):
    ws = items_a(page)
    lab = [w for w in ws if w[7] == 0xFFFFFF and 7.5 <= w[6] <= 8.5 and w[1] > 40]
    # header lines: white labels on one baseline that include Hersteller-Nr.
    hdr_lines = collections.defaultdict(list)
    for w in lab:
        hdr_lines[round(w[1])].append(w)
    tables = []
    for y, hl in hdr_lines.items():
        hl.sort()
        # merge label words into labels (gap < 6 pt)
        labs = []
        for w in hl:
            if labs and w[0] - labs[-1][2] < 6:
                labs[-1] = (labs[-1][0], labs[-1][1], w[2], labs[-1][3] + " " + w[4])
            else:
                labs.append((w[0], w[1], w[2], w[4]))
        labs = [(a, b, c, norm_label(t)) for a, b, c, t in labs]
        # groups: each ends with Art-Nr.
        grp = []
        for L in labs:
            grp.append(L)
            if L[3] == "Art-Nr.":
                if any(g[3] == "Hersteller-Nr." for g in grp):
                    tables.append((y, grp))
                grp = []
    rows, unread = [], []
    hs = headings(ws)
    segs = sorted((min(it[1].x, it[2].x), max(it[1].x, it[2].x), it[1].y) for dr in page.get_drawings()
                  for it in dr["items"] if it[0] == "l" and abs(it[1].y - it[2].y) < 0.5)
    for y, grp in tables:
        # column cells = the stroke segments drawn along the bottom of the header row (one per cell)
        lab_bottom = max(L[1] for L in grp) + 9
        row_segs = sorted({(round(a, 1), round(b, 1)) for a, b, yy in segs if lab_bottom - 3 < yy < lab_bottom + 6 and b - a > 5})
        chains, ch = [], []
        for a, b in row_segs:
            if ch and abs(a - ch[-1][1]) > 1:
                chains.append(ch); ch = []
            ch.append((a, b))
        if ch:
            chains.append(ch)
        art_c = (grp[-1][0] + grp[-1][2]) / 2
        chain = next((c for c in chains if c[0][0] <= art_c <= c[-1][1]), None)
        if not chain and EDITION in ("2020", "2021"):
            # 2021 edition: the header row is one filled rectangle with no per-cell strokes; the first row rule below it
            # is drawn as one segment per cell, so the cells come from the nearest rule level within 30 pt below.
            for yl in sorted({round(yy, 1) for a, b, yy in segs if lab_bottom < yy < lab_bottom + 30}):
                lv = sorted({(round(a, 1), round(b, 1)) for a, b, yy in segs if abs(yy - yl) < 0.3 and b - a > 5})
                cs, c2 = [], []
                for a, b in lv:
                    if c2 and abs(a - c2[-1][1]) > 1:
                        cs.append(c2); c2 = []
                    c2.append((a, b))
                if c2:
                    cs.append(c2)
                chain = next((c for c in cs if c[0][0] <= art_c <= c[-1][1] and len(c) >= 3), None)
                if chain:
                    break
        if not chain:
            unread.append(f"no header cells at y {y}"); continue
        cell_of = lambda xc: next((i for i, (a, b) in enumerate(chain) if a <= xc <= b), None)
        idx = [cell_of((L[0] + L[2]) / 2) for L in grp]
        if None in idx or idx[0] < 1:
            unread.append(f"labels off the header cells at y {y}"); continue
        left, right, first = chain[0][0], chain[-1][1], chain[idx[0]][0]
        desc_x0 = chain[idx[0] - 1][0]
        has_desc = idx[0] >= 2  # Pos cell + unlabelled description cell before the first label
        # end of table: next header in the same x-range below, or a heading, or the footer
        below = [yy for yy, g in tables if yy > y + 5 and g[0][0] < right and g[-1][2] > left]
        hb = [h[1] for h in hs if h[1] > y + 5 and h[0] < right and h[2] > left]
        end = min(below + hb + [800])
        lines = collections.defaultdict(list)
        for w in ws:
            if left - 1 <= w[0] < right and y + 6 < w[1] < end - 2 and w[7] != 0xFFFFFF and 7.5 <= w[6] <= 8.5:
                lines[round(w[1] * 2) / 2].append(w)
        bounds = [(chain[i][0] - 1, L[3]) for i, L in zip(idx, grp)]
        labels = [L[3] for L in grp]
        cur = collections.defaultdict(list)
        head = heading_for(hs, left, right, y)
        for ly in sorted(lines):
            lw = sorted(lines[ly])
            arts = [w for w in lw if w[0] >= bounds[-1][0]]
            for k, w in enumerate(lw):
                if w[0] < first - 1:
                    if w[0] < desc_x0 - 1 or not has_desc:
                        continue  # Pos cell
                    cur["_desc"].append(w[4])
                else:
                    col = [b for b in bounds if w[0] >= b[0]][-1][1]
                    cur[col + ("@open" if col == "Hersteller-Nr." and not arts else "")].append(w[4])
            if arts:
                if len(arts) == 1 and ART.match(arts[0][4]) and not cur.get("Hersteller-Nr.@open"):
                    n, d = make_row(cur, labels, head, has_desc)
                    if n:
                        rows.append({"number": n, "desc": d})
                    else:
                        unread.append(d)
                else:
                    unread.append("art cell: " + " ".join(w[4] for w in arts))
                cur = collections.defaultdict(list)
    return rows, unread


# ---------------- pass B (pdfplumber) ----------------
def read_b(pl):
    words = pl.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"])
    # header cells: filled, non-white cells (colour differs by section) behind an "Art-Nr." label
    art_lab = [w for w in words if w["text"] == "Art-Nr." and w["upright"]]
    def white(c):
        return isinstance(c, (list, tuple)) and len(c) in (1, 3, 4) and all(v > 0.99 for v in c[:3]) if c else False
    tan = [r for r in pl.rects if 9 < r["height"] < 20 and not white(r.get("non_stroking_color"))
           and r.get("non_stroking_color") is not None
           and any(r["top"] - 1 <= w["top"] and w["bottom"] <= r["bottom"] + 1 for w in art_lab)]
    rules = [(e["x0"], e["x1"], e["top"]) for e in pl.edges if e["orientation"] == "h"]
    bands = collections.defaultdict(list)
    for r in tan:
        bands[(round(r["top"]), round(r["bottom"]))].append(r)
    ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"].replace("‌", ""), "Bold" in w["fontname"], w["size"],
           w["non_stroking_color"]) for w in words if w["upright"]]
    hs = headings([(a, b, c, d, t, bo, s, 0) for a, b, c, d, t, bo, s, col in ws])
    rows, unread = [], []
    tables = []
    for (top, bot), cells in bands.items():
        cells.sort(key=lambda r: r["x0"])
        # split into tables at gaps between cells
        grp = [cells[0]]
        groups = []
        for c in cells[1:]:
            if c["x0"] - grp[-1]["x1"] > 2:
                groups.append(grp); grp = [c]
            else:
                grp.append(c)
        groups.append(grp)
        for g in groups:
            labs = []
            for c in g:
                t = norm_label(sp(" ".join(w[4] for w in ws if c["x0"] - 1 <= w[0] < c["x1"] and top - 1 <= w[1] < bot + 1)))
                labs.append((c["x0"], c["x1"], t))
            if any(l[2] == "Hersteller-Nr." for l in labs) and labs[-1][2] == "Art-Nr." and len(labs) >= 3 and not labs[0][2]:
                tables.append((top, bot, labs))
    for top, bot, labs in tables:
        x0, x1 = labs[0][0], labs[-1][1]
        n_unl = next(i for i, l in enumerate(labs) if l[2])
        has_desc = n_unl >= 2
        desc_x0, desc_x1 = labs[n_unl - 1][0], labs[n_unl - 1][1]
        below = [t for t, b, l in tables if t > top + 5 and l[0][0] < x1 and l[-1][1] > x0]
        hb = [h[1] for h in hs if h[1] > top + 5 and h[0] < x1 and h[2] > x0]
        end = min(below + hb + [805])
        # rules drawn under each row across the description cell
        ry = sorted({round(y, 1) for a, b, y in rules if abs(a - desc_x0) < 2 and abs(b - desc_x1) < 2 and bot + 3 < y <= end + 14})
        cuts = [bot] + ry
        labels = [l[2] for l in labs[n_unl:]]
        head = heading_for(hs, x0, x1, top)
        for a, b in zip(cuts, cuts[1:]):
            cell = collections.defaultdict(list)
            inband = sorted([w for w in ws if x0 <= w[0] < x1 and a < w[3] <= b + 0.5 and 7.5 <= w[6] <= 8.5
                             and w[1] < end - 2], key=lambda w: (round(w[3]), w[0]))
            if not inband:
                continue
            for w in inband:
                if w[0] < desc_x0 - 1 or (w[0] < labs[n_unl][0] - 1 and not has_desc):
                    continue  # Pos column
                if w[0] < labs[n_unl][0] - 1:
                    cell["_desc"].append(w[4])
                else:
                    col = [l for l in labs[n_unl:] if w[0] >= l[0] - 1][-1][2]
                    cell[col].append(w[4])
            if not cell.get("Art-Nr."):
                continue
            if len(cell["Art-Nr."]) != 1 or not ART.match(cell["Art-Nr."][0]):
                unread.append("art cell: " + " ".join(cell["Art-Nr."])); continue
            n, d = make_row(cell, labels, head, has_desc)
            if n:
                rows.append({"number": n, "desc": d})
            else:
                unread.append(d)
    return rows, unread


def main(pdf, outp, edition="2023"):
    global MAKER_PAGES, EDITION
    EDITION = edition
    MAKER_PAGES = {"2020": MAKER_PAGES_2020, "2021": MAKER_PAGES_2021, "2026": MAKER_PAGES_2026}.get(edition, MAKER_PAGES_2023)
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, other, unread, pages_of = collections.defaultdict(list), [], collections.Counter(), [], {}
    key = lambda r: (r["number"], "".join(r["desc"].split()).casefold())
    for i, p in enumerate(d):
        pp = printed_page(items_a(p))
        m = maker_of(pp) if pp else None
        ra, ua = read_a(p)
        if not m:
            if ra:
                other[f"p{pp}"] += len(ra)
            continue
        rb, ub = read_b(pl.pages[i])
        pages_of[i + 1] = (pp, m)
        unread += [(i + 1, u) for u in ua]
        ka, kb = collections.Counter(key(r) for r in ra), collections.Counter(key(r) for r in rb)
        if ka != kb:
            diffs.append({"page": i + 1, "printed": pp, "only_a": [r for r in ra if key(r) not in kb][:3],
                          "only_b": [r for r in rb if key(r) not in ka][:3]})
        keep[m] += [(i + 1, r) for r in ra if key(r) in kb]
    res = {"doc": sha, "pages": d.page_count, "page_diffs": diffs, "other_pages_rows": dict(other), "unread": unread,
           "maker_pages": pages_of, "makers": {}}
    for m, kr in keep.items():
        names = collections.defaultdict(set)
        for pg, r in kr:
            names[r["number"]].add("".join(r["desc"].split(" [")[0].split()).casefold())
        conflict = {n for n, v in names.items() if len(v) > 1}
        # Same number + same wording under several product headings (AL-KO 1220755 under "AKS 3004 2004 - 2010" and
        # "AKS 3004 ab 2011"): one row whose last bracket lists every heading, so the name does not suggest only the first.
        heads = collections.defaultdict(list)
        for pg, r in kr:
            pre, sep, last = r["desc"].rpartition(" [")
            if sep and last.endswith("]"):
                heads[(r["number"], pre)].append(last[:-1])
        lines, seen, per = [], set(), {}
        for pg, r in kr:
            if r["number"] in conflict or r["number"] in seen:
                continue
            seen.add(r["number"]); per[pg] = per.get(pg, 0) + 1
            desc = r["desc"]
            pre, sep, last = desc.rpartition(" [")
            hh = list(dict.fromkeys(heads.get((r["number"], pre), [])))
            if sep and len(hh) > 1:
                desc = f"{pre} [{'; '.join(hh)}]"
            lines.append(f"{pg}|{per[pg]}|{r['number']}|{desc.replace('|', '/')}|0")
        res["makers"][m] = {"rows": "\n".join(lines), "numbers": len(seen), "conflicts": sorted(conflict)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "diff_pages": len(diffs), "diffs": diffs[:2], "unread": len(unread),
                      "makers": {m: (v["numbers"], len(v["conflicts"])) for m, v in res["makers"].items()},
                      "other": other.most_common(8)}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:4])

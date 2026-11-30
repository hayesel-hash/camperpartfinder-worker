"""Two-pass reader for the Valterra OEM catalogue 2020-2021 (InDesign, 21 pages, "OEM EZ VALVES" ... "OEM CABLE
HATCHES" sections): ruled product tables under a Calibri-Bold 18 pt heading ("1-1/2" Valve Assemblies", "90° Elbow"; 22 pt product titles such as "Cable Valves" count too),
header "Ctn. Qty. | Retail", one row per baseline: part number (red, table's left column), description, carton quantity,
retail price. Wrapped descriptions continue on the next line at the description indent with no cells.

Photo labels (part numbers printed under the product photos) can share a row's baseline left of the part column or right
of the price column; only words inside the table's columns are used. The headings are printed twice (a shadow copy at
the same place, sometimes cut into two spans: "Assemblie" + "s"); duplicates are removed (pymupdf: identical span
bbox + text, black shadow colour dropped; pdfplumber: dedupe_chars).

Pass A: pymupdf words + dict spans for headings; pass B: pdfplumber words of the de-duplicated page (two extractors).
Rows on which both passes give the same number, heading and description (spaces removed) are kept. Name =
"<heading> - <description>". Carton quantities and prices are dropped. The index pages (Part# | Page#) are read as a
check: index numbers not read from a table are reported.

Also reads the Valterra Supplement Catalog 2024-2025 (same table style, two catalogue pages per PDF page; no index).

usage: python3 -I valterra_oem_tables.py <pdf> <out.json> [title]
"""
import collections
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

PN = re.compile(r"^(?=.*\d)[A-Z]{1,3}\d{1,5}[A-Z0-9]*(?:-[A-Z0-9]{1,8})*$")
QTY = re.compile(r"^\d{1,4}$")
PRICE = re.compile(r"^\$?[\d,]+\.\d\d$")  # the supplement prints "$ 154.48" (two words) and bare "11.65"
TITLE = "Valterra OEM Catalogue 2020-2021"


def clean(s):
    # no-break / zero-width spaces; a soft hyphen at a line break ("Alumi\u00ad num") joins the word
    s = s.replace("\u00a0", " ").replace("\u200b", "")
    return " ".join(re.sub("\u00ad\\s*", "", s).split())


def cluster(words, tol=1.6):
    """Group (x0, x1, top, bottom, text) words into lines by bottom (within tol)."""
    lines = []
    for w in sorted(words, key=lambda w: (w[3], w[0])):
        if lines and abs(lines[-1][0][3] - w[3]) <= tol:
            lines[-1].append(w)
        else:
            lines.append([w])
    return [sorted(l, key=lambda w: w[0]) for l in lines]


def tables(words, headings):
    """words: (x0, x1, top, bottom, text); headings: [(bottom, x0, text)].
    Returns rows (number, heading, description)."""
    lines = cluster(words)
    hdrs = []
    for i, l in enumerate(lines):
        t = [w[4] for w in l]
        if "Ctn." in t and "Retail" in t:
            ctn = next(w for w in l if w[4] == "Ctn.")
            ret = next(w for w in l if w[4] == "Retail")
            hdrs.append((i, ctn[0], ret[0], ctn[3]))
        elif t[-2:] == ["Ctn.", "Qty."]:
            # undated RV aftermarket / OEM editions (the 293-page "RV plumbing" compilation): the header is only
            # "Ctn. Qty." over the quantity column; the price column is printed empty -> the row closes at the quantity
            ctn = l[-2]
            hdrs.append((i, ctn[0], None, ctn[3]))
    rows = []
    for h, (li, ctn_x, ret_x, hy) in enumerate(hdrs):
        end = hdrs[h + 1][0] if h + 1 < len(hdrs) else len(lines)
        heads = [hd for hd in headings if hd[0] < hy]
        heading = max(heads)[2] if heads else ""
        cand, qx = [], {}
        for j in range(li + 1, end):
            l = lines[j]
            q = [w for w in l if QTY.match(w[4]) and ctn_x - 12 <= w[0] <= ctn_x + 45]
            p = [w for w in l if PRICE.match(w[4]) and ret_x - 20 <= w[0] <= ret_x + 30] if ret_x is not None else q
            if q and p:
                cand.append(j)
                qx[j] = q[0][0]
        xs = collections.Counter()
        for j in cand:
            # the part number is the last of the leading part-number-shaped words (a photo label can stand left of it)
            lead = None
            for w in lines[j]:
                if w[1] >= ctn_x - 12 or not PN.match(w[4]):
                    break
                lead = w
            if lead is not None:
                xs[round(lead[0])] += 1
        if not xs:
            continue
        part_x = xs.most_common(1)[0][0]
        for j in cand:
            l = lines[j]
            part = [w for w in l if abs(w[0] - part_x) <= 4 and PN.match(w[4])]
            if len(part) != 1:
                continue
            part = part[0]
            # the description ends at the row's quantity cell (the "Ctn. Qty." header text can start over the
            # description column: "..., No Fittings, Boxed" runs past the header's x)
            lim = qx[j] - 2
            desc = [w for w in l if w[0] > part[1] and w[1] <= lim]
            if not desc:
                continue
            dx = desc[0][0]
            hgt = part[3] - part[2]
            text = [w[4] for w in desc]
            prev = part[3]
            k = j + 1
            while k < end and k not in cand:
                nx = [w for w in lines[k] if dx - 4 <= w[0] and w[1] <= lim]
                if not nx and lines[k][0][3] - prev <= 1.6 * hgt:
                    k += 1  # a photo label outside the table on its own line between the row and its wrapped line
                    continue
                if not nx or abs(nx[0][0] - dx) > 4 or nx[0][3] - prev > 1.6 * hgt or \
                        any(abs(w[0] - part_x) <= 4 for w in lines[k]):
                    break
                text += [w[4] for w in nx]
                prev = nx[0][3]
                k += 1
            rows.append((part[4], heading, clean(" ".join(text))))
    return rows


def coloured(c):
    """pdfplumber fill colour that is neither white nor black (the page band prints white Helvetica-Black text)."""
    c = tuple(c) if isinstance(c, (list, tuple)) else (c,)
    if len(c) == 4:
        return any(c[:3]) and c != (0, 0, 0, 1)
    return not (all(v >= 0.99 for v in c) or all(v <= 0.01 for v in c))


def head_font(font, size, is_coloured):
    """Table headings: Calibri-Bold 18-22 pt (2020-2021 OEM catalogue, 2024 supplement, 2021 aftermarket catalogue)
    or Helvetica-Black 15-36 pt in the heading blue (undated aftermarket / OEM editions); white band text and black
    shadow copies are not headings."""
    if "Calibri-Bold" in font:
        return 17.4 <= size <= 22.6 and is_coloured
    if "Helvetica-Black" in font:
        return 15.0 <= size <= 36.0 and is_coloured
    return False


def headings_a(page):
    seen, out = set(), {}
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                white = s["color"] == 0xFFFFFF and "Helvetica-Black" in s["font"]
                if not head_font(s["font"], s["size"], s["color"] != 0 and not white):
                    continue
                key = (tuple(round(v) for v in s["bbox"]), s["text"])
                if key in seen:
                    continue
                seen.add(key)
                out.setdefault(round(s["bbox"][3]), []).append((s["bbox"][0], s["bbox"][2], s["text"]))
    heads = []
    for y, v in out.items():
        v.sort()
        cur = [v[0]]
        for sp in v[1:]:
            if sp[0] - cur[-1][1] > 40:  # headings of the two halves of a spread on one baseline
                heads.append((y, cur[0][0], clean("".join(t for _, _, t in cur))))
                cur = [sp]
            else:
                cur.append(sp)
        heads.append((y, cur[0][0], clean("".join(t for _, _, t in cur))))
    return join_heads(heads)


def join_heads(heads):
    """Headings wrapped onto two lines ("3" Rotating San Tee Double Valve" / "Assemblies w/Cap"): a heading line that
    starts at the same x within 30 pt below the previous one continues it. Returns (bottom of last line, x, text)."""
    out = []
    for y, x, t in sorted(heads):
        prev = [k for k, o in enumerate(out) if abs(o[1] - x) <= 3 and 0 < y - o[0] <= 30]
        if prev:  # (the other half of a spread can print a heading between the two lines)
            k = prev[-1]
            out[k] = (y, out[k][1], out[k][2] + " " + t)
        else:
            out.append((y, x, t))
    return out


def halves(width, words, heads):
    """Two-page spreads (the 2024 supplement prints two catalogue pages per PDF page, 1224 pt wide): each half is read
    on its own, so two tables side by side never share a header line."""
    cuts = [(0, width / 2), (width / 2, width)] if width > 900 else [(0, width)]
    rows = []
    for x0, x1 in cuts:
        rows += tables([w for w in words if x0 <= w[0] < x1], [h for h in heads if x0 <= h[1] < x1])
    return rows


def pass_a(page):
    words = [(w[0], w[2], w[1], w[3], w[4]) for w in page.get_text("words")]
    return halves(page.rect.width, words, headings_a(page))


def pass_b(ppage):
    pg = ppage.dedupe_chars()
    ws = pg.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], keep_blank_chars=False)
    words = [(w["x0"], w["x1"], w["top"], w["bottom"], w["text"]) for w in ws]
    # (Calibri headings: pass B never checked the colour - dedupe_chars removes the shadow copy)
    hw = [w for w in ws if head_font(w["fontname"], w["size"],
                                     "Helvetica-Black" not in w["fontname"] or coloured(w["non_stroking_color"]))]
    heads = []
    for l in cluster([(w["x0"], w["x1"], w["top"], w["bottom"], w["text"]) for w in hw]):
        txt, x0 = "", l[0][0]
        for k, w in enumerate(l):
            gap = w[0] - l[k - 1][1] if k else 0
            if k and gap > 40:  # headings of the two halves of a spread on one baseline
                heads.append((round(l[0][3]), x0, clean(txt)))
                txt, x0 = "", w[0]
                gap = 0
            txt += (" " if txt and gap > 1.0 else "") + w[4]
        heads.append((round(l[0][3]), x0, clean(txt)))
    return halves(ppage.width, words, join_heads(heads))


def key(r):
    # pdfplumber decodes a line-break soft hyphen as "-" ("Alumi- num"); pymupdf's is removed by clean()
    # pdfplumber drops the raised (R) / TM marks of the undated editions ("Slunky Hose Support"): compared without them,
    # the stored name is pass A's text with the marks
    return tuple(re.sub(r"(?<=[a-z])-\s+(?=[a-z])", "", x).replace(" ", "").replace("\u00ae", "").replace("\u2122", "")
                 for x in r)


def index_numbers(page):
    t = page.get_text()
    top = " ".join(t.split("\n")[:3])
    dotted = re.search(r"\bINDEX\b", top) and t.count(" .  .  . ") + t.count(". . . .") > 20
    if ("Part#" not in t or "Page#" not in t) and not dotted:  # undated editions: "100 INDEX" + dot leaders
        return set()
    return {w[4] for w in page.get_text("words") if PN.match(w[4])}


def main(pdf, outp, title=TITLE):
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    keep, diffs, conflicts, index = [], [], [], set()
    seen = {}
    for i, p in enumerate(d):
        idx = index_numbers(p)
        if idx:
            index |= idx
            continue
        a, b = pass_a(p), pass_b(pl.pages[i])
        sa, sb = {key(x) for x in a}, {key(x) for x in b}
        diffs += [{"page": i + 1, "only_a": x} for x in a if key(x) not in sb]
        diffs += [{"page": i + 1, "only_b": x} for x in b if key(x) not in sa]
        for num, head, desc in a:
            if key((num, head, desc)) not in sb:
                continue
            name = f"{head} - {desc}" if head else desc
            if num in seen and seen[num] != name:
                conflicts.append({"page": i + 1, "number": num, "name": name, "first": seen[num]})
                continue
            if num in seen:
                continue
            seen[num] = name
            keep.append((i + 1, num, name))
    bad = {c["number"] for c in conflicts}
    keep = [k for k in keep if k[1] not in bad]
    lines = [f"{pg}|{n}|{num}|{name.replace('|', '/')}|0" for n, (pg, num, name) in enumerate(keep, 1)]
    read = {k[1] for k in keep}
    out = {"doc": sha, "pages": d.page_count, "agree": bool(keep), "diffs": diffs, "rows_total": len(keep),
           "conflicts": conflicts, "index_not_read": sorted(index - read - bad),
           "read_not_in_index": sorted(read - index) if index else [],
           "sections": {"0": title}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(keep), "diffs": len(diffs), "conflicts": len(conflicts),
                      "index": len(index), "index_not_read": len(out["index_not_read"]),
                      "read_not_in_index": len(out["read_not_in_index"])}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))

"""AL-KO Vehicle Technology catalogue (2014 export edition): axle "Range Overview" matrices.

Layout (one table per page, pdf split pp 109-144 = printed pp 109-144):

    Axle PLUS braked                     <- page title (~24 pt)
    900 kg, 100x4                        <- subtitle (~16 pt)
    Range Overview
    |        |    | Single Axle         | Tandem axle                                |
    |        |    |                     | Front Axle          | Rear axle            |
    |        |    | Wheel bolts         | Wheel bolts         | Wheel bolts          |
    |        |    | Spherical | Conical | Spherical | Conical | Spherical | Conical  |
    | OHF    | BC | Axle      | Axle    | ...                                      | kg | ...
    | in mm  |in mm| complete | complete|
    | 1250   | 800| 200 150 01| 200 150 02 | ...

Header labels are left-aligned at the first column of the group they span (centred labels are padded with
leading spaces in the text layer, so a span's x0 is the group's first column). For every part-number column
the header stack is, per header line, the label whose x0 is the largest one at or left of the column's x0.
One-character labels (a stray "v" glyph) are dropped. Data rows: first cell = OHF (3-4 digits) in the OHF
column, second = BC; every cell further right that is one AL-KO number ("200 150 01", "244 009",
"1 222 364") is a row: description = "<title> <subtitle>; <header stack>; OHF <n> mm; BC <n> mm".

Pass A = pymupdf spans, pass B = pdfplumber words (keep_blank_chars, so padded labels keep their x0);
a row is kept only when both passes give the same (number, description). Every kept number is then
re-read by tesseract from the rendered page (400 dpi crop, digits only) and must be identical.
The header stacks must still be checked against the page image (one check per page covers every row).

usage: python3 -I alko_axle_matrix.py <pdf> <out.json> [first_printed_page]
"""
import json
import re
import sys

NUM = re.compile(r"^(?:\d{3} \d{3}(?: \d{2})?|\d \d{3} \d{3})$")
DIM = re.compile(r"^\d{3,4}$")


def lines_of(items, tol=2.0):
    lines = {}
    for it in sorted(items, key=lambda t: (t[0], t[1])):
        k = next((kk for kk in lines if abs(kk - it[0]) < tol), None)
        lines.setdefault(it[0] if k is None else k, []).append(it)
    for k in lines:
        lines[k].sort(key=lambda t: t[1])
    return [lines[k] for k in sorted(lines)]


def separators(page, band_top):
    """White vertical rules in the header band that are not covered by a later dark fill (a merged header cell
    is drawn over the rules it spans). Returns [(x, y0, y1)]."""
    if band_top is None:
        return []
    dr = page.get_drawings()
    dark = [(k, d["rect"]) for k, d in enumerate(dr) if d.get("fill") and max(d["fill"]) < 0.5]
    out = []
    for k, d in enumerate(dr):
        r = d["rect"]
        white = (d.get("color") and min(d["color"]) > 0.9 and d["type"] in ("s", "fs")) or \
                (d.get("fill") and min(d["fill"]) > 0.9 and r.width < 4)
        if not white or r.width > 4 or r.height < 5 or r.y1 < band_top - 1:
            continue
        x = (r.x0 + r.x1) / 2
        if any(j > k and q.x0 - 1.5 <= x <= q.x1 + 1.5 and q.y0 - 1.5 <= r.y0 and r.y1 <= q.y1 + 1.5 for j, q in dark):
            continue
        out.append((x, r.y0, r.y1))
    return out


def read_page(items, band_top=None, seps=(), visible=None):
    """items: (baseline, x0, x1, text, size, bbox, visible_x0). band_top: top of the dark header band (labels
    above it are white text on the white page, i.e. not printed). Returns (title, rows, columns)."""
    # the rotated section tab on the page edge ("Axles", x > 556) would split the data rows
    items = [t for t in items if 30 <= t[1] <= 556]
    big = [t for t in items if t[4] >= 20 and t[0] < 140 and not t[3].strip().isdigit()]
    sub = [t for t in items if 13 <= t[4] < 20 and t[0] < 170]
    if not big:
        return None, [], {}
    ty = min(t[0] for t in big)
    title = " ".join(t[3].strip() for t in sorted(big, key=lambda t: (round(t[0]), t[1])) if abs(t[0] - ty) < 3)
    subs = [t for t in sub if 0 < t[0] - ty < 40]
    if subs:
        sy = min(t[0] for t in subs)
        title += " " + " ".join(t[3].strip() for t in sorted(subs, key=lambda t: t[1]) if abs(t[0] - sy) < 3)
    title = re.sub(r"\s+", " ", title).strip()
    lns = lines_of(items)
    # header bottom line: "OHF" + "BC"
    ohfs = [i for i, ln in enumerate(lns) if {"OHF", "BC"} <= {t[3].strip() for t in ln}]
    ro = next((i for i in range(ohfs[0], -1, -1) if any(t[3].strip().lower() == "range overview" for t in lns[i])), None) \
        if ohfs else None
    if ro is None:
        return title, [], {}
    out, stacks, start = [], {}, ro + 1
    for k, ohf in enumerate(ohfs):
        if ohf < start:
            continue
        ohf_x = next(t[1] for t in lns[ohf] if t[3].strip() == "OHF")
        bc_x = next(t[1] for t in lns[ohf] if t[3].strip() == "BC")
        # data rows
        rows, colx = [], set()
        j = ohf + 1
        header_end = None
        while j < len(lns):
            ln = [t for t in lns[j] if t[3].strip()]
            if ln and DIM.match(ln[0][3].strip()) and abs(ln[0][1] - ohf_x) < 4 and len(ln) > 2 \
                    and DIM.match(ln[1][3].strip()) and abs(ln[1][1] - bc_x) < 6:
                if header_end is None:
                    header_end = j
                rows.append(ln)
                for t in ln[2:]:
                    if NUM.match(re.sub(r"\s+", " ", t[3].strip())):
                        colx.add(round(t[1]))
            elif header_end is not None:
                break
            j += 1
        if not rows:
            continue
        cols = []
        for x in sorted(colx):
            if cols and x - cols[-1][-1] <= 3:
                cols[-1].append(x)
            else:
                cols.append([x])
        cols = [min(c) for c in cols]
        header = [[t for t in ln if (band_top is None or t[5][1] >= band_top - 1) and (visible is None or visible(t[5]))
                   and len(re.sub(r"[^A-Za-z0-9]", "", t[3])) >= 2 and t[3].strip() not in ("OHF", "BC", "in mm")]
                  for ln in lns[start:header_end]]
        # a label printed entirely over the OHF / BC columns names the table (axle type "B 3000-2")
        tlabel = " ".join(re.sub(r"\s+", " ", t[3]).strip() for ln in header for t in ln if t[2] < cols[0] - 2)
        for ci, cx in enumerate(cols):
            nx = cols[ci + 1] if ci + 1 < len(cols) else cx + 60
            parts = []
            for ln in header:
                cand = [t for t in ln if t[2] >= cols[0] - 2
                        and (t[1] <= cx + 4 or cx - 4 <= t[6] < nx - 4)
                        and not any(t[1] + 2 < sx < cx - 1 and sy0 - 1 <= (t[5][1] + t[5][3]) / 2 <= sy1 + 1
                                    for sx, sy0, sy1 in seps)]
                if not cand:
                    continue
                t = max(cand, key=lambda t: t[1])
                parts.append((t[0], t[1], re.sub(r"\s+", " ", t[3]).strip()))
            stacks[f"{k}:{cx}"] = ((tlabel + "; ") if tlabel else "") + " ".join(p[2] for p in parts)
        for ln in rows:
            o, b = ln[0][3].strip(), ln[1][3].strip()
            for t in ln[2:]:
                cell = re.sub(r"\s+", " ", t[3].strip())
                if not NUM.match(cell):
                    continue
                cx = min(cols, key=lambda c: abs(c - t[1]))
                if abs(cx - t[1]) > 4:
                    continue
                desc = f"{title}; {stacks[f'{k}:{cx}']}; OHF {o} mm; BC {b} mm"
                out.append({"printed": cell, "number": cell.replace(" ", ""), "description": desc, "col": cx,
                            "num_bbox": list(t[5])})
        start = j
    return title, out, stacks


def items_a(page):
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if "".join(c["c"] for c in s["chars"]).strip():
                    vis = next((c["bbox"][0] for c in s["chars"] if c["c"].strip()), s["bbox"][0])
                    txt = "".join(c["c"] for c in s["chars"])
                    out.append((s["origin"][1], s["bbox"][0], s["bbox"][2], txt, s["size"], list(s["bbox"]), vis))
    return out


def items_b(pl_page):
    words = pl_page.dedupe_chars().extract_words(keep_blank_chars=True, x_tolerance=3, extra_attrs=["size"], return_chars=True)
    return [(w["bottom"] - 2.0, w["x0"], w["x1"], w["text"], w["size"], [w["x0"], w["top"], w["x1"], w["bottom"]],
             next((c["x0"] for c in w["chars"] if c["text"].strip()), w["x0"]))
            for w in words if w["text"].strip()]


def norm(s):
    return re.sub(r"\s+", "", s).lower()


def case_from(a, b):
    """a's text and spacing with b's letter case (b = pdfplumber: the page title font maps small caps differently)."""
    bs = [c for c in b if not c.isspace()]
    out, k = [], 0
    for c in a:
        if c.isspace():
            out.append(c)
            continue
        out.append(bs[k] if k < len(bs) and bs[k].lower() == c.lower() else c)
        k += 1
    return "".join(out)


def main():
    import hashlib
    import io
    import pdfplumber
    import pymupdf
    import pytesseract
    from PIL import Image
    pdf, outp = sys.argv[1], sys.argv[2]
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, fail, dis, pages = [], [], [], {}
    for i, page in enumerate(d):
        dark = [dr["rect"] for dr in page.get_drawings() if dr.get("fill") and max(dr["fill"]) < 0.5
                and dr["rect"].width > 300 and dr["rect"].height > 30]
        ro_y = [w[1] for w in page.get_text("words") if w[4].lower() == "range"]
        band = min((r.y0 for r in dark if ro_y and r.y0 > min(ro_y)), default=None)
        seps = separators(page, band)
        vimg = Image.open(io.BytesIO(page.get_pixmap(dpi=150, colorspace=pymupdf.csGRAY).tobytes("png")))

        def visible(bb, vimg=vimg):
            # header text is white on the dark band: a printed label has both light and dark pixels in its box;
            # text hidden under a clip path or white on white renders as a plain area
            k = 150 / 72
            c = vimg.crop((int(bb[0] * k), int(bb[1] * k), int(bb[2] * k) + 1, int(bb[3] * k) + 1))
            px = list(c.getdata())
            if not px:
                return False
            light = sum(1 for v in px if v > 200) / len(px)
            dark = sum(1 for v in px if v < 120) / len(px)
            return light > 0.05 and dark > 0.25
        ta, a, sa = read_page(items_a(page), band, seps, visible)
        tb, b, sb = read_page(items_b(pl.pages[i]), band, seps, visible)
        if not a and not b:
            continue
        pages[first + i] = {"band_top": band, "title_a": ta, "title_b": tb, "stacks_a": {str(k): v for k, v in sa.items()},
                            "stacks_b": {str(k): v for k, v in sb.items()}, "rows_a": len(a), "rows_b": len(b)}
        kb = {(r["number"], norm(r["description"])): r["description"] for r in b}
        ka = {(r["number"], norm(r["description"])) for r in a}
        scale = 400 / 72
        pix = page.get_pixmap(dpi=400, colorspace=pymupdf.csGRAY)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        for r in a:
            key = (r["number"], norm(r["description"]))
            if key not in kb:
                dis.append({"page": i + 1, "printed_page": first + i, "number": r["number"], "description": r["description"], "pass": "A only"})
                continue
            x0, y0, x1, y1 = r["num_bbox"]
            c = img.crop((int((x0 - 1.5) * scale), int((y0 - 1) * scale), int((x1 + 1.5) * scale), int((y1 + 1) * scale)))
            got = re.sub(r"\D", "", pytesseract.image_to_string(c, config="--psm 7 -c tessedit_char_whitelist=0123456789").strip())
            row = {"page": i + 1, "printed_page": first + i, "number": r["number"], "printed": r["printed"],
                   "name": case_from(r["description"], kb[key]), "ocr_number": got}
            (agreed if got == r["number"] else fail).append(row)
        for k in set(kb) - ka:
            dis.append({"page": i + 1, "printed_page": first + i, "number": k[0], "description": k[1], "pass": "B only"})
    json.dump({"doc": sha, "pages": d.page_count, "tables": pages, "agreed": agreed, "ocr_fail": fail, "disagreed": dis},
              open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "agreed", len(agreed), "ocr_fail", len(fail), "disagreed", len(dis))


if __name__ == "__main__":
    main()

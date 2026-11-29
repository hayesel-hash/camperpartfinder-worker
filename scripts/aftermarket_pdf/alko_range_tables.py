"""AL-KO Vehicle Technology catalogue (2014 export edition): "Range Overview" tables keyed by Part No.

Layout (one or more per page):

    AE VKT 90S/3 with AK 160                                   <- bold table title
    Part No. | Type | Total trailer | Nose load | ...          <- bold header, may wrap over 2-4 lines
             |      | weight        | permitted |
    249 268  | 90S/3| 750 - 1000    | 75        | ...          <- data rows, AL-KO number in the first column

Only tables whose FIRST column is "Part No." are read, and only data rows whose first cell is exactly one
AL-KO number (groups of three digits, "1 225 331"). The description is the table title plus the first
six columns that have a printed value (a column whose cell wraps onto a second line is left out), as "label: value" (labels joined from the wrapped header lines).
Axle matrices (variant numbers spread over several columns) and tables keyed by type are not read.

Pass A = pymupdf spans, pass B = pdfplumber words; a row is kept only when both passes give the same
(number, description). Every kept row is then re-read from the rendered page (tesseract on the number crop
and the title crop), as in alko_part_no_cards.py.

usage: python3 -I alko_range_tables.py <pdf> <out.json> [first_printed_page]
"""
import difflib
import json
import re
import sys

MAXVALS = 6
NUM = re.compile(r"^(?:\d{1,3}(?: \d{3}){1,2}(?: \d{2})?|\d{6,7})$")


def letters(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def tables_from(items):
    """items: list of (baseline, x0, x1, text, bold, bbox). Returns rows."""
    items = sorted(items, key=lambda t: (round(t[0]), t[1]))
    lines = {}
    for it in items:
        k = None
        for kk in lines:
            if abs(kk - it[0]) < 2.0:
                k = kk
                break
        lines.setdefault(it[0] if k is None else k, []).append(it)
    ys = sorted(lines)
    for y in ys:
        lines[y].sort(key=lambda t: t[1])
    out = []
    for yi, y in enumerate(ys):
        ln = lines[y]
        for ci, it in enumerate(ln):
            if not (it[4] and it[3] == "Part No."):
                continue
            hdr_right = [t for t in ln if t[4] and t[1] > it[2] + 3]
            if len(hdr_right) < 2:
                continue  # a card label, not a table header
            # title: bold line(s) directly above, same x
            tl = [yy for yy in ys if 8 <= y - yy <= 20 and any(abs(t[1] - it[1]) < 6 and t[4] for t in lines[yy])]
            if len(tl) != 1:
                continue
            tline = [t for t in lines[tl[0]] if t[4] and t[1] < it[1] + 300]
            if not tline or abs(tline[0][1] - it[1]) >= 6:
                continue
            title = " ".join(t[3] for t in tline).strip()
            # header block: following lines that are all bold and lie within 18 pt of each other
            cols = [[t[1], [t[3]]] for t in ln if t[4] and t[1] >= it[1] - 2]
            last = y
            j = yi + 1
            while j < len(ys) and ys[j] - last <= 18 and all(t[4] for t in lines[ys[j]] if t[1] >= it[1] - 2 and t[1] < cols[-1][0] + 60):
                for t in lines[ys[j]]:
                    if t[1] < it[1] - 2:
                        continue
                    best = min(cols, key=lambda c: abs(c[0] - t[1]))
                    if abs(best[0] - t[1]) <= 8:
                        best[1].append(t[3])
                    else:
                        cols.append([t[1], [t[3]]]); cols.sort(key=lambda c: c[0])
                last = ys[j]
                j += 1
            labels = [(c[0], " ".join(c[1])) for c in cols]
            # data rows
            while j < len(ys) and ys[j] - last <= 26:
                row = [t for t in lines[ys[j]] if t[1] >= it[1] - 4 and t[1] < labels[-1][0] + 80]
                if row and not row[0][4] and row[0][1] > it[1] + 20 and ys[j] - last <= 18:
                    last = ys[j]  # continuation line of a wrapped cell ("2.500 -" / "3.500"): its values are not read
                    j += 1
                    continue
                if not row or row[0][4] or abs(row[0][1] - it[1]) > 4:
                    break
                cell = re.sub(r"\s+", " ", row[0][3]).strip()
                if not NUM.match(cell):
                    break
                # columns whose cell wraps onto the following continuation line(s) are left out
                wrapped = []
                k, lk = j + 1, ys[j]
                while k < len(ys) and ys[k] - lk <= 18:
                    cont = [t for t in lines[ys[k]] if t[1] >= it[1] - 4 and t[1] < labels[-1][0] + 80]
                    if not cont or cont[0][4] or cont[0][1] <= it[1] + 20:
                        break
                    wrapped += [t[1] for t in cont]
                    lk = ys[k]
                    k += 1
                vals = []
                for t in row[1:]:
                    best = min(labels[1:], key=lambda c: abs(c[0] - t[1]))
                    if any(abs(w - t[1]) <= 8 for w in wrapped):
                        continue
                    if abs(best[0] - t[1]) <= 8 and t[3].strip() not in ("", "-"):
                        vals.append(f"{best[1]}: {re.sub(r'  +', ' ', t[3].strip())}")
                desc = title + ("; " + "; ".join(vals[:MAXVALS]) if vals else "")
                out.append({"printed": cell, "number": cell.replace(" ", ""), "title": title, "description": desc,
                            "num_bbox": row[0][5], "title_bbox": [tline[0][5][0], tline[0][5][1], tline[-1][5][2], tline[-1][5][3]]})
                last = ys[j]
                j += 1
    return out


def items_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    out.append((s["origin"][1], s["bbox"][0], s["bbox"][2], s["text"].strip(), "Bold" in s["font"], list(s["bbox"])))
    return out


def items_b(pl_page):
    words = pl_page.extract_words(extra_attrs=["fontname"], x_tolerance=1.5)
    words.sort(key=lambda w: (round(w["bottom"]), w["x0"]))
    out = []
    for w in words:
        bold = "Bold" in w["fontname"]
        if out and abs(out[-1][0] - w["bottom"]) < 1 and w["x0"] - out[-1][2] < 4.5 and out[-1][4] == bold:
            p = out[-1]
            out[-1] = (p[0], p[1], w["x1"], p[3] + " " + w["text"], bold, [p[5][0], p[5][1], w["x1"], w["bottom"]])
        else:
            out.append((w["bottom"], w["x0"], w["x1"], w["text"], bold, [w["x0"], w["top"], w["x1"], w["bottom"]]))
    return out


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
    agreed, fail, dis = [], [], []

    def crop(page, b, psm, wl=None):
        r = pymupdf.Rect(b[0] - 1.5, b[1] - 1.5, b[2] + 1.5, b[3] + 1.5)
        img = Image.open(io.BytesIO(page.get_pixmap(dpi=400, clip=r, colorspace=pymupdf.csGRAY).tobytes("png")))
        cfg = f"--psm {psm}" + (f" -c tessedit_char_whitelist={wl}" if wl else "")
        return pytesseract.image_to_string(img, config=cfg).strip()
    for i, page in enumerate(d):
        a = tables_from(items_a(page))
        b = tables_from(items_b(pl.pages[i]))
        kb = {(r["number"], r["description"]) for r in b}
        ka = {(r["number"], r["description"]) for r in a}
        for r in a:
            if (r["number"], r["description"]) not in kb:
                dis.append({"page": i + 1, "printed_page": first + i, "number": r["number"], "description": r["description"], "pass": "A only"})
                continue
            got = re.sub(r"\D", "", crop(page, r["num_bbox"], 7, "0123456789"))
            gt = crop(page, r["title_bbox"], 7)
            sim = difflib.SequenceMatcher(None, letters(gt), letters(r["title"])).ratio()
            row = {"page": i + 1, "printed_page": first + i, "number": r["number"], "printed": r["printed"],
                   "name": r["description"], "ocr_number": got, "ocr_title": gt, "title_similarity": round(sim, 3)}
            (agreed if got == r["number"] and sim >= 0.85 else fail).append(row)
        for k in kb - ka:
            dis.append({"page": i + 1, "printed_page": first + i, "number": k[0], "description": k[1], "pass": "B only"})
    json.dump({"doc": sha, "pages": d.page_count, "agreed": agreed, "ocr_fail": fail, "disagreed": dis},
              open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "agreed", len(agreed), "ocr_fail", len(fail), "disagreed", len(dis))


if __name__ == "__main__":
    main()

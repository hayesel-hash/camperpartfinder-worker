"""AL-KO Vehicle Technology catalogue (2014 export edition): Range Overview tables whose first text column is
"Design / Part No." - the design name is printed on one or two lines and the AL-KO number on the line below it, in the
same cell (e.g. printed p165 shock absorbers):

    Shock absorber                                              <- bold band title (white on grey)
    Design    | for AL-KO axles | Single axle | ... | Colour     <- bold header, labels stacked over 2-3 lines
    Part No.  | trailing link   |             |     |
              | tilted shaft    | up to       |     |
    Octagon PLUS | Tailing link and | 900 kg | 1600 kg | green | yes | yes | 1,3 | 350
    244 084      | tilted shaft     |
    Octagon
    COMPACT
    244 087

A row is the design-name lines plus the number line that closes them; the number must be exactly one AL-KO number
(groups of three digits, "1 211 502"). Values are read from every labelled column between the row's first line and its
number line (a cell that wraps is joined, as printed: "Tailing link and tilted shaft"); columns with no printed label
(pictogram columns) are not read. Description = band title + design name, then "label: value" for each labelled column.

Pass A = pymupdf spans, pass B = pdfplumber words; a row is kept only when both passes give the same (number,
description); every kept number is re-read by tesseract from the 400 dpi render.

usage: python3 -I alko_design_part_tables.py <pdf> <out.json> [first_printed_page]
"""
import json
import re
import sys

NUM = re.compile(r"^\d{1,3}(?: \d{3}){1,2}(?: \d{2})?$")


def lines_of(items):
    lines = {}
    for it in sorted(items, key=lambda t: (t[0], t[1])):
        k = next((y for y in lines if abs(y - it[0]) < 2.0), it[0])
        lines.setdefault(k, []).append(it)
    for y in lines:
        lines[y].sort(key=lambda t: t[1])
    return lines


def tables_from(items):
    """items: (baseline, x0, x1, text, bold, bbox)."""
    lines = lines_of(items)
    ys = sorted(lines)
    out = []
    for yi, y in enumerate(ys):
        for d in lines[y]:
            if not (d[4] and d[3].strip() == "Design"):
                continue
            nxt = [t for yy in ys if 8 <= yy - y <= 18 for t in lines[yy] if t[4] and abs(t[1] - d[1]) < 3]
            if not nxt or nxt[0][3].strip() != "Part No.":
                continue
            title = [t for yy in ys if 8 <= y - yy <= 20 for t in lines[yy] if t[4] and t[1] <= d[1] + 2]
            if len(title) != 1:
                continue
            title_t = title[0][3].strip()
            # header block: bold lines from y down while within 18 pt
            hdr, last, j = [], y, yi
            while j < len(ys) and ys[j] - last <= 18 and any(t[4] for t in lines[ys[j]] if t[1] >= d[1] - 2):
                hdr += [t for t in lines[ys[j]] if t[4] and t[1] >= d[1] - 2]
                last = ys[j]
                j += 1
            cols = []
            for t in sorted(hdr, key=lambda t: (t[1], t[0])):
                c = next((c for c in cols if abs(c[0] - t[1]) <= 3), None)
                if c is None:
                    cols.append([t[1], [(t[0], t[3].strip())]])
                else:
                    c[1].append((t[0], t[3].strip()))
            cols.sort(key=lambda c: c[0])
            labels = [(c[0], " ".join(s for _, s in sorted(c[1]))) for c in cols if abs(c[0] - d[1]) > 3]
            # data rows
            name, first, k = [], None, j
            while k < len(ys) and ys[k] - last <= 30:
                # the rotated section tab on the page edge ("Axles") is not part of the table
                ln = [t for t in lines[ys[k]] if d[1] - 3 <= t[1] < labels[-1][0] + 80]
                if not ln:
                    k += 1
                    continue
                if any(t[4] for t in ln):
                    break
                cell = [t for t in ln if abs(t[1] - d[1]) < 3]
                if cell:
                    txt = re.sub(r"\s+", " ", cell[0][3]).strip()
                    if NUM.match(txt):
                        if not name:
                            break
                        vals = []
                        for li, (lx, lab) in enumerate(labels):
                            # a value belongs to the column whose label starts at or left of it (cells padded with
                            # leading spaces start further right in pdfplumber than in pymupdf: "  900 kg")
                            hi = labels[li + 1][0] - 3 if li + 1 < len(labels) else lx + 40
                            ws = [t for yy in ys if first - 1 <= yy <= ys[k] + 1 for t in lines[yy]
                                  if lx - 3 <= t[1] < hi and not t[4]]
                            v = re.sub(r"\s+", " ", " ".join(t[3] for t in sorted(ws, key=lambda t: t[0]))).strip()
                            if v and v not in ("-", "–"):
                                vals.append(f"{lab}: {v}")
                        desc = f"{title_t} {' '.join(name)}" + ("; " + "; ".join(vals) if vals else "")
                        out.append({"printed": txt, "number": txt.replace(" ", ""), "description": desc,
                                    "num_bbox": cell[0][5]})
                        name, first = [], None
                    else:
                        if first is None:
                            first = ys[k]
                        name.append(txt)
                last = ys[k]
                k += 1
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
        # merge only with the word directly to the left: words are sorted by rounded bottom, so a word 0.6 pt lower
        # ("62" at 693.0 after "200" at 692.4) can come after the line's last word and must not be glued onto it
        if out and abs(out[-1][0] - w["bottom"]) < 1 and -1 < w["x0"] - out[-1][2] < 4.5 and out[-1][4] == bold:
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
    for i, page in enumerate(d):
        a = tables_from(items_a(page))
        b = tables_from(items_b(pl.pages[i]))
        kb = {(r["number"], r["description"]) for r in b}
        ka = {(r["number"], r["description"]) for r in a}
        for r in a:
            if (r["number"], r["description"]) not in kb:
                dis.append({"page": i + 1, "printed_page": first + i, "number": r["number"], "description": r["description"], "pass": "A only"})
                continue
            bb = r["num_bbox"]
            img = Image.open(io.BytesIO(page.get_pixmap(dpi=400, clip=pymupdf.Rect(bb[0] - 1.5, bb[1] - 1.5, bb[2] + 1.5, bb[3] + 1.5),
                                                        colorspace=pymupdf.csGRAY).tobytes("png")))
            got = re.sub(r"\D", "", pytesseract.image_to_string(img, config="--psm 7 -c tessedit_char_whitelist=0123456789"))
            row = {"page": i + 1, "printed_page": first + i, "number": r["number"], "printed": r["printed"],
                   "name": r["description"], "ocr_number": got}
            (agreed if got == r["number"] else fail).append(row)
        for k in kb - ka:
            dis.append({"page": i + 1, "printed_page": first + i, "number": k[0], "description": k[1], "pass": "B only"})
    json.dump({"doc": sha, "pages": d.page_count, "agreed": agreed, "ocr_fail": fail, "disagreed": dis},
              open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "agreed", len(agreed), "ocr_fail", len(fail), "disagreed", len(dis))


if __name__ == "__main__":
    main()

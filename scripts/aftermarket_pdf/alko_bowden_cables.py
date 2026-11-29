"""AL-KO Vehicle Technology catalogue (2014 export edition): "Profi Longlife Bowden Cables" range overview (printed p170).

Layout: two tables side by side under the page title "Profi Longlife Bowden Cables / for wheel brakes 3062 / 3081 /
1636 G / 1637 / 2051 / 2361":

    | Quick assembly 1636G, 1637, 2051, 2361               |  | Normal fitting 3062, 3081                                     |
    | Mount mm | without  | Sheath | Cable |                 |  | Mount mm | with     | without  | Sheath | Cable |
    | Dim. C   | fixing   | H      | S     |                 |  | Dim. C   | fixing   | fixing   | H      | S     |
    | from to  | material | mm     | mm    |                 |  | from to  | material | material | mm     | mm    |
    | Single                                               |  | Single                                                        |
    | bis 940  | 247 281  | 350    | 546   | 20              |  | bis 1310 | 246 489  | 241 106  | 500    | 760   |

The same cable is listed under several mounting ranges (single axle, tandem front, tandem rear): the mounting
dimension C is fitment and is not stored. Description = page title + subtitle; table title; the number column's
header ("with fixing material" / "without fixing material"); "Sheath H <n> mm; Cable S <n> mm". A number whose
rows give different sheath / cable lengths is not loaded. The right-hand table title is printed in a font whose
text layer is unusable ("0ormal fitting 30\\x18\\x14\\x0e 30\\x1a\\x13"): its title is read by tesseract from the page
image and used only if it shows "Normal fitting" followed by brake numbers and the readable characters of the text
layer agree with it; otherwise that table is not read.

Pass A = pymupdf spans, pass B = pdfplumber words; rows kept when both agree; every number re-read by tesseract
(400 dpi crop).

usage: python3 -I alko_bowden_cables.py <pdf> <out.json> <pdf_page_1based> [first_printed_page]
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("alko_axle_matrix", os.path.join(HERE, "alko_axle_matrix.py"))
am = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(am)
NUM = re.compile(r"^\d{3} \d{3}$")
LEN = re.compile(r"^\d{3,4}$")


def clean(s):
    return re.sub(r"\s+", " ", s).strip()


def read(items, ocr_title=None):
    items = [t for t in items if t[3].strip()]
    big = sorted([t for t in items if t[4] >= 20 and t[0] < 140], key=lambda t: t[1])
    sub = sorted([t for t in items if 13 <= t[4] < 20 and t[0] < 170], key=lambda t: t[1])
    title = clean(" ".join(t[3] for t in big) + " " + " ".join(t[3] for t in sub))
    lns = am.lines_of(items)
    hi = next((i for i, ln in enumerate(lns) if sum(1 for t in ln if t[3].strip().lower() == "sheath") == 2), None)
    if hi is None:
        return title, []
    # table titles: the line above the header line; table split = x of the second "Mount" label
    mounts = sorted(t[1] for t in lns[hi] if t[3].strip().lower().startswith("mount"))
    split = mounts[1] - 5
    ttl = {0: clean(" ".join(t[3] for t in lns[hi - 1] if t[1] < split)),
           1: clean(" ".join(t[3] for t in lns[hi - 1] if t[1] >= split))}
    if not re.fullmatch(r"Quick assembly [0-9G, ]+", ttl[0], re.I):
        return title, []
    readable = re.sub(r"[^a-z ]", "", ttl[1].lower())
    if ocr_title and "ormal fitting" in readable and re.fullmatch(r"Normal fitting \d{4}, \d{4}", ocr_title):
        ttl[1] = ocr_title
    else:
        ttl[1] = None
    hdr = lns[hi:hi + 3]
    out = []
    for side in (0, 1):
        if ttl[side] is None:
            continue
        lo, hi_x = (0, split) if side == 0 else (split, 600)
        labs = sorted({round(t[1]) for t in hdr[0] if lo <= t[1] < hi_x}, key=float)
        colname = {}
        for x in labs:
            colname[x] = clean(" ".join(t[3] for ln in hdr for t in ln if abs(t[1] - x) < 3))
        numcols = [x for x in labs if colname[x].lower().endswith("fixing material")]
        hx = next(x for x in labs if colname[x].lower().startswith("sheath"))
        sx = next(x for x in labs if colname[x].lower().startswith("cable"))
        for ln in lns[hi + 3:]:
            cells = [t for t in ln if lo <= t[1] < hi_x]
            hcell = [t for t in cells if abs(t[1] - hx) < 6]
            scell = [t for t in cells if abs(t[1] - sx) < 6]
            if len(hcell) != 1 or len(scell) != 1 or not LEN.match(hcell[0][3].strip()) or not LEN.match(scell[0][3].strip()):
                continue
            for cx in numcols:
                nc = [t for t in cells if abs(t[1] - cx) < 6]
                if len(nc) != 1 or not NUM.match(clean(nc[0][3])):
                    continue
                desc = (f"{title}; {ttl[side]}; {colname[cx]}; Sheath H {hcell[0][3].strip()} mm; "
                        f"Cable S {scell[0][3].strip()} mm")
                out.append({"number": clean(nc[0][3]).replace(" ", ""), "printed": clean(nc[0][3]),
                            "description": desc, "num_bbox": list(nc[0][5])})
    return title, out


def main():
    import hashlib
    import io
    import pdfplumber
    import pymupdf
    import pytesseract
    from PIL import Image
    pdf, outp, pno = sys.argv[1], sys.argv[2], int(sys.argv[3])
    first = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d = pymupdf.open(pdf)
    page = d[pno - 1]
    img = Image.open(io.BytesIO(page.get_pixmap(dpi=400, colorspace=pymupdf.csGRAY).tobytes("png")))
    sc = 400 / 72
    # OCR of the right-hand table title (white on dark: invert)
    tl = [w for w in page.get_text("words") if w[3] < 475 and w[1] > 455 and w[0] > 300]
    ocr_title = None
    if tl:
        x0, y0, x1, y1 = min(w[0] for w in tl), min(w[1] for w in tl), max(w[2] for w in tl) + 30, max(w[3] for w in tl)
        from PIL import ImageOps
        c = ImageOps.invert(img.crop((int((x0 - 2) * sc), int((y0 - 2) * sc), int((x1 + 2) * sc), int((y1 + 2) * sc))))
        ocr_title = clean(pytesseract.image_to_string(c, config="--psm 7"))
    ta, a = read(am.items_a(page), ocr_title)
    tb, b = read(am.items_b(pdfplumber.open(pdf).pages[pno - 1]), ocr_title)
    kb = {(r["number"], am.norm(r["description"])) for r in b}
    agreed, fail, dis = [], [], []
    for r in a:
        if (r["number"], am.norm(r["description"])) not in kb:
            dis.append(dict(r, passes="A only"))
            continue
        x0, y0, x1, y1 = r["num_bbox"]
        c = img.crop((int((x0 - 1.5) * sc), int((y0 - 1) * sc), int((x1 + 1.5) * sc), int((y1 + 1) * sc)))
        got = re.sub(r"\D", "", pytesseract.image_to_string(c, config="--psm 7 -c tessedit_char_whitelist=0123456789"))
        row = {"page": pno, "printed_page": first + pno - 1, "number": r["number"], "printed": r["printed"],
               "name": r["description"], "ocr_number": got}
        (agreed if got == r["number"] else fail).append(row)
    ka = {(r["number"], am.norm(r["description"])) for r in a}
    dis += [{"number": n, "description": dsc, "passes": "B only"} for n, dsc in kb - ka]
    names = {}
    for r in agreed + fail:
        names.setdefault(r["number"], set()).add(am.norm(r["name"]))
    conflicts = sorted(n for n, s in names.items() if len(s) > 1)
    keep, seen = [], set()
    for r in agreed:
        if r["number"] in conflicts or r["number"] in seen:
            continue
        seen.add(r["number"])
        keep.append(r)
    json.dump({"doc": sha, "pages": d.page_count, "title_a": ta, "title_b": tb, "ocr_title": ocr_title, "agreed": keep,
               "ocr_fail": fail, "disagreed": dis, "conflicts": conflicts}, open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "ocr_title", repr(ocr_title), "agreed", len(keep), "ocr_fail", len(fail), "disagreed", len(dis),
          "conflicts", conflicts)


if __name__ == "__main__":
    main()

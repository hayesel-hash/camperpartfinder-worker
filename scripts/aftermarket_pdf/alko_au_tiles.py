"""AL-KO Australia "Vehicle Technology Comprehensive Catalogue 2020" (LITALKOAUS00001): product / service-part tiles.

Layout (most product and service-parts pages, several tiles side by side):

    339010                                   <- AL-KO number, 12 pt RobotoCondensed-Light, alone on its line
    Magnet kit 10" oval, Skin pack.          <- description, 9 pt, same left edge, lines ~10.8 pt apart
    Also suits Dexter, Hayes
    Suits Left & Right Hand

A tile is the number line plus the following lines that start at the same x (within 3 pt), are smaller than
11.5 pt, do not start bold (spec lines such as "housing diameter: 45.2mm" or "W 45mm D 1/2"" end the description,
so a description can end on an unfinished phrase such as "Suits nominal" - kept as printed), and start at most 16 pt below the previous line. Product cards (jockey wheels,
stands, winches) print "code: JW200" under the number and the description further down under a "Description"
label: the description is then the lines under that label (up to "Specifications"), with "(code JW200)" added.

Held (never loaded): a tile whose description is empty or only a model code (WPM500, "code AS14"), a tile whose description carries another catalogue
number (e.g. "339255 Magnet only" under 339015 - a second part inside the tile), a number printed with two
different descriptions (unless every other description is contained in the longest one, which is then kept),
a tile tesseract does not confirm, and the 9 pt table cells (spec tables are a different layout, not read here).
Text such as "Also suits Dexter, Hayes" stays in the description as printed; it is AL-KO's wording, never
published as interchangeability.

Pass A = pymupdf dict lines, pass B = pdfplumber words (deduplicated chars) merged into lines. The PDF carries
hidden duplicate text objects (InDesign copies offset by ~1 pt across and ~11 pt down, clipped out of view;
pymupdf drops clipped text, pdfplumber does not), so pass B only takes description lines whose left edge is
within 0.6 pt of the number's. Hidden copies can still sit exactly under visible text in both passes (seen:
"5/8" UNF" in the text layer where the page shows "9/16" UNF"), so a tile is kept only when both passes give the
same (number, description) AND tesseract on the rendered page reads the same number, text at least 90% like each
description segment (letters and digits only) and exactly the same digits in each segment; everything else is
reported as held / disagreed.

usage: python3 -I alko_au_tiles.py <pdf> <out.json>
"""
import difflib
import hashlib
import io
import json
import re
import sys

NUM = re.compile(r"^\d{6}[A-Z]{0,4}\d?$")
ANYNUM = re.compile(r"(?<![\w.])\d{6}[A-Z]{0,4}\d?(?![\w.])")
LABEL = re.compile(r"^(code:?|description:?)\s*", re.I)


def letters(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def tiles(lines, xtol=3.0):
    """lines: list of dicts x0,y0,y1,text,size,bold. Returns list of (number, description, num_bbox, hold)."""
    seen, ls = set(), []
    for l in lines:
        k = (round(l["x0"]), round(l["y0"]), l["text"])
        if k in seen:
            continue
        seen.add(k)
        ls.append(l)
    ls.sort(key=lambda l: (l["y0"], l["x0"]))
    out = []
    for i, l in enumerate(ls):
        t = norm(l["text"])
        if not (NUM.match(t) and 11.9 <= l["size"] <= 13.0 and not l["bold"]):
            continue
        desc, last, dbox, cbox = [], l, None, None
        for m in ls[i + 1:]:
            if abs(m["x0"] - l["x0"]) > xtol:
                continue
            dy = m["y0"] - last["y0"]
            if dy < 4:
                continue  # same band
            if dy > 16 or m["size"] >= 11.5 or m["bold"]:
                break
            desc.append(norm(m["text"]))
            last = m
            b = [m["x0"], m["y0"], m["x1"], m["y1"]]
            dbox = b if dbox is None else [min(dbox[0], b[0]), min(dbox[1], b[1]), max(dbox[2], b[2]), max(dbox[3], b[3])]
        parts = []
        for dl in desc:
            lab = LABEL.match(dl)
            if lab:
                rest = dl[lab.end():].strip()
                if lab.group(1).lower().startswith("code") and rest:
                    parts.append("code " + rest)
                elif rest:
                    parts.append(rest)
                continue
            parts.append(dl)
        # product cards: "code: JW200" under the number, the description further down under a "Description" label
        card, nxt = [], None
        for m in ls[i + 1:]:
            if abs(m["x0"] - l["x0"]) > xtol or m["y0"] <= last["y0"]:
                continue
            if NUM.match(norm(m["text"])) and 11.9 <= m["size"] <= 13.0:
                break
            if norm(m["text"]).lower() == "description":
                nxt = m
                break
        if nxt is not None:
            last2 = nxt
            for m in ls[ls.index(nxt) + 1:]:
                if abs(m["x0"] - l["x0"]) > xtol:
                    continue
                dy = m["y0"] - last2["y0"]
                if dy < 4:
                    continue
                if dy > 16 or m["size"] >= 11.5 or m["bold"] or norm(m["text"]).lower().startswith("specification"):
                    break
                card.append(norm(m["text"]))
                last2 = m
                b = [m["x0"], m["y0"], m["x1"], m["y1"]]
                cbox = b if cbox is None else [min(cbox[0], b[0]), min(cbox[1], b[1]), max(cbox[2], b[2]), max(cbox[3], b[3])]
        if card:
            code = [p for p in parts if p.startswith("code ")]
            others = [p for p in parts if not p.startswith("code ")]
            parts = others + card + (["(" + code[0] + ")"] if code else [])
        d = norm(" ".join(parts))
        hold = None
        if not d:
            hold = "no description"
        elif d.startswith("code ") or " " not in d:
            hold = "model code only, no description"
        elif ANYNUM.search(d):
            hold = "description carries another catalogue number"
        elif re.search(r"(?:^|\s)\d(?:\s+\d){2,}(?:\s|$)", d):
            hold = "drawing callout digits inside the description"
        segs = []  # (printed text of the segment, bbox) for the page-image check
        if desc:
            segs.append((" ".join(desc), dbox))
        if card:
            segs.append((" ".join(card), cbox))
        out.append((t, d, [l["x0"], l["y0"], l["x1"], l["y1"]], hold, segs))
    return out


def lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            out.append({"x0": l["bbox"][0], "y0": l["bbox"][1], "x1": l["bbox"][2], "y1": l["bbox"][3],
                        "text": "".join(s["text"] for s in l["spans"]), "size": sp[0]["size"],
                        "bold": "Bold" in sp[0]["font"] or "Heavy" in sp[0]["font"]})
    return out


def lines_b(pl_page):
    words = pl_page.dedupe_chars().extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5, keep_blank_chars=True)
    words.sort(key=lambda w: (round(w["bottom"], 1), w["x0"]))
    out = []
    for w in words:
        bold = "Bold" in w["fontname"] or "Heavy" in w["fontname"]
        if out and abs(out[-1]["base"] - w["bottom"]) < 1 and 0 <= w["x0"] - out[-1]["x1"] < 6 \
                and out[-1]["bold"] == bold and abs(out[-1]["size"] - w["size"]) < 0.5:
            o = out[-1]
            o["text"] += " " + w["text"]
            o["x1"] = w["x1"]
        else:
            out.append({"x0": w["x0"], "y0": w["top"], "x1": w["x1"], "y1": w["bottom"], "base": w["bottom"],
                        "text": w["text"], "size": w["size"], "bold": bold})
    return out


def main():
    import pdfplumber
    import pymupdf
    import pytesseract
    from PIL import Image
    pdf, outp = sys.argv[1], sys.argv[2]
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, held, dis = [], [], []
    for i, page in enumerate(d):
        a = tiles(lines_a(page))
        b = tiles(lines_b(pl.pages[i]), xtol=0.6)
        kb = {(n, ds) for n, ds, _, _, _ in b}
        ka = {(n, ds) for n, ds, _, _, _ in a}
        for n, ds, bb, hold, segs in a:
            if (n, ds) not in kb:
                dis.append({"page": i + 1, "number": n, "description": ds, "pass": "A only"})
                continue
            if hold:
                held.append({"page": i + 1, "number": n, "description": ds, "reason": hold})
                continue
            r = pymupdf.Rect(bb[0] - 1.5, bb[1] - 1.5, bb[2] + 1.5, bb[3] + 1.5)
            img = Image.open(io.BytesIO(page.get_pixmap(dpi=400, clip=r, colorspace=pymupdf.csGRAY).tobytes("png")))
            got = re.sub(r"[^0-9A-Z]", "", pytesseract.image_to_string(
                img, config="--psm 7 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
            if got != n:  # second look at another resolution
                img = Image.open(io.BytesIO(page.get_pixmap(dpi=300, clip=r, colorspace=pymupdf.csGRAY).tobytes("png")))
                got2 = re.sub(r"[^0-9A-Z]", "", pytesseract.image_to_string(
                    img, config="--psm 8 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
                got = got2 if got2 == n else got
            ok, seen_txt, sims = got == n, [], []
            for txt, sb in segs:
                r = pymupdf.Rect(sb[0] - 1.5, sb[1] - 1.5, sb[2] + 1.5, sb[3] + 1.5)
                for dpi in (400, 300):  # a second look at another resolution when the first read fails
                    img = Image.open(io.BytesIO(page.get_pixmap(dpi=dpi, clip=r, colorspace=pymupdf.csGRAY).tobytes("png")))
                    gd = norm(pytesseract.image_to_string(img, config="--psm 6"))
                    sim = difflib.SequenceMatcher(None, letters(gd), letters(txt)).ratio()
                    # every digit printed in the segment must be seen in the image (hidden text changes dimensions)
                    same_digits = re.sub(r"\D", "", gd) == re.sub(r"\D", "", txt)
                    if sim >= 0.9 and same_digits:
                        break
                ok = ok and sim >= 0.9 and same_digits
                seen_txt.append(gd)
                sims.append(round(sim, 3))
            agreed.append({"page": i + 1, "number": n, "name": ds, "ocr_number": got, "ocr_text": " / ".join(seen_txt),
                           "text_similarity": sims, "ocr_ok": ok})
        for n, ds in kb - ka:
            dis.append({"page": i + 1, "number": n, "description": ds, "pass": "B only"})
    # one number, one description across the file
    by = {}
    for r in agreed:
        if r["ocr_ok"]:
            by.setdefault(r["number"], set()).add(r["name"])
    agreed = [r for r in agreed if r["ocr_ok"]] + [dict(r, ocr_hold=True) for r in agreed if not r["ocr_ok"]]
    ocr_failed = [r for r in agreed if r.get("ocr_hold")]
    agreed = [r for r in agreed if not r.get("ocr_hold")]
    # a number printed with several descriptions: keep the longest only when every other one is contained in it
    # (e.g. "Adjuster plug" / "10\" Electric brake, Adjuster plug"); otherwise hold them all
    best = {}
    for n, ds in by.items():
        lo = max(ds, key=len)
        if all(letters(x) in letters(lo) for x in ds):
            best[n] = lo
    rows, conflict = [], []
    done = set()
    for r in agreed:
        if r["number"] not in best:
            conflict.append(r)
            continue
        if r["name"] != best[r["number"]]:
            continue
        if r["number"] in done:
            continue
        done.add(r["number"])
        rows.append(r)
    json.dump({"doc": sha, "pages": d.page_count, "rows": rows, "ocr_failed": ocr_failed, "conflict": conflict,
               "held": held, "disagreed": dis},
              open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "rows", len(rows), "ocr_fail", len(ocr_failed), "conflict", len(conflict),
          "held", len(held), "disagreed", len(dis))


if __name__ == "__main__":
    main()

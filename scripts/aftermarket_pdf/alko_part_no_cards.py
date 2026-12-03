"""AL-KO Vehicle Technology catalogue (2014 export edition): single-product "Part No." cards.

Many pages of the AL-KO catalogue print one product per box:

    Chock UK 36 St                       <- bold product name
    Part No.                244 373      <- bold label, condensed value on the same baseline
    Material/Finish/Colour  Metal galvanised
    ...

This reader takes only that card shape: a bold "Part No." label with exactly one AL-KO number (printed in
groups of three digits, "244 373", "1 213 985", "203 004 01") to its right on the same baseline, and the bold
line directly above the label in the same column as the product name. Spec matrices (Part No. | Type | ...
column headers, axle tables) are NOT read here: their descriptions have to be built from the matrix.

Two independent passes over the text layer (pymupdf spans, pdfplumber words) must give the same
(page, number, name). Every agreed row is then checked on the rendered page: the number crop and the name
crop are read by tesseract and must match the text layer (digits exactly; name >= 0.85 similarity with
letters only), because some pages of this catalogue carry a broken font map ("/aterial" for "Material",
"5ingle" for "Single") that both text passes share.

Numbers are stored without the printed spaces (AL-KO's own numbers are stored that way already, Alde
precedent); the printed form is kept in the output for the drop's verification note.

usage: python3 -I alko_part_no_cards.py <pdf> <out.json> [first_printed_page]
"""
import difflib
import json
import re
import sys

NUM = re.compile(r"^(?:\d{1,3}(?: \d{3}){1,2}(?: \d{2})?|\d{6,7})$")
LABEL = re.compile(r"^Part No\.?:?$")
BAD_TITLE = re.compile(r"^(Version|Type|Typ|Part No|Material|Contents|Range Overview|Accessories|for |to |per )", re.I)


def norm_letters(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def pass_a(page):
    """pymupdf spans grouped as lines."""
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"].strip()]
            if spans:
                lines.append(spans)
    out = []
    for spans in lines:
        for i, s in enumerate(spans):
            if not (LABEL.match(s["text"].strip()) and "Bold" in s["font"]):
                continue
            base = s["origin"][1]
            # value: condensed spans on the same baseline, right of the label (any line)
            vals = [v for ln in lines for v in ln
                    if abs(v["origin"][1] - base) < 2.5 and v["bbox"][0] > s["bbox"][2] + 5
                    and v["bbox"][0] < s["bbox"][0] + 260 and "Bold" not in v["font"]]
            vals.sort(key=lambda v: v["bbox"][0])
            if len(vals) != 1:
                continue
            vtext = re.sub(r"\s+", " ", vals[0]["text"]).strip()
            if not NUM.match(vtext):
                continue
            # title: bold line above in the same column, baseline 12-26 pt higher, nothing else on its baseline
            cands = []
            for ln in lines:
                t0 = ln[0]
                d = base - t0["origin"][1]
                if abs(t0["bbox"][0] - s["bbox"][0]) < 4 and 12 <= d <= 26 and all("Bold" in x["font"] for x in ln):
                    same_base = [x for l2 in lines for x in l2 if abs(x["origin"][1] - t0["origin"][1]) < 2.5
                                 and x["bbox"][0] > t0["bbox"][0] - 2 and x["bbox"][0] < t0["bbox"][0] + 260]
                    if len(same_base) == len(ln):
                        cands.append((d, ln))
            if len(cands) != 1:
                continue
            stack = [cands[0][1]]
            while len(stack) < 3:  # names wrapped over two or three bold lines, ~10 pt apart
                top = stack[0][0]
                ups = [ln for ln in lines if abs(ln[0]["bbox"][0] - top["bbox"][0]) < 4
                       and 7 <= top["origin"][1] - ln[0]["origin"][1] <= 15.5 and all("Bold" in x["font"] for x in ln)
                       and not BAD_TITLE.match(" ".join(x["text"] for x in ln).strip())]
                ups = [ln for ln in ups if len([x for l2 in lines for x in l2 if abs(x["origin"][1] - ln[0]["origin"][1]) < 2.5
                                                and ln[0]["bbox"][0] - 2 < x["bbox"][0] < ln[0]["bbox"][0] + 260]) == len(ln)]
                if len(ups) != 1:
                    break
                stack.insert(0, ups[0])
            ln = [x for l in stack for x in l]
            title = re.sub(r"\s+", " ", " ".join(x["text"] for x in ln)).strip()
            if BAD_TITLE.match(title) or len(norm_letters(title)) < 4 or not re.match(r"^[A-ZÄÖÜ0-9]", title):
                continue
            tb = [min(x["bbox"][0] for x in ln), min(x["bbox"][1] for x in ln),
                  max(x["bbox"][2] for x in ln), max(x["bbox"][3] for x in ln)]
            out.append({"printed": vtext, "number": vtext.replace(" ", ""), "name": title,
                        "num_bbox": list(vals[0]["bbox"]), "name_bbox": tb})
    return out


def pass_b(pl_page):
    """pdfplumber words grouped by baseline (bottom) and font."""
    words = pl_page.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False, use_text_flow=False,
                                  x_tolerance=1.5)
    rows = {}
    for w in words:
        key = round(w["bottom"] * 2) / 2
        rows.setdefault(key, []).append(w)
    lines = []
    for key in sorted(rows):
        ws = sorted(rows[key], key=lambda w: w["x0"])
        # split into runs by gap and boldness
        run = [ws[0]]
        for w in ws[1:]:
            if w["x0"] - run[-1]["x1"] > 6 or ("Bold" in w["fontname"]) != ("Bold" in run[-1]["fontname"]):
                lines.append(run); run = [w]
            else:
                run.append(w)
        lines.append(run)
    out = []
    for r in lines:
        txt = " ".join(w["text"] for w in r)
        if not (LABEL.match(txt) and "Bold" in r[0]["fontname"]):
            continue
        bot = r[0]["bottom"]
        vals = [v for v in lines if abs(v[0]["bottom"] - bot) < 2.5 and v[0]["x0"] > r[-1]["x1"] + 5
                and v[0]["x0"] < r[0]["x0"] + 260 and "Bold" not in v[0]["fontname"]]
        if len(vals) != 1:
            continue
        vtext = " ".join(w["text"] for w in vals[0])
        if not NUM.match(vtext):
            continue
        cands = [t for t in lines if abs(t[0]["x0"] - r[0]["x0"]) < 4 and 12 <= bot - t[0]["bottom"] <= 26
                 and all("Bold" in w["fontname"] for w in t)]
        cands = [t for t in cands if not [v for v in lines if v is not t and abs(v[0]["bottom"] - t[0]["bottom"]) < 2.5
                                          and t[0]["x0"] - 2 < v[0]["x0"] < t[0]["x0"] + 260]]
        if len(cands) != 1:
            continue
        stack = [cands[0]]
        while len(stack) < 3:
            top = stack[0]
            ups = [t for t in lines if abs(t[0]["x0"] - top[0]["x0"]) < 4 and 7 <= top[0]["bottom"] - t[0]["bottom"] <= 15.5
                   and all("Bold" in w["fontname"] for w in t) and not BAD_TITLE.match(" ".join(w["text"] for w in t))]
            ups = [t for t in ups if not [v for v in lines if v is not t and abs(v[0]["bottom"] - t[0]["bottom"]) < 2.5
                                          and t[0]["x0"] - 2 < v[0]["x0"] < t[0]["x0"] + 260]]
            if len(ups) != 1:
                break
            stack.insert(0, ups[0])
        title = " ".join(w["text"] for t in stack for w in t)
        if BAD_TITLE.match(title) or len(norm_letters(title)) < 4 or not re.match(r"^[A-ZÄÖÜ0-9]", title):
            continue
        out.append({"printed": vtext, "number": vtext.replace(" ", ""), "name": title})
    return out


def ocr_check(page, row, tess):
    import pymupdf
    from PIL import Image
    import io

    def crop(b, pad=1.5):
        r = pymupdf.Rect(b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)
        pix = page.get_pixmap(dpi=400, clip=r, colorspace=pymupdf.csGRAY)
        return Image.open(io.BytesIO(pix.tobytes("png")))
    num_img = crop(row["num_bbox"])
    got = tess.image_to_string(num_img, config="--psm 7 -c tessedit_char_whitelist=0123456789").strip()
    got = re.sub(r"\D", "", got)
    name_img = crop(row["name_bbox"])
    gname = tess.image_to_string(name_img, config="--psm 6").strip()
    sim = difflib.SequenceMatcher(None, norm_letters(gname), norm_letters(row["name"])).ratio()
    return got, gname, sim


def main():
    import pdfplumber
    import pymupdf
    import hashlib
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
    import tess_cli
    pytesseract = tess_cli.load()
    pdf, out_path = sys.argv[1], sys.argv[2]
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, disagreed, ocr_fail = [], [], []
    for i, page in enumerate(d):
        a = pass_a(page)
        b = pass_b(pl.pages[i])
        ka = {(r["number"], r["name"]) for r in a}
        kb = {(r["number"], r["name"]) for r in b}
        for r in a:
            k = (r["number"], r["name"])
            if k not in kb:
                disagreed.append({"page": i + 1, "printed_page": first + i, **{x: r[x] for x in ("printed", "name")}, "pass": "A only"})
                continue
            got, gname, sim = ocr_check(page, r, pytesseract)
            row = {"page": i + 1, "printed_page": first + i, "number": r["number"], "printed": r["printed"],
                   "name": r["name"], "ocr_number": got, "ocr_name": gname, "name_similarity": round(sim, 3)}
            if got == r["number"] and sim >= 0.85:
                agreed.append(row)
            else:
                ocr_fail.append(row)
        for k in kb - ka:
            disagreed.append({"page": i + 1, "printed_page": first + i, "number": k[0], "name": k[1], "pass": "B only"})
    json.dump({"doc": sha, "pages": d.page_count, "agreed": agreed, "ocr_fail": ocr_fail, "disagreed": disagreed},
              open(out_path, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "agreed", len(agreed), "ocr_fail", len(ocr_fail), "disagreed", len(disagreed))


if __name__ == "__main__":
    main()

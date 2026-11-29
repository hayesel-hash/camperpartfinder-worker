"""Kodiak Trailer Components disc brake catalogue (2019): disc brake SET tables (bills of material).

    PART #      | ROTOR (or ROTOR/HUB) | CALIPER   | BRACKET     [| HUB/SPACER] [| BOLT SIZE]
    2/R-10-DDD  | RTR-10-D             | DBC-225-D | CMB-10-U-D
                | Dacromet             | Dacromet  | Dacromet          <- finish line (not read)

Header row = PART # with CALIPER, BRACKET and ROTOR or ROTOR/HUB on one baseline inside a filled header band (the
band gives the table's x-span). Rows run down from the header until a vertical gap > 26 pt. A set row = a set
number in the PART # column (words split by a tab, "2/H-" + "12-DDD", are joined) with a number in each of ROTOR,
CALIPER and BRACKET (nearest column centre, within 45 pt). The finish line under a row is not read (some finish
cells disagree with the number's finish letter, e.g. p6 2/R-10-DSD prints "Stainless Steel" under RTR-10-D).

Held (never split or guessed): a row whose next line carries another part number (stacked cells: two brackets R / L,
or a second set number sharing the row's rotor and caliper, as on the 8000 lb AL-KO / Dexter pages), and a set
number line without all three component numbers.

Description = "Disc brake set (<page heading> - <table title>): rotor X, caliper Y, bracket Z[, hub/spacer W]
[, bolt size B]". The spec band above each table (rotor size, bolt pattern, fits spindle / axle / wheel) is
fitment and is not stored.

Pass A = pymupdf words, pass B = pdfplumber words; then every agreed row is re-read by tesseract from a 300 dpi crop
of its line: every number of the row must appear in the OCR text (Q and 0 treated as one glyph, since tesseract reads
Kodiak's Q as 0), or the row is held.

usage: python3 -I kodiak_kit_tables.py <pdf> <out.json> [first_printed_page]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kodiak_desc_tables import NUM, lines_of  # noqa: E402

SET = re.compile(r"^2/[RH]-[0-9A-Z.\-]+$")
COLS = ("ROTOR/HUB", "ROTOR", "CALIPER", "BRACKET", "HUB/SPACER", "BOLT")


def defs_of(lines, bands):
    out = []
    for ym, ws in lines:
        t = [w[4] for w in ws]
        for i, w in enumerate(ws):
            if not (w[4] == "PART" and i + 1 < len(ws) and ws[i + 1][4] == "#"):
                continue
            band = [b for b in bands if b[0] <= w[0] + 1 and b[2] >= w[2] - 1 and b[1] <= w[1] + 1 and b[3] >= w[3] - 1
                    and b[3] - b[1] < 40 and b[2] - b[0] > 60]
            if not band:
                continue
            b = min(band, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
            inb = [x for x in ws if x[0] >= b[0] - 1 and x[2] <= b[2] + 1]
            labs = [x[4] for x in inb]
            if "CALIPER" not in labs or "BRACKET" not in labs or not ({"ROTOR", "ROTOR/HUB"} & set(labs)):
                continue
            cols = {"PART": (w[0] + ws[i + 1][2]) / 2}
            for x in inb:
                if x[4] in COLS and x[4] not in cols:
                    cols[x[4]] = (x[0] + x[2]) / 2
            out.append({"y": ym, "x0": b[0] - 1, "x1": b[2] + 1, "cols": cols})
    return out


def glue(ws, part_cx):
    ws = sorted(ws, key=lambda w: w[0])
    out = []
    for w in ws:
        if out and out[-1][4].endswith("-") and w[0] - out[-1][2] < 25 and abs(out[-1][0] - part_cx) < 60:
            p = out.pop()
            out.append((p[0], min(p[1], w[1]), w[2], max(p[3], w[3]), p[4] + w[4]))
        else:
            out.append(w)
    return out


def read(lines, d, stop_y):
    rows, last_y, cur = [], d["y"], None
    pc = d["cols"]["PART"]
    for ym, ws in lines:
        if ym <= d["y"] + 2 or ym >= stop_y:
            continue
        ws = [w for w in ws if w[0] >= d["x0"] and w[2] <= d["x1"]]
        if not ws:
            continue
        if ym - last_y > 26:
            break
        last_y = ym
        ws = glue(ws, pc)
        setw = [w for w in ws if SET.match(w[4]) and abs((w[0] + w[2]) / 2 - pc) < 40]
        comps = {}
        for name in ("ROTOR/HUB", "ROTOR", "CALIPER", "BRACKET", "HUB/SPACER"):
            if name not in d["cols"]:
                continue
            cx = d["cols"][name]
            cand = [w for w in ws if NUM.match(w[4]) and not SET.match(w[4]) and abs((w[0] + w[2]) / 2 - cx) < 45]
            if cand:
                comps[name] = min(cand, key=lambda w: abs((w[0] + w[2]) / 2 - cx))[4]
        bolt = None
        if "BOLT" in d["cols"]:
            bw = [w for w in ws if abs((w[0] + w[2]) / 2 - d["cols"]["BOLT"]) < 25 and re.match(r"^\d+/\d+”?$", w[4])]
            bolt = bw[0][4] if bw else None
        rot = comps.get("ROTOR/HUB") or comps.get("ROTOR")
        if setw:
            r = {"set": setw[0][4], "rotor": rot, "caliper": comps.get("CALIPER"), "bracket": comps.get("BRACKET"),
                 "hub": comps.get("HUB/SPACER"), "bolt": bolt, "y": ym, "hold": None,
                 "rotor_label": "rotor/hub" if "ROTOR/HUB" in d["cols"] else "rotor"}
            if not (rot and r["caliper"] and r["bracket"]):
                r["hold"] = "set number line without all three component numbers (stacked / shared cells)"
                if cur is not None and ym - cur["y"] < 14:
                    cur["hold"] = cur["hold"] or "next line carries another set number sharing this row's cells"
            rows.append(r)
            cur = r
        elif comps and cur is not None and ym - cur["y"] < 14:
            cur["hold"] = cur["hold"] or "line below carries another part number (stacked cells): " + ", ".join(comps.values())
    return rows


def titles(page):
    T, head = [], None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            txt = " ".join("".join(s["text"] for s in sp).split())
            s0 = sp[0]
            if 12.5 <= s0["size"] <= 15 and "Bold" in s0["font"]:
                T.append((l["bbox"][0], l["bbox"][3], txt))
            if 19 <= s0["size"] <= 23 and "Bold" in s0["font"] and l["bbox"][1] < 90 and not txt.isdigit():
                head = txt
    return T, head


def page_rows(lines, bands, T, head):
    D = defs_of(lines, bands)
    out = []
    for d in D:
        below = sorted(e["y"] for e in D if e["y"] > d["y"] + 1 and e["x0"] < d["x1"] and e["x1"] > d["x0"])
        stop = below[0] - 4 if below else 10 ** 6
        tl = [t for t in T if t[1] < d["y"] and d["y"] - t[1] < 120 and t[0] < d["x1"]]
        title = max(tl, key=lambda t: t[1])[2] if tl else ""
        for r in read(lines, d, stop):
            parts = [f"{r['rotor_label']} {r['rotor']}", f"caliper {r['caliper']}", f"bracket {r['bracket']}"]
            if r["hub"]:
                parts.append(f"hub/spacer {r['hub']}")
            if r["bolt"]:
                parts.append(f"bolt size {r['bolt']}")
            ctx = " - ".join(x for x in (head, title) if x)
            desc = f"Disc brake set ({ctx}): " + ", ".join(parts)
            nums = [r["set"], r["rotor"], r["caliper"], r["bracket"]] + ([r["hub"]] if r["hub"] else [])
            out.append({"number": r["set"], "description": desc, "hold": r["hold"], "nums": nums,
                        "y": r["y"], "x0": d["x0"], "x1": d["x1"]})
    return out


def ocr_check(page, row):
    import pytesseract
    from PIL import Image
    import pymupdf
    clip = pymupdf.Rect(row["x0"], row["y"] - 7, row["x1"], row["y"] + 7)
    pix = page.get_pixmap(dpi=300, clip=clip)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    txt = pytesseract.image_to_string(img, config="--psm 7")
    flat = re.sub(r"\s+", "", txt).upper().replace("Q", "0")
    # tesseract reads Kodiak's "Q" as "0" (RTR-11-10Q -> RTR-11-100); the text-layer passes already agree on "Q",
    # so Q and 0 are treated as the same glyph in this check only
    missing = [n for n in row["nums"] if n.replace(" ", "").replace("Q", "0") not in flat]
    return missing, " ".join(txt.split())


def main():
    import pdfplumber
    import pymupdf
    pdf, outp = sys.argv[1], sys.argv[2]
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    doc, pl = pymupdf.open(pdf), pdfplumber.open(pdf)
    rows, held, diffs = [], [], []
    for i, page in enumerate(doc):
        T, head = titles(page)
        La = lines_of([(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")])
        Ba = [(r.x0, r.y0, r.x1, r.y1) for r in (dr["rect"] for dr in page.get_drawings() if dr.get("fill"))]
        pp = pl.pages[i]
        Lb = lines_of([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pp.extract_words(x_tolerance=1.5)])
        Bb = [(r["x0"], r["top"], r["x1"], r["bottom"]) for r in pp.rects if r.get("fill")]
        A, B = page_rows(La, Ba, T, head), page_rows(Lb, Bb, T, head)
        kb = {(r["number"], r["description"], r["hold"]) for r in B}
        ka = {(r["number"], r["description"], r["hold"]) for r in A}
        for r in A:
            base = {"pdf_page": i + 1, "printed_page": first + i, "number": r["number"], "description": r["description"]}
            if (r["number"], r["description"], r["hold"]) not in kb:
                diffs.append(dict(base, pass_="A"))
                continue
            if r["hold"]:
                held.append(dict(base, reason=r["hold"]))
                continue
            missing, txt = ocr_check(page, r)
            if missing:
                held.append(dict(base, reason="OCR of the printed row did not show: " + ", ".join(missing), ocr=txt))
                continue
            rows.append(base)
        for r in B:
            if (r["number"], r["description"], r["hold"]) not in ka:
                diffs.append({"pdf_page": i + 1, "number": r["number"], "description": r["description"], "pass_": "B"})
    by = {}
    for r in rows:
        by.setdefault(r["number"], set()).add(r["description"])
    keep, seen = [], set()
    for r in rows:
        if len(by[r["number"]]) > 1:
            held.append(dict(r, reason="printed with different descriptions"))
        elif r["number"] not in seen:
            seen.add(r["number"])
            keep.append(r)
    json.dump({"rows": keep, "held": held, "diffs": diffs}, open(outp, "w"), indent=1, ensure_ascii=False)
    print(len(keep), "rows,", len(held), "held,", len(diffs), "one-pass")


if __name__ == "__main__":
    main()

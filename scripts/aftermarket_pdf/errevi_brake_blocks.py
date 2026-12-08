"""Reader for the Errevi "Catalogo sistema frenante / Brake system catalogue" (edition July 2022, it/en).

Every section page has a header row whose columns depend on the section:
  discs:         RIF. ERREVI | RIF. ORIGINALE | POS. | ADATTABILITA' | FIGURA E DIMENSIONI
  pads:          RIF. ERREVI | WVA | RIF. ORIGINALE | ADATTABILITA' | DIMENSIONI | FIGURA
  wear sensors:  RIF. ERREVI | RIF. ORIGINALE | ADATTABILITA' | DIMENSIONI | FIGURA
Vehicle-maker headings (bold 18 pt, e.g. "FIAT", "MERCEDES", "segue / cont'd MAN") group the blocks.  A block starts at
an Errevi reference (bold 14 pt in the first column); its ORIGINAL REF cell is the list of numbers in that column down
to the next block.  The section is taken from the page's side tab / running title ("DISCHI FRENO", "PASTIGLIE FRENO",
"INDICATORI DI USURA" ...).  WVA numbers are a pad-shape index, never part numbers; the "Pastiglia freno" line under a
disc lists Errevi's own pads for that disc (not a replacement claim).

Two passes that must agree: A = pymupdf spans, B = pdfplumber words (MediaBox shifted to the CropBox).
Only blocks whose VEHICLE MODEL names Ducato, Sprinter or Transit (not Connect / Courier) are in scope (Larry,
29 Nov 2026); the vehicle text is fitment and kept as a qualifier.  The OE maker is the vehicle-maker heading the block
sits under; blocks under any other heading are reported, not loaded.

usage: python3 -I errevi_brake_blocks.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

REF = re.compile(r"^(?:\d{6}|[A-Z]{2}\d{4}[A-Z]?)$")
SCOPE = re.compile(r"\b(Ducato|Sprinter|Transit)\b(?! (?:Connect|Courier))")
MAKER = {"FIAT": "Fiat", "MERCEDES": "Mercedes-Benz", "FORD": "Ford"}
STOP = ("Pastiglia", "Imp.", "Indicatore", "Connessione")


def words_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                txt = s["text"]
                if not txt.strip():
                    continue
                x0, y0, x1, y1 = s["bbox"]
                pos = 0
                for p in txt.split():
                    i = txt.index(p, pos)
                    pos = i + len(p)
                    out.append((x0 + (x1 - x0) * i / max(len(txt), 1), y0, x1, y1, p, s["font"], round(s["size"])))
    vl = sorted(set(round(d["rect"].x0) for d in page.get_drawings() if d["rect"].width < 2 and d["rect"].height > 20))
    return out, vl


def words_b(page):
    cx, cy = float(page.cropbox[0]), float(page.cropbox[1])
    ws = [(w["x0"] - cx, w["top"] - cy, w["x1"] - cx, w["bottom"] - cy, w["text"], w["fontname"].split("+")[-1], round(w["size"]))
          for w in page.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5)]
    vl = sorted(set(round(e["x0"] - cx) for e in page.edges if e["orientation"] == "v" and abs(e["bottom"] - e["top"]) > 20))
    return ws, vl


def cell(vl, x0, x1):
    """column edges: the vertical rule at / left of the header's left edge and the first rule right of its right edge"""
    left = max([v for v in vl if v <= x0 + 2] + [None], key=lambda v: -1 if v is None else v)
    right = min([v for v in vl if v >= x1 - 2] + [10 ** 4])
    return left, right


def read_page(words, vl):
    hdr = [w for w in words if w[1] < 75 and w[6] == 9 and "Bold" in w[5] and not w[5].endswith("It")]
    orig_h = [w for w in hdr if w[4] == "ORIGINALE"]
    mod_h = [w for w in hdr if w[4].startswith("ADATTABILIT")]
    if not orig_h or not mod_h:
        return None
    rif_o = max([w for w in hdr if w[4] == "RIF." and w[0] < orig_h[0][0]], key=lambda w: w[0])
    orig_x0, orig_x1 = cell(vl, rif_o[0], orig_h[0][2])
    mod_x0, mod_x1 = cell(vl, mod_h[0][0], mod_h[0][2])
    if orig_x0 is None or mod_x0 is None:
        return None
    body = [w for w in words if 75 < w[1] < 800]
    heads = sorted((w[1], w[4]) for w in body if w[6] >= 17 and "Bold" in w[5] and w[0] < 200)
    refs = sorted((w[1], w[4]) for w in body if w[6] == 14 and "Bold" in w[5] and w[0] < orig_x0 and REF.match(w[4]))
    blocks = []
    for i, (y, ref) in enumerate(refs):
        y_end = min([r[0] for r in refs[i + 1:]] + [h[0] for h in heads if h[0] > y] + [800])
        inside = [w for w in body if y - 3 <= w[1] < y_end - 3]
        # the "Pastiglia freno" band (discs) / "Imp. frenante" line (pads) closes the number and model cells; on sensor pages
        # "Imp. frenante" sits in the DIMENSIONS column beside them, so only stop words left of the model column's end count
        stop_y = min([w[1] for w in inside if w[4].startswith(STOP) and w[0] < mod_x1 - 2] + [y_end]) - 2
        orig = [w[4] for w in sorted(inside, key=lambda w: (round(w[1]), w[0])) if orig_x0 <= w[0] < orig_x1 and w[1] < stop_y and w[6] == 11]
        model = " ".join(w[4] for w in sorted(inside, key=lambda w: (round(w[1]), w[0])) if mod_x0 <= w[0] < mod_x1 and w[1] < stop_y)
        pos = " ".join(w[4] for w in sorted(inside, key=lambda w: (round(w[1]), w[0])) if orig_x1 <= w[0] < mod_x0 - 1 and w[1] < stop_y)
        head = [h[1] for h in heads if h[0] < y]
        blocks.append({"ref": ref, "orig": orig, "model": model, "heading": head[-1] if head else None, "pos": pos,
                       "cols": [orig_x0, orig_x1, mod_x0, mod_x1]})
    return {"blocks": blocks, "heads": [h[1] for h in heads]}


TOC = ((139, "brake linings"), (117, "brake drum"), (101, "wear sensor"), (67, "brake pads"), (3, "brake disc"))  # contents page


def section(words):
    """section from the printed page number in the footer and the contents page (DISCHI 3, PASTIGLIE 67, INDICATORI 101,
    TAMBURI 117, CEPPI 139)"""
    nums = [int(w[4]) for w in words if w[1] > 800 and w[4].isdigit() and w[6] == 10]
    if not nums:
        return None
    return next((name for start, name in TOC if nums[0] >= start), None)


def run(pages):
    out, heading = [], None
    for i, (ws, vl) in enumerate(pages):
        r = read_page(ws, vl)
        if not r:
            continue
        for b in r["blocks"]:
            if b["heading"] is None:
                b["heading"] = heading
            b["page"] = i + 1
            b["section"] = section(ws)
            out.append(b)
        if r["heads"]:
            heading = r["heads"][-1]
    return out


def main(path, out):
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    a = run([words_a(p) for p in pymupdf.open(path)])
    b = run([words_b(p) for p in pdfplumber.open(path).pages])
    key = lambda x: json.dumps([x["page"], x["ref"], x["orig"], x["model"], x["heading"], x["section"], x["pos"]], ensure_ascii=False)
    kb = set(map(key, b))
    staged, held, disagree = [], [], []
    for x in a:
        if not SCOPE.search(x["model"]):
            continue
        if key(x) not in kb:
            disagree.append(x)
            continue
        maker = MAKER.get(x["heading"])
        if not maker:
            held.append(dict(x, reason="vehicle-maker heading %r not loaded" % x["heading"]))
            continue
        for n in x["orig"]:
            if n in ("-",):
                continue
            rec = dict(x, oem_brand=maker, oem_number=n)
            if not re.match(r"^[A-Z0-9][A-Z0-9./-]{3,}$", n):
                held.append(dict(rec, reason="original reference shape"))
            else:
                staged.append(rec)
    res = {"sha256": sha, "blocks_a": len(a), "blocks_b": len(b), "in_scope_disagree": disagree, "staged": staged, "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"sha256": sha, "blocks_a": len(a), "blocks_b": len(b), "disagree": len(disagree), "staged": len(staged), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

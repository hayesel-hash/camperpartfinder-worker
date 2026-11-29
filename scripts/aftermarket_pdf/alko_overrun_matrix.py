"""AL-KO Vehicle Technology catalogue (2014 export edition): overrun-device "Range Overview" drawbar matrices.

Layout (printed pp 86, 90, 92, 94 of split pp 073-108; one table per page under "Range Overview"):

    Height Adjustable Overrun Device              <- page title (~24 pt)
    1.425 - 2.700 kg                              <- subtitle (~16 pt)
    Type: Overrun device 251 VB-2                 <- bold line in the "Technology" block (kept)
    Range Overview
    | Overrun device complete with drawbar profile (without coupling)                  |      |   |    |
    | Drawbar length | Overall length | Overrun device complete with drawbar profile    |      |   |    |
    | E  mm          | K at 0°        | for wheel brake | for wheel brake | for wheel brake | kg | . | .  |
    |                | DIN-Eye        | 1637/2051       | 2361            | 3081            |      |   |    |
    | 1250           | 2556           | 1 213 165       | 200 539 01      | 200 539 22      | 80,0 | 3 | 10 |

Header labels are white text on the dark band, left-aligned at the first column they cover. Data rows: first
cell = drawbar length E (3-4 digits), second = overall length K; every further cell that is one AL-KO number
("200 539 01", "1 213 165") is a row. For a number column the header stack is, per header line, the label with
the largest x0 at or left of the column that starts at or right of the first number column, or a label that
starts further left but visibly runs over the number columns (the table's super-title); a label contained in
an earlier label of the stack is dropped. Description:
    "<title> <subtitle> (<Type: ...>); <stack>; <E labels>: <E>; <K labels>: <K>"
The weight / pack-quantity icon columns are not stored. The "Coupling range | Part No." tables on the same
pages (eye ends, coupling heads; mostly already loaded from the eye-end cards on pp 73-77) are not read.

Pass A = pymupdf spans, pass B = pdfplumber words (keep_blank_chars); a row is kept only when both passes give the
same (number, description) compared case-folded; names keep pass A's letter case (pdfplumber reads this header
font's capitals as lower case: "e mm", "Din-eye"; the page shows "E mm", "DIN-Eye"). Header labels must look printed on the 150 dpi render (light and dark pixels in the
label box: white text on the dark band), as in alko_axle_matrix.py. Every kept number is re-read by tesseract
(400 dpi crop of the number, digits only) and must be identical. A number printed with two different
descriptions anywhere in the file is not loaded (listed under "conflicts").

usage: python3 -I alko_overrun_matrix.py <pdf> <out.json> [first_printed_page]
"""
import importlib.util
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("alko_axle_matrix", os.path.join(HERE, "alko_axle_matrix.py"))
am = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(am)

NUM = am.NUM
DIM = re.compile(r"^\d{3,4}$")


def clean(s):
    return re.sub(r"\s+", " ", s).strip()


def read_page(items, visible=None):
    """items: (baseline, x0, x1, text, size, bbox, visible_x0). Returns (title, rows, stacks)."""
    items = [t for t in items if 30 <= t[1] <= 556 and t[3].strip()]
    big = [t for t in items if t[4] >= 20 and t[0] < 140 and not t[3].strip().isdigit()]
    if not big:
        return None, [], {}
    ty = min(t[0] for t in big)
    title = " ".join(t[3].strip() for t in sorted(big, key=lambda t: (round(t[0]), t[1])) if abs(t[0] - ty) < 3)
    subs = [t for t in items if 13 <= t[4] < 20 and 0 < t[0] - ty < 40]
    if subs:
        sy = min(t[0] for t in subs)
        title += " " + " ".join(t[3].strip() for t in sorted(subs, key=lambda t: t[1]) if abs(t[0] - sy) < 3)
    title = clean(title)
    lns = am.lines_of(items)
    # "Type: Overrun device 161 VB-2" in the Technology block (left of the coupling-range table at x ~290)
    tl = next((ln for ln in lns if ln[0][3].strip().lower().startswith("type:") and ln[0][1] < 200 and ln[0][0] < 400), None)
    typ = clean(" ".join(t[3] for t in tl if t[1] < 260)) if tl else None
    ro = [i for i, ln in enumerate(lns) if any(t[3].strip().lower() == "range overview" for t in ln)]
    out, stacks = [], {}
    for k, r0 in enumerate(ro):
        rows, j, first = [], r0 + 1, None
        while j < len(lns):
            ln = lns[j]
            if len(ln) > 2 and DIM.match(ln[0][3].strip()) and ln[0][1] < 80 and DIM.match(ln[1][3].strip()) \
                    and any(NUM.match(clean(t[3])) for t in ln[2:]):
                if first is None:
                    first = j
                rows.append(ln)
            elif first is not None:
                break
            j += 1
        if not rows:
            continue
        ex, kx = rows[0][0][1], rows[0][1][1]
        colx = sorted({round(t[1]) for ln in rows for t in ln[2:] if NUM.match(clean(t[3]))})
        cols = []
        for x in colx:
            if cols and x - cols[-1][-1] <= 3:
                cols[-1].append(x)
            else:
                cols.append([x])
        cols = [min(c) for c in cols]
        c0 = cols[0]
        header = [[t for t in ln if (visible is None or visible(t[5])) and len(re.sub(r"[^A-Za-z0-9]", "", t[3])) >= 2]
                  for ln in lns[r0 + 1:first]]
        # E / K labels: only labels inside their own column (the super-title also starts at the E column)
        elab = clean(" ".join(clean(t[3]) for ln in header for t in ln if abs(t[1] - ex) < 4 and t[2] < kx))
        klab = clean(" ".join(clean(t[3]) for ln in header for t in ln if abs(t[1] - kx) < 4 and t[2] < c0))
        if not re.search(r"\bE\b", elab, re.I) or not re.search(r"\bK at\b", klab, re.I):
            continue  # not a drawbar matrix (the axle OHF / BC matrices are read by alko_axle_matrix.py)
        for cx in cols:
            parts = []
            for ln in header:
                cand = [t for t in ln if (c0 - 2 <= t[1] <= cx + 4) or (t[1] < c0 - 2 and t[2] > c0 + 20)]
                if not cand:
                    continue
                lab = clean(max(cand, key=lambda t: t[1])[3])
                if not any(lab.lower() in p.lower() for p in parts):
                    parts.append(lab)
            stacks[f"{k}:{cx}"] = " ".join(parts)
        head = title + (f" ({typ})" if typ else "")
        for ln in rows:
            e, kk = ln[0][3].strip(), ln[1][3].strip()
            for t in ln[2:]:
                cell = clean(t[3])
                if not NUM.match(cell):
                    continue
                cx = min(cols, key=lambda c: abs(c - t[1]))
                if abs(cx - t[1]) > 4:
                    continue
                desc = f"{head}; {stacks[f'{k}:{cx}']}; {elab}: {e}; {klab}: {kk}"
                out.append({"printed": cell, "number": cell.replace(" ", ""), "description": desc, "col": cx,
                            "num_bbox": list(t[5])})
    return title, out, stacks


def hidden_chars(page):
    """Characters painted over by a later fill (paint order): the German header labels ("AE kpl. mit Rohr") lie
    under the dark header cell that the English label is then printed on. Returns [(x0, bottom, char)]; the same
    character in rawdict / pdfplumber has the same x0 (to 0.01 pt) and a bottom ~0.4 pt lower, while the English
    label printed over it sits ~0.8 pt lower still."""
    fills = [(dr["seqno"], dr["rect"]) for dr in page.get_drawings()
             if dr.get("fill") is not None and dr["rect"].width > 5 and dr["rect"].height > 5]
    out = []
    for sp in page.get_texttrace():
        for c in sp["chars"]:
            x0, y0, x1, y1 = c[3]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if any(sq > sp["seqno"] and r.x0 - 0.2 <= cx <= r.x1 + 0.2 and r.y0 - 0.2 <= cy <= r.y1 + 0.2 for sq, r in fills):
                # ligatures: texttrace gives "f" + zero-width "i" at the glyph's x0, pdfplumber one "fi" char there
                g = unicodedata.normalize("NFKC", chr(c[0])).lower()
                out.append((x0, y1, g))
    return out


def _is_hidden(x0, bottom, ch, hidden):
    ch = ch.lower()
    return any(abs(x0 - hx) < 0.03 and abs(bottom - hb) < 0.7 and (ch == hc or (ch[:1] == hc[:1] and max(len(ch), len(hc)) > 1))
               for hx, hb, hc in hidden)


def items_a(page, hidden):
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                ch = [c for c in s["chars"] if not _is_hidden(c["bbox"][0], c["bbox"][3], c["c"], hidden)]
                txt = "".join(c["c"] for c in ch)
                if not txt.strip():
                    continue
                vis = next((c["bbox"][0] for c in ch if c["c"].strip()), ch[0]["bbox"][0])
                bb = [ch[0]["bbox"][0], s["bbox"][1], ch[-1]["bbox"][2], s["bbox"][3]]
                out.append((s["origin"][1], ch[0]["bbox"][0], ch[-1]["bbox"][2], txt, s["size"], bb, vis))
    return out


def items_b(pl_page, hidden):
    keep = pl_page.filter(lambda o: o.get("object_type") != "char"
                          or not _is_hidden(o["x0"], o["bottom"], o["text"], hidden))
    return am.items_b(keep)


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
        vimg = Image.open(io.BytesIO(page.get_pixmap(dpi=150, colorspace=pymupdf.csGRAY).tobytes("png")))

        def visible(bb, vimg=vimg):
            k = 150 / 72
            c = vimg.crop((int(bb[0] * k), int(bb[1] * k), int(bb[2] * k) + 1, int(bb[3] * k) + 1))
            px = list(c.get_flattened_data()) if hasattr(c, 'get_flattened_data') else list(c.getdata())
            if not px:
                return False
            light = sum(1 for v in px if v > 200) / len(px)
            dark = sum(1 for v in px if v < 120) / len(px)
            return light > 0.05 and dark > 0.25
        hid = hidden_chars(page)
        ta, a, sa = read_page(items_a(page, hid), visible)
        tb, b, sb = read_page(items_b(pl.pages[i], hid), visible)
        if not a and not b:
            continue
        pages[first + i] = {"title_a": ta, "title_b": tb, "stacks_a": sa, "stacks_b": sb, "rows_a": len(a), "rows_b": len(b)}
        kb = {(r["number"], am.norm(r["description"])): r["description"] for r in b}
        ka = {(r["number"], am.norm(r["description"])) for r in a}
        scale = 400 / 72
        img = Image.open(io.BytesIO(page.get_pixmap(dpi=400, colorspace=pymupdf.csGRAY).tobytes("png")))
        for r in a:
            key = (r["number"], am.norm(r["description"]))
            if key not in kb:
                dis.append({"page": i + 1, "printed_page": first + i, "number": r["number"],
                            "description": r["description"], "pass": "A only"})
                continue
            x0, y0, x1, y1 = r["num_bbox"]
            c = img.crop((int((x0 - 1.5) * scale), int((y0 - 1) * scale), int((x1 + 1.5) * scale), int((y1 + 1) * scale)))
            got = re.sub(r"\D", "", pytesseract.image_to_string(c, config="--psm 7 -c tessedit_char_whitelist=0123456789"))
            row = {"page": i + 1, "printed_page": first + i, "number": r["number"], "printed": r["printed"],
                   "name": r["description"], "ocr_number": got}
            (agreed if got == r["number"] else fail).append(row)
        for kk in set(kb) - ka:
            dis.append({"page": i + 1, "printed_page": first + i, "number": kk[0], "description": kb[kk], "pass": "B only"})
    names = {}
    for r in agreed + fail:
        names.setdefault(r["number"], set()).add(am.norm(r["name"]))
    for r in dis:
        names.setdefault(r["number"], set()).add(am.norm(r["description"]))
    conflicts = sorted(n for n, s in names.items() if len(s) > 1)
    keep, seen = [], set()
    for r in agreed:
        if r["number"] in conflicts or r["number"] in seen:
            continue
        seen.add(r["number"])
        keep.append(r)
    json.dump({"doc": sha, "pages": d.page_count, "tables": pages, "agreed": keep, "ocr_fail": fail,
               "disagreed": dis, "conflicts": conflicts}, open(outp, "w"), ensure_ascii=False, indent=1)
    print(sha[:16], "agreed", len(keep), "ocr_fail", len(fail), "disagreed", len(dis), "conflicts", len(conflicts))


if __name__ == "__main__":
    main()

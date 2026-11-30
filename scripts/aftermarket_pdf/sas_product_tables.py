"""SAS Security Products (Sussex) catalogue 2024/25 "Product Code | Model [| ...]" tables.

Each product table has a red header row "Product Code" (one or two lines) followed by "Model" or "Description" and
optional columns (Keys Supplied, Secure Rating, Steel Wheels, Wheel Size, Dimensions ...). Rows: a 7-digit SAS product
code (some GREEN-range codes start with V) in the code column and the model text in the next column on the same
baseline. A model line with no code under a row continues that row (wrapped text).

Pass A: pymupdf words. Pass B: pdfplumber words. Both go through the same column logic (header words give the
columns); only rows both passes give identically are kept.
Held (reported, not loaded): rows of a table whose header has a "Fitted to" column (the replacement-lock page: the
row text "Lock with 3 Keys" only makes sense with the group label, which spans several rows), codes found on a page
outside any product table, and codes printed with two different texts.
Section = the largest-font line of the page (pymupdf dict), e.g. "FORT HITCHLOCK"; header / footer words skipped.
Note: "Replacement barrel lock for AL-KO AK301 & AK351 hitch heads" is fitment to a hitch MODEL, not a numbered
part, so it is never a cross-maker claim.
usage: python3 -I sas_product_tables.py <pdf> <out.json>"""
import hashlib, json, re, sys
from collections import defaultdict

CODE = re.compile(r"^V?\d{7}$")
DESC_HEADS = {"Model", "Description"}


def norm(s):
    return " ".join(s.split())


def mid(w):
    return (w[1] + w[3]) / 2


def fitted_label(W, rules, h, code):
    """Group label of the "Fitted to" column for one row: the words of that column between the horizontal rules
    (spanning the column) above and below the row. None when the rules are missing."""
    fx0, fx1 = h["fitted"]
    # cell rules start at the label column's left edge; they may stop at the Picture column (centred header word)
    ys = sorted({round(y, 1) for y, x0, x1 in rules if abs(x0 - (fx0 + 6)) <= 8 and x1 - x0 >= 0.6 * (fx1 - fx0) and y > h["top"] - 4})
    m = mid(code)
    above = [y for y in ys if y < m]
    below = [y for y in ys if y > m]
    if not above or not below:
        return None
    y0, y1 = max(above), min(below)
    lw = sorted([w for w in W if fx0 <= w[0] < fx1 and y0 < mid(w) < y1], key=lambda w: (mid(w), w[0]))
    lines = []
    for w in lw:
        if lines and abs(lines[-1][0] - mid(w)) < 2.5:
            lines[-1][1].append(w[4])
        else:
            lines.append([mid(w), [w[4]]])
    out = ""
    for _, ws in lines:
        t = " ".join(ws)
        out = t if not out else (f"{out} {t}" if t.startswith("(") else f"{out}, {t}")
    return norm(out) or None


def read_page(W, page_w, guide=False, rules=()):
    """W: list of (x0, top, x1, bottom, text); rules: horizontal rules (y, x0, x1). Returns (rows, held)."""
    rows, held, in_tables = [], [], set()
    prods = sorted([w for w in W if w[4] == "Product"], key=lambda w: (w[1], w[0]))
    heads = []
    for p in prods:
        code = [w for w in W if w[4] == "Code" and abs(w[0] - p[0]) < 4 and 0 <= w[1] - p[1] < 16] + \
               [w for w in W if w[4] == "Code" and abs(w[1] - p[1]) < 3 and 0 < w[0] - p[2] < 8]
        if not code:
            continue
        c = code[0]
        band_top, band_bot = p[1] - 8, max(p[3], c[3]) + 2
        band = [w for w in W if band_top <= w[1] and w[3] <= band_bot + 8 and w[0] > max(p[2], c[2])]
        desc = sorted([w for w in band if w[4] in DESC_HEADS], key=lambda w: w[0])
        if not desc:
            continue
        d = desc[0]
        nxt_prod = [q[0] for q in prods if abs(q[1] - p[1]) < 4 and q[0] > d[0]]
        right_words = [w[0] for w in band if w[0] > d[2] + 4 and w[4] not in DESC_HEADS]
        right = min(right_words + nxt_prod + [page_w]) - 3
        fw = [w for w in W if w[4] == "Fitted" and abs(w[1] - p[1]) < 30 and w[0] < p[0]]
        pic = [w[0] for w in W if w[4] == "Picture" and abs(w[1] - p[1]) < 30 and fw and fw[0][0] < w[0] < p[0]]
        fitted = (fw[0][0] - 6, (min(pic) if pic else p[0]) - 4) if fw else None
        heads.append(dict(x0=p[0] - 8, xd=d[0] - 4, right=right, top=band_bot, fitted=fitted, y=p[1]))
    for h in heads:
        below = [g["y"] for g in heads if g["y"] > h["y"] + 5 and g["x0"] < h["right"] and g["right"] > h["x0"]]
        limit = min(below) - 5 if below else 1e9
        codes = sorted([w for w in W if CODE.match(w[4]) and h["x0"] <= w[0] < h["xd"] and h["top"] - 2 < w[1] < limit],
                       key=lambda w: w[1])
        # table ends at the first vertical gap over 30 pt (first row within 40 pt of the header)
        keep, last = [], h["top"]
        for w in codes:
            if w[1] - last > (40 if not keep else 30):
                break
            keep.append(w); last = w[1]
        if not keep:
            continue
        # the model column starts right after the codes (the header word is often centred in its column)
        xd = min(h["xd"], max(w[2] for w in keep) + 4)
        descw = [w for w in W if xd <= w[0] < h["right"] and h["top"] - 2 < w[1] < last + 30]
        bl = []
        for w in sorted(descw, key=lambda w: (mid(w), w[0])):
            for b in bl:
                if abs(b["m"] - mid(w)) < 2.5:
                    b["w"].append(w); break
            else:
                bl.append({"m": mid(w), "w": [w]})
        code_m = [mid(w) for w in keep]
        texts = defaultdict(list)
        for b in sorted(bl, key=lambda b: b["m"]):
            ws = sorted(b["w"], key=lambda v: v[0])
            # one cell = words from the column start with gaps under 8 pt (word spacing is ~3 pt; the next column's value
            # starts 12 pt or more after the cell text, e.g. "Chokers" | "2500 daN")
            if ws[0][0] > h["xd"] + 15:  # starts right of the model header: another column's value
                continue
            cell = [ws[0]]
            for v in ws[1:]:
                if v[0] - cell[-1][2] > 8:
                    break
                cell.append(v)
            dist = sorted((abs(cm - b["m"]), k) for k, cm in enumerate(code_m))
            if dist[0][0] > 9:
                continue
            if len(dist) > 1 and abs(dist[0][0] - dist[1][0]) < 1.5 and dist[0][0] > 2.5:
                texts[-1].append(b["m"])  # line half-way between two codes: a merged cell
                continue
            texts[dist[0][1]].append(" ".join(v[4] for v in cell))
        merged = -1 in texts or any(not texts.get(k) for k in range(len(keep)))
        joined = [norm(" ".join(texts.get(k, []))) for k in range(len(keep))]
        same = {t for t in joined if t and joined.count(t) > 1}
        for k, w in enumerate(keep):
            in_tables.add(w[4])
            text = norm(" ".join(texts.get(k, [])))
            if h["fitted"]:
                label = fitted_label(W, rules, h, w)
                if label and text:
                    rows.append((w[4], f"{text} [fitted to: {label}]"))
                else:
                    held.append((w[4], "fitted-to group label not read", text))
            elif merged:
                held.append((w[4], "table with merged model cells (one text spans several codes)", text))
            elif text in same:
                held.append((w[4], "same text on two codes in one table (told apart only by tick columns)", text))
            elif guide:
                held.append((w[4], "selector-guide page (fitment)", text))
            else:
                rows.append((w[4], text))
    for w in W:
        if CODE.match(w[4]) and w[4] not in in_tables:
            held.append((w[4], "code outside a product table", ""))
    return rows, held


def sections(path):
    import pymupdf
    out = []
    skip = {"WHEEL", "TOWING HITCH", "CARAVAN", "VEHICLE", "PROPERTY", "UNIVERSAL", "ACCESSORIES", "NOTES"}
    for p in pymupdf.open(path):
        best = (0, "")
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = norm("".join(s["text"] for s in l["spans"]))
                sz = max([s["size"] for s in l["spans"]] or [0])
                if t and t not in skip and t.upper() == t and not t[0].isdigit() and len(t) > 3 and sz > best[0]:
                    best = (sz, t)
        out.append(best[1] or "SAS Security Products catalogue 2024/25")
    return out


def pass_a(path, secs):
    import pymupdf
    res = []
    for i, p in enumerate(pymupdf.open(path)):
        rules = []
        for g in p.get_drawings():
            for it in g["items"]:
                if it[0] == "l" and abs(it[1].y - it[2].y) < 0.5 and abs(it[1].x - it[2].x) > 20:
                    rules.append((it[1].y, min(it[1].x, it[2].x), max(it[1].x, it[2].x)))
                elif it[0] == "re" and it[1].height < 1.5 and it[1].width > 20:
                    rules.append(((it[1].y0 + it[1].y1) / 2, it[1].x0, it[1].x1))
        res.append(read_page([w[:5] for w in p.get_text("words")], p.rect.width, "SELECTOR GUIDE" in secs[i], rules))
    return res


def pass_b(path, secs):
    import pdfplumber
    res = []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(keep_blank_chars=False)]
            rules = [(float(e["top"]), float(e["x0"]), float(e["x1"])) for e in p.edges
                     if e["orientation"] == "h" and e["x1"] - e["x0"] > 20 and e["height"] < 1.5]
            res.append(read_page(ws, float(p.width), "SELECTOR GUIDE" in secs[i], rules))
    return res


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    secs = sections(pdf)
    a, b = pass_a(pdf, secs), pass_b(pdf, secs)
    agreed, held = [], []
    for pi, ((ra, ha), (rb, hb)) in enumerate(zip(a, b)):
        sa, sb = set(ra), set(rb)
        agreed += [(pi + 1,) + r + (secs[pi],) for r in ra if r in sb]
        held += [{"page": pi + 1, "number": r[0], "reason": "pass B differs", "a": r[1]} for r in ra if r not in sb]
        held += [{"page": pi + 1, "number": r[0], "reason": "pass A differs", "b": r[1]} for r in rb if r not in sa]
        held += [{"page": pi + 1, "number": h[0], "reason": h[1], "text": h[2]} for h in ha]
    loaded = {r[1] for r in agreed}
    held = [h for h in held if not (h["reason"] == "code outside a product table" and h["number"] in loaded)]
    descs = defaultdict(set)
    for r in agreed:
        descs[r[1]].add(r[2])
    conflicts = {k: sorted(v) for k, v in descs.items() if len(v) > 1}
    sec_keys, rows, seen, n = {}, [], set(), 0
    for pg, num, desc, sec in agreed:
        if num in conflicts or num in seen:
            continue
        seen.add(num)
        k = sec_keys.setdefault(sec, str(len(sec_keys) + 1))
        n += 1
        rows.append(f"{pg}|{n}|{num}|{desc.replace('|', '/')}|{k}")
    json.dump({"doc": sha, "pages": len(a), "agree": not any(h["reason"].startswith("pass") for h in held),
               "sections": {v: k for k, v in sec_keys.items()}, "rows": "\n".join(rows), "conflicts": conflicts,
               "held": held}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "conflicts": len(conflicts), "held": len(held),
                      "held_reasons": sorted({h["reason"] for h in held})}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

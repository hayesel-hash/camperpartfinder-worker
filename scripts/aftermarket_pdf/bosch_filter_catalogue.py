"""Reader for Bosch Automotive Aftermarket "Filter" catalogue extracts (2023 | 2024 edition, de/en/...):

  B-pages (vehicle application tables): model headings in grey bars (BoschSans-Bold 7.7 pt, left column), rows of
    engine / kW / dates with the Bosch filter per column printed as short code + full number ("P7053 F026407053").
    Used ONLY to decide which Bosch filters belong to the base vehicles in scope (Larry, 29 Nov 2026: Fiat Ducato,
    Ford Transit, Mercedes Sprinter). Vehicle applications are fitment, kept as qualifiers, never interchangeability.
  C-pages (comparison index): three column groups per page, each "comparison number | Bosch number (spaced, e.g.
    1 457 433 790) | short code (S 3790)", under brand headings (grey bars, e.g. "MERCEDES-BENZ", "FRAM"); the page
    header names the brand when the page has no heading of its own. Each row is Bosch's statement that its filter
    corresponds to that brand's number -> relation 'replaces' (Bosch = publisher).

Two passes that must agree: A = pymupdf (spans with font / size for headings, words for rows), B = pdfplumber words
with fontname / size attributes.  Rules:
  - a B-page number counts for scope only under a heading that starts "Ducato", "Sprinter" or "Transit" (not
    "Transit Connect" / "Transit Courier", which are other, smaller vans); the heading context is reset when the page
    header brand changes, so rows whose heading is on a page outside the extract are out of scope;
  - a C-row is staged only when its Bosch number (spaces removed) is printed unspaced on an in-scope B-row of the same
    document, so the stored form is Bosch's own printed form;
  - rows printed before the first heading of a page take the previous page's brand only when the previous page is
    the directly preceding C-page; otherwise they are dropped (brand not printed);
  - comparison numbers printed with spaces are reported as held (storage form undecided), never joined.

usage: python3 -I bosch_filter_catalogue.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

BOSCH_FULL = re.compile(r"^(F\d{9}|\d{10})$")
BOSCH_SPACED = re.compile(r"^(?:\d|F) \d{3} \d{3} \d{3}$")
CODE = re.compile(r"^[A-Z] \d{4}(?:/\d+)?$")
HDR = re.compile(r"^(?:(?P<b1>[A-Z][A-Z-]+) \| (?P<p1>[BC]\d+)|(?P<p2>[BC]\d+) \| (?P<b2>[A-Z][A-Z-]+))$")
GROUPS = (34, 212, 390)  # x of the three C-page column groups (cmp | +79 bosch | +137 code | +178 end)


def in_scope(heading):
    if not heading:
        return False
    if heading.startswith("Transit Connect") or heading.startswith("Transit Courier"):
        return False
    return heading.startswith(("Ducato", "Sprinter", "Transit"))


def lines_of(words, tol=2.0):
    """words: (x0, top, x1, bottom, text, font, size) -> list of (top, [words sorted by x])"""
    out = []
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        for ln in out:
            if abs(ln[0] - w[1]) < tol:
                ln[1].append(w)
                break
        else:
            out.append([w[1], [w]])
    return [(t, sorted(ws, key=lambda w: w[0])) for t, ws in out]


def page_header(words):
    top = [w for w in words if w[1] < 45]
    txt = " ".join(w[4] for w in sorted(top, key=lambda w: w[0]))
    m = HDR.search(txt.replace("  ", " "))
    if not m:
        return None, None
    return (m.group("b1") or m.group("b2")), (m.group("p1") or m.group("p2"))


def b_page(words, ctx):
    """returns (rows, ctx): rows = [(heading, bosch_full)]"""
    hw = [w for w in words if w[5].endswith("BoschSans-Bold") and abs(w[6] - 7.7) < 0.3 and 100 < w[1] < 790]
    heads = sorted((t, " ".join(x[4] for x in ws)) for t, ws in lines_of(hw) if ws[0][0] < 75)
    rows = []
    for w in words:
        if 100 < w[1] < 790 and BOSCH_FULL.match(w[4]) and 5.5 < w[6] < 6.2:
            h = ctx
            for y, t in heads:
                if y <= w[1] + 1.5:
                    h = t
            rows.append((h, w[4]))
    if heads:
        ctx = heads[-1][1]
    return rows, ctx


def c_page(words, prev_brand):
    body = [w for w in words if 60 < w[1] < 800 and w[0] < 565]
    heads = []
    for t, ws in lines_of([w for w in body if "Bold" in w[5] and w[6] > 8.5]):
        txt = " ".join(x[4] for x in ws)
        if len(txt) > 1:  # single letters are the alphabet tab at the page edge
            heads.append((t, ws[0][0], txt))
    rows = []
    for gi, gx in enumerate(GROUPS):
        gw = [w for w in body if gx - 2 <= w[0] < gx + 176 and not ("Bold" in w[5] and w[6] > 8.5)]
        for t, ws in lines_of(gw):
            cmp_ = " ".join(w[4] for w in ws if w[0] < gx + 79)
            bosch = " ".join(w[4] for w in ws if gx + 79 <= w[0] < gx + 137)
            code = " ".join(w[4] for w in ws if w[0] >= gx + 137)
            if not (cmp_ or bosch or code):
                continue
            rows.append({"group": gi + 1, "y": round(t, 1), "cmp": cmp_, "bosch": bosch, "code": code})
    # brand per row: last heading above the row in reading order (group, then y)
    out = []
    for r in rows:
        gx = GROUPS[r["group"] - 1]
        above = [h for h in heads if (h[1] < gx - 2) or (gx - 2 <= h[1] < gx + 176 and h[0] < r["y"])]
        # headings in earlier groups or above in this group
        def order(h):
            g = 0 if h[1] < GROUPS[1] - 2 else (1 if h[1] < GROUPS[2] - 2 else 2)
            return (g, h[0])
        above = sorted(above, key=order)
        r["brand"] = above[-1][2] if above else prev_brand
        r["brand_basis"] = "heading_on_page" if above else ("previous_page" if prev_brand else None)
        out.append(r)
    last = sorted(heads, key=lambda h: (0 if h[1] < GROUPS[1] - 2 else (1 if h[1] < GROUPS[2] - 2 else 2), h[0]))
    return out, (last[-1][2] if last else prev_brand), [h[2] for h in heads]


def words_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                # split spans into words, keeping font / size
                x0, y0, x1, y1 = s["bbox"]
                txt = s["text"]
                if not txt.strip():
                    continue
                chars = s.get("chars")
                parts = txt.split()
                # approximate word boxes by character proportion (only x0 / top are used)
                pos = 0
                for p in parts:
                    i = txt.index(p, pos)
                    pos = i + len(p)
                    wx0 = x0 + (x1 - x0) * i / max(len(txt), 1)
                    out.append((wx0, y0, x1, y1, p, s["font"], s["size"]))
    return out


def words_b(page):
    """pdfplumber works in MediaBox coordinates; shift to the CropBox origin used by pymupdf."""
    cx, cy = float(page.cropbox[0]), float(page.cropbox[1])
    out = []
    for w in page.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5):
        font = w["fontname"].split("+")[-1]
        out.append((w["x0"] - cx, w["top"] - cy, w["x1"] - cx, w["bottom"] - cy, w["text"], font, w["size"]))
    return out


def run(pages_words):
    """pages_words: list of word lists (one per pdf page). Returns comparable structure."""
    scope = {}
    ctx, ctx_brand = None, None
    c_rows, prev_brand, prev_c = [], None, None
    heads_c = {}
    for i, words in enumerate(pages_words):
        brand, pid = page_header(words)
        if pid and pid.startswith("B"):
            if brand != ctx_brand:
                ctx, ctx_brand = None, brand
            rows, ctx = b_page(words, ctx)
            for h, n in rows:
                if in_scope(h):  # headings sit in their maker's section: Ducato (FIAT), Transit (FORD), Sprinter (MERCEDES-BENZ)
                    maker = {"D": "Fiat", "T": "Ford", "S": "Mercedes-Benz"}[h[0]]
                    scope.setdefault(n, set()).add("%s %s" % (maker, h))
        elif pid and pid.startswith("C"):
            num = int(pid[1:])
            consecutive = prev_c is not None and num == prev_c + 1
            pb = prev_brand if consecutive else None
            rows, prev_brand, hs = c_page(words, pb)
            heads_c[i + 1] = hs
            if not hs:  # a page without a heading of its own: the header names its brand
                for r in rows:
                    r["brand"], r["brand_basis"] = brand, "page_header"
                prev_brand = brand
            for r in rows:
                r["page"] = i + 1
                r["printed_page"] = pid
                c_rows.append(r)
            prev_c = num
    return {"scope": {k: sorted(v) for k, v in sorted(scope.items())}, "c_rows": c_rows, "c_heads": heads_c}


BRAND = {"FIAT": "Fiat", "FORD": "Ford", "MERCEDES-BENZ": "Mercedes-Benz", "FRAM": "FRAM", "FILTRON": "FILTRON",
         "MICRONAIR": "MICRONAIR"}


def main(path, out):
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    doc = pymupdf.open(path)
    pdf = pdfplumber.open(path)
    a = run([words_a(p) for p in doc])
    b = run([words_b(p) for p in pdf.pages])
    key = lambda r: (r["page"], r["group"], r["cmp"], r["bosch"], r["code"], r["brand"])
    ka, kb = set(map(key, a["c_rows"])), set(map(key, b["c_rows"]))
    scope_agree = a["scope"].keys() == b["scope"].keys()
    staged, held, dropped = [], [], {"out_of_scope": 0, "no_brand": 0, "passes_disagree": 0, "malformed": 0}
    for r in a["c_rows"]:
        if key(r) not in kb:
            dropped["passes_disagree"] += 1
            continue
        full = r["bosch"].replace(" ", "")
        if full not in a["scope"] or full not in b["scope"]:
            dropped["out_of_scope"] += 1
            continue
        if not BOSCH_SPACED.match(r["bosch"]) or not CODE.match(r["code"]) or not r["cmp"]:
            dropped["malformed"] += 1
            held.append(dict(r, reason="row shape (comparison | Bosch number | code) not clean"))
            continue
        if not r["brand"] or r["brand"] not in BRAND:
            dropped["no_brand"] += 1
            held.append(dict(r, reason="brand not printed for this row" if not r["brand"] else "brand %s not in the loaded set" % r["brand"]))
            continue
        rec = dict(r, bosch_full=full, oem_brand=BRAND[r["brand"]], applications=a["scope"][full])
        if " " in r["cmp"]:
            held.append(dict(rec, reason="comparison number printed with spaces: storage form for %s not decided" % rec["oem_brand"]))
            continue
        staged.append(rec)
    res = {"sha256": sha, "scope_numbers": len(a["scope"]), "scope_agree": scope_agree,
           "c_rows_a": len(ka), "c_rows_b": len(kb), "c_rows_agree": len(ka & kb), "c_heads": a["c_heads"],
           "staged": staged, "held": held, "dropped": dropped, "scope": a["scope"]}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("sha256", "scope_numbers", "scope_agree", "c_rows_a", "c_rows_b", "c_rows_agree", "dropped", "c_heads")}, ensure_ascii=False))
    print("staged", len(staged), "held", len(held))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

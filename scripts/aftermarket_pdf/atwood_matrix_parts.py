"""Two-pass reader for the Atwood 2007 RV Appliance Service and Parts Manual range / oven "Parts Identification"
matrices (split pp 001-093, e.g. pages 65 / 67 / 69 / 71): ITEM | DESCRIPTION | one column per model (one to three
header rows, e.g. "WEDGEWOOD / RV / 1733" or "RA-1732"), each cell a 5-digit Atwood number.

Cell glyphs (fonts decide, not letters): Wingdings "a" after a number = the while-supplies-last symbol, small "OBS"
after a number = obsolete, ZapfDingbats ❖ = order quantity needed (dropped), "*" = order by model, colour and style
(no number, skipped). Description small caps (BLACK, WHITE, "after serial # ...") are kept as printed.

Pass A: pymupdf rawdict characters grouped into words (split on spaces, gaps and font changes).
Pass B: pdfplumber characters grouped the same way by pdfplumber's own extract_words (split on font changes).
Both passes then use the same page logic: lines by baseline, model columns = clusters of number x-centres, labels =
header tokens above each column, item = token left of the description column, description = text tokens outside
the number band. A line with numbers but no description, or any unexpected token inside the number band, is held.

Only (page, item, number, description, models) rows given identically by both passes are kept. A number printed in
several rows keeps one row when every description agrees after removing "(after / before serial # ...)" notes;
otherwise it is held. Output: supplied-documents drop JSON (rows page|n|number|description|section).

usage: python3 -I atwood_matrix_parts.py <pdf> <out.json> <page> [<page> ...]   (1-based pdf pages)
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^\d{5}$")
QTY = re.compile(r"^[()]\d{1,2}\)$")
ITEM = re.compile(r"^(\d{1,2}(?:-?[A-H])?|N/?S|\d{1,2}(?:/\d{1,2})+)$")
SERIAL = re.compile(r"\(\s*(?:after|before) serial\s*#?\s*[A-Z0-9]+\s*\)", re.I)
GLYPH_FONTS = ("Dingbat", "Wingding", "Symbol")


def is_glyph_font(f: str) -> bool:
    return any(g.lower() in f.lower() for g in GLYPH_FONTS)


# ---------------------------------------------------------------- pass A / B tokenisers
def tokens_pymupdf(page) -> list[dict]:
    out = []
    raw = page.get_text("rawdict")
    for b in raw["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                cur = None
                for c in s["chars"]:
                    ch = c["c"]
                    x0, y0, x1, y1 = c["bbox"]
                    if ch.isspace():
                        cur = None
                        continue
                    if cur is not None and (x0 - cur["x1"] > 1.2):
                        cur = None
                    if cur is None:
                        cur = {"text": "", "x0": x0, "x1": x1, "top": y0, "bottom": y1, "font": s["font"],
                               "size": s["size"]}
                        out.append(cur)
                    cur["text"] += ch
                    cur["x1"] = x1
    return out


def tokens_pdfplumber(ppage) -> list[dict]:
    words = ppage.extract_words(keep_blank_chars=False, x_tolerance=1.2, y_tolerance=2,
                                extra_attrs=["fontname", "size"])
    return [{"text": "a" if w["text"] == "(cid:97)" else w["text"], "x0": w["x0"], "x1": w["x1"], "top": w["top"], "bottom": w["bottom"],
             "font": w["fontname"], "size": w["size"]} for w in words]


# ---------------------------------------------------------------- page logic (shared)
def lines_of(tokens: list[dict]) -> list[list[dict]]:
    toks = sorted(tokens, key=lambda t: (round(t["bottom"], 1), t["x0"]))
    lines: list[list[dict]] = []
    for t in toks:
        # small caps / OBS sit ~1 pt higher at the top but share the baseline (bottom) within ~1.5 pt
        for L in lines:
            if abs(L[0]["bottom"] - t["bottom"]) <= 2.2:
                L.append(t)
                break
        else:
            lines.append([t])
    for L in lines:
        L.sort(key=lambda t: t["x0"])
    lines.sort(key=lambda L: L[0]["bottom"])
    return lines


def text_of(L):
    return " ".join(t["text"] for t in L)


def read_page(tokens: list[dict], pno: int) -> dict:
    lines = lines_of(tokens)
    head = None
    for i, L in enumerate(lines):
        up = [t["text"].upper() for t in L]
        if "DESCRIPTION" in up or "ITEM" in up:  # p71 prints no ITEM, the water-heater p49 no DESCRIPTION
            head = i
            break
    if head is None:
        return {"rows": [], "held": [], "title": None, "why": "no ITEM / DESCRIPTION header"}
    title = None
    for L in lines[:head]:
        s = text_of(L)
        if re.search(r"Parts? (Identification|Reference)", s, re.I):
            title = s
    # data lines: from the first line below the header holding a 5-digit number to the legend
    first = None
    for i in range(head + 1, len(lines)):
        if any(NUM.match(t["text"]) for t in lines[i]):
            first = i
            break
    end = len(lines)
    for i in range(first or head, len(lines)):
        s = text_of(lines[i])
        if "Not shown in illustration" in s or re.match(r"^N/S Not shown", s):
            end = i
            break
    if first is None:
        return {"rows": [], "held": [], "title": title, "why": "no numbers"}
    data = lines[first:end]
    hdr_top = lines[head][0]["top"] - 16  # upper header rows (WEDGEWOOD / RV) sit ~11 pt above the ITEM line
    header_lines = [L for L in lines[:first] if L[0]["bottom"] >= hdr_top
                    and not re.search(r"Parts? (Identification|Reference)", text_of(L), re.I)
                    and not (L[0]["x1"] < L[-1]["x0"] and ITEM.match(L[0]["text"]) and L[0]["text"] != "ITEM")]
    # model columns: clusters of number x-centres
    cx = sorted((t["x0"] + t["x1"]) / 2 for L in data for t in L if NUM.match(t["text"]))
    cols: list[list[float]] = []
    for x in cx:
        if cols and x - cols[-1][-1] <= 12:
            cols[-1].append(x)
        else:
            cols.append([x])
    cols = [c for c in cols if len(c) >= 2]
    centres = [sum(c) / len(c) for c in cols]
    band_l = min(t["x0"] for L in data for t in L if NUM.match(t["text"])) - 10
    band_r = max(t["x1"] for L in data for t in L if NUM.match(t["text"])) + 16
    # header labels per column: in each header row, the token covering the column centre, else the nearest (<= 60 pt)
    labels = []
    for c in centres:
        parts = []
        for L in header_lines:
            pool = [t for t in L if t["x0"] > band_l - 40 and not is_glyph_font(t["font"])
                    and t["text"].upper() not in ("ITEM", "DESCRIPTION")]
            cand = [t for t in pool if t["x0"] - 8 <= c <= t["x1"] + 8 or abs((t["x0"] + t["x1"]) / 2 - c) <= 26]
            if not cand:
                near = [t for t in pool if abs((t["x0"] + t["x1"]) / 2 - c) <= 60]
                cand = sorted(near, key=lambda t: abs((t["x0"] + t["x1"]) / 2 - c))[:1]
            if cand:
                parts.append(" ".join(t["text"] for t in sorted(cand, key=lambda t: t["x0"])))
        labels.append(" ".join(parts))
    # only clusters with a header label are model columns (numbers inside "NLA use 51581" notes cluster too)
    keep = [k for k, lab in enumerate(labels) if lab]
    if keep:  # always: a lone number in a description ("NLA use 51581") must not widen the band
        cols = [cols[k] for k in keep]
        centres = [centres[k] for k in keep]
        labels = [labels[k] for k in keep]
        lo, hi = min(cols[0]) - 12, max(cols[-1]) + 12
        nums = [t for L in data for t in L if NUM.match(t["text"]) and lo <= (t["x0"] + t["x1"]) / 2 <= hi]
        band_l = min(t["x0"] for t in nums) - 10
        band_r = max(t["x1"] for t in nums) + 16
    # description column left edge: most common x0 of the first non-item text token
    firsts = []
    for L in data:
        for t in L:
            if t["x0"] >= band_l:
                break
            if ITEM.match(t["text"]) and t is L[0]:
                continue
            firsts.append(round(t["x0"]))
            break
    right = sum(1 for L in data if any(t["x0"] > band_r and not is_glyph_font(t["font"]) for t in L))
    desc_right = right > len(firsts)  # description printed right of the numbers (p52, p75, water heaters)
    desc_l = band_r if desc_right else (collections.Counter(firsts).most_common(1)[0][0] if firsts else band_l)
    right_limit = 10_000
    hdr_right = sorted((t for L in header_lines for t in L if t["x0"] > band_r), key=lambda t: t["x0"])
    groups = []
    for t in hdr_right:
        if groups and t["x0"] - groups[-1][-1]["x1"] <= 60:
            groups[-1].append(t)
        else:
            groups.append([t])
    if desc_right and len(groups) >= 2:
        right_limit = groups[1][0]["x0"] - 12  # e.g. the French column (ALLUMAGE PAR ÉTINCELLE) on p49
    rows, held = [], []
    item = None
    prev_desc_only = False
    for L in data:
        zone = [t for t in L if t["x1"] <= (band_l if desc_right else desc_l - 3)]
        ztext = "".join(t["text"] for t in zone)
        item_toks = zone if zone and ITEM.match(ztext) else []
        if item_toks:
            item = ztext
        elif zone:
            item = ztext  # an item printed as e.g. "??": kept as printed, that line itself is held
        desc_toks, band_toks, odd = [], [], []
        for t in L:
            if t in item_toks:
                continue
            mid = (t["x0"] + t["x1"]) / 2
            if band_l <= mid <= band_r:
                band_toks.append(t)
            elif t["x0"] >= desc_l - 3 and t["x0"] < right_limit:
                desc_toks.append(t)
            elif t["x0"] >= right_limit:
                continue
            else:
                odd.append(t)
        words = []
        for t in desc_toks:
            if is_glyph_font(t["font"]):
                if t["text"] == "a":
                    words.append("(while supplies last)")
                continue  # ❖ order quantity needed, ❋ / ◆ footnote marks
            words.append("(obsolete)" if t["text"] == "OBS" else t["text"])
        desc = " ".join(words)
        desc = re.sub(r"\s+", " ", desc).strip()
        desc = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", desc))
        desc = re.sub(r"\s+,", ",", desc)
        cells = []  # [number, col, notes]
        for t in band_toks:
            tx = t["text"]
            if NUM.match(tx) and not is_glyph_font(t["font"]):
                mid = (t["x0"] + t["x1"]) / 2
                col = min(range(len(centres)), key=lambda k: abs(centres[k] - mid)) if centres else 0
                cells.append([tx, col, set(), t])
            elif tx == "OBS" or (is_glyph_font(t["font"]) and tx in ("a", "❖")):
                left = [c for c in cells if -1.5 <= t["x0"] - c[3]["x1"] <= 6]
                if not left:
                    odd.append(t)
                    continue
                if tx == "OBS":
                    left[-1][2].add("obsolete")
                elif tx == "a":
                    left[-1][2].add("while supplies last")
            elif tx in ("*", "∗", "TBD", "NA"):
                continue  # NA = not used on that model (DV 20 left rear burner, p79)
            elif QTY.match(tx) and [c for c in cells if -1.5 <= t["x0"] - c[3]["x1"] <= 8]:
                continue  # printed order quantity right after the number ("56380 (2)", misprinted ")3)" on p79): dropped
            else:
                odd.append(t)
        if not cells:
            prev_desc_only = bool(desc)
            continue
        if re.search(r"\b\d{5}\b", desc):
            odd.append({"text": "number inside the description (NLA / use ...)"})
        if odd or not desc or not item:
            held.append({"page": pno, "item": item, "line": text_of(L), "odd": [o.get("text") for o in odd],
                         "why": "unexpected token" if odd else ("no description" if not desc else "no item")})
            prev_desc_only = False
            continue
        bynum = collections.OrderedDict()
        for num, col, notes, _ in cells:
            e = bynum.setdefault(num, {"cols": [], "notes": set()})
            e["cols"].append(labels[col] if col < len(labels) else str(col))
            e["notes"] |= notes
        for num, e in bynum.items():
            rows.append({"page": pno, "item": item, "number": num, "desc": desc,
                         "notes": sorted(e["notes"]), "models": e["cols"]})
        prev_desc_only = False
    return {"rows": rows, "held": held, "title": title, "labels": labels, "desc_left": desc_l}


def key(r):
    return (r["page"], r["item"], r["number"], r["desc"], tuple(r["notes"]), tuple(r["models"]))


def main():
    pdf, outp = sys.argv[1], sys.argv[2]
    pages = [int(p) for p in sys.argv[3:]]
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, held, diffs, titles = [], [], [], {}
    for p in pages:
        a = read_page(tokens_pymupdf(doc[p - 1]), p)
        b = read_page(tokens_pdfplumber(pl.pages[p - 1]), p)
        titles[p] = a["title"]
        ka = collections.Counter(key(r) for r in a["rows"])
        kb = collections.Counter(key(r) for r in b["rows"])
        both = ka & kb
        for r in a["rows"]:
            if both[key(r)] > 0:
                both[key(r)] -= 1
                agreed.append(r)
        only = (ka - kb) + (kb - ka)
        for k in only:
            diffs.append({"page": p, "row": list(map(str, k)), "in": "A" if k in ka else "B"})
        held += a["held"] + [h | {"pass": "B"} for h in b["held"] if h not in a["held"]]
    # one row per number; descriptions must agree (serial-break notes aside)
    by = collections.defaultdict(list)
    for r in agreed:
        by[r["number"]].append(r)
    final, conflicts = [], []
    QTY = re.compile(r"\s*\((?:\d+ ?|includes \d+)\)", re.I)

    def loose(d):  # case, spacing, punctuation and printed quantities aside
        return re.sub(r"[^a-z0-9]", "", QTY.sub("", SERIAL.sub("", d)).lower())

    for num, rs in by.items():
        descs = [r["desc"] for r in rs]
        if len({loose(d) for d in descs}) != 1:
            conflicts.append({"number": num, "descriptions": sorted(set(descs)),
                              "pages": sorted({r["page"] for r in rs})})
            continue
        d = rs[0]["desc"]
        if len({SERIAL.sub("", x) for x in descs}) > 1 or len(set(descs)) > 1:
            d = re.sub(r"\s+", " ", SERIAL.sub("", d)).strip()
            if len({QTY.sub("", SERIAL.sub("", x)).strip() for x in descs} | {SERIAL.sub("", x).strip() for x in descs}) > 1 \
                    and len({re.findall(r"\((\d+ ?)\)", x).__str__() for x in descs}) > 1:
                d = re.sub(r"\s+", " ", QTY.sub("", d)).strip()  # quantities differ between rows: name without them
        notes = sorted({n for r in rs for n in r["notes"]})
        r0 = rs[0]
        where = collections.OrderedDict()
        for r in rs:
            w = where.setdefault((r["page"], r["item"]), [])
            for m in r["models"]:
                if m not in w:
                    w.append(m)
        final.append({"page": r0["page"], "item": r0["item"], "number": num,
                      "description": d + "".join(f" ({n})" for n in notes),
                      "where": [{"page": pg, "item": it, "models": ms} for (pg, it), ms in where.items()],
                      "printed_rows": len(rs)})
    sections, lines = {}, []
    final.sort(key=lambda r: (r["page"], r["number"]))
    for i, r in enumerate(final):
        sk = f"s{r['page']}_{i}"
        title = titles.get(r["page"]) or "Parts Identification"
        sections[sk] = f"{title} (pdf p{r['page']}); " + "; ".join(
            f"pdf p{w['page']} item {w['item']}: {', '.join(w['models'])}" for w in r["where"])
        assert "|" not in r["description"] and "|" not in sections[sk]
        lines.append(f"{r['page']}|{2000 + i}|{r['number']}|{r['description']}|{sk}")
    out = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "numbers": len(final),
           "sections": sections, "rows": "\n".join(lines), "diffs": diffs, "held": held,
           "conflicts": conflicts, "final": final}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"numbers": len(final), "agreed_rows": len(agreed), "diffs": len(diffs), "held": len(held),
                      "conflicts": len(conflicts)}))


if __name__ == "__main__":
    main()

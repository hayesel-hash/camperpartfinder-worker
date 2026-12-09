"""LILIE (wassertuning) catalogue product cards -> supplied-documents rows (LILIE's own "# NNNNN" article numbers).

Layout (LILIE caravan water catalogue 2025 chapter / 2026 catalogue): cards in columns. Each card has a heading in white
condensed type on a blue bar ("CLASSICSERIE(TM) WeissGELB" / "Pumpkopf | TW-Zertifiziert"), a picture, then table rows
separated by thin horizontal rules. A row starts with the bold "# <number>" and its cell text (wrapping lines included)
runs down to the next rule: "# 11401 passend fuer: LP204(M) + LS204(M)".

Name = card heading + " - " + row text (number removed), lines joined as printed (a line-end hyphen is kept and joined).
Held, never guessed:
  - a number with no card heading straight above it in the same column ("no card heading");
  - a row whose text has no letters (spec-matrix rows "18 19 23 3/4" under rotated column labels) ("matrix row");
  - a number printed with two different names in one document ("number printed with two names").
Pass A: pymupdf spans (colour, font, size) + pymupdf drawings for the rules.
Pass B: pdfplumber words with font / colour attributes + pdfplumber line edges.
Only rows both passes give identically are returned.

usage: python3 -I lilie_product_cards.py <pdf> <out.json> <label>
"""
import hashlib
import json
import re
import sys

NUM = re.compile(r"^#\s?([A-Z]{0,3}\d{2,9}[A-Z]{0,2})(?=$|[\s,;])")
WS = re.compile(r"\s+")
HEAD_MIN = 7.5  # card headings: 10 pt in the 2025 chapter, 8 pt in the 2026 catalogue


def clean(s):
    return WS.sub(" ", s.replace("­", "").replace("\t", " ")).strip()


def join_lines(lines):
    out = ""
    for t in lines:
        t = clean(t)
        if not t:
            continue
        if not out:
            out = t
        elif out.endswith("-") and not out.endswith(" -"):
            out += t
        else:
            out += " " + t
    return out


def build(lines, headings, rules, page_no):
    """lines: [(x0, top, bottom, text, bold)] body text lines; headings: [(x0, top, bottom, text)] heading lines;
    rules: [(x0, x1, y)] horizontal rules. -> (rows, held)"""
    rows, held = [], []
    # merge collinear rule pieces (one rule per table cell) into whole rules
    merged = []
    for r in sorted(rules, key=lambda r: (round(r[2] * 2), r[0])):
        if merged and abs(merged[-1][2] - r[2]) < 0.6 and r[0] <= merged[-1][1] + 3:
            m0 = merged[-1]
            merged[-1] = (m0[0], max(m0[1], r[1]), m0[2])
        else:
            merged.append(r)
    rules = merged
    # heading blocks: same x0 (+-3), vertically adjacent (gap < 5)
    hs = sorted(headings, key=lambda h: (round(h[0]), h[1]))
    blocks = []
    for h in sorted(headings, key=lambda h: (h[1], h[0])):
        for b in blocks:
            if abs(b["x0"] - h[0]) <= 3 and -4 <= h[1] - b["bottom"] < 5:
                b["lines"].append(h[3]); b["bottom"] = h[2]
                break
        else:
            blocks.append({"x0": h[0], "top": h[1], "bottom": h[2], "lines": [h[3]]})
    for ln in lines:
        x0, top, bottom, text, bold = ln
        m = NUM.match(text)
        if not m or not bold:
            continue
        num = m.group(1)
        # card heading: nearest block above with the same left edge
        cands = [b for b in blocks if abs(b["x0"] - x0) <= 4 and b["bottom"] <= top + 1]
        if not cands:
            held.append({"page": page_no, "number": num, "reason": "no card heading", "text": text})
            continue
        hb = max(cands, key=lambda b: b["bottom"])
        # rules crossing the number's left edge
        span = [r for r in rules if r[0] - 1 <= x0 <= r[1] and r[1] - r[0] > 25]
        above = [r for r in span if r[2] <= top + 1.5]
        below = [r for r in span if r[2] >= bottom - 1.5]
        if not above or not below:
            held.append({"page": page_no, "number": num, "reason": "no cell rules", "text": text})
            continue
        ra = max(above, key=lambda r: r[2]); rb = min(below, key=lambda r: r[2])
        if ra[2] < hb["bottom"] - 2:
            held.append({"page": page_no, "number": num, "reason": "cell starts above its heading", "text": text})
            continue
        # the cell ends at the rule's end, at the next card heading on the same bar or the next number to the right
        stops = [rb[1]] + [b["x0"] for b in blocks if b["x0"] > x0 + 10 and abs(b["top"] - hb["top"]) < 3]
        stops += [l[0] for l in lines if l[0] > x0 + 10 and NUM.match(clean(l[3])) and ra[2] < (l[1] + l[2]) / 2 < rb[2]]
        cx0, cx1 = x0 - 4, min(stops) - 1
        cell = [l for l in lines if cx0 <= l[0] < cx1 and ra[2] - 0.5 < (l[1] + l[2]) / 2 < rb[2] + 0.5]
        cell.sort(key=lambda l: (round(l[1]), l[0]))
        # other numbers in the same cell -> not a single-number row
        others = [l for l in cell if l is not ln and NUM.match(clean(l[3]))]
        if others:
            held.append({"page": page_no, "number": num, "reason": "several numbers in one cell", "text": text})
            continue
        stray = [l for l in cell if abs(l[0] - x0) > 4 and abs(l[2] - bottom) > 1.5]
        if stray:
            held.append({"page": page_no, "number": num, "reason": "cell text from another column", "text": text})
            continue
        if re.search(r"(?<!für )(?<!mit )#\s?[A-Z]{0,3}\d", text[m.end():]):
            held.append({"page": page_no, "number": num, "reason": "several numbers in one cell", "text": text})
            continue
        parts = []
        for l in cell:
            t = l[3]
            if l is ln:
                t = t[m.end():]
            parts.append(t)
        rest = join_lines(parts).lstrip(",; ")
        head = join_lines(hb["lines"])
        if rest and not re.search(r"[A-Za-zÄÖÜäöüß]{2,}", rest):
            held.append({"page": page_no, "number": num, "reason": "matrix row (column labels needed)",
                         "text": f"{head} | {rest}"})
            continue
        name = head if not rest else f"{head} - {rest}"
        toks = rest.split()
        numeric = [t for t in toks if re.fullmatch(r"[\d.,/x½¼¾˝\"()<>-]+", t) and re.search(r"[\d½¼¾]", t)]
        if len(numeric) >= 3 and 2 * len(numeric) >= len(toks):
            held.append({"page": page_no, "number": num, "reason": "matrix row (column labels needed)", "text": name})
            continue
        if re.match(r"^\d[\d,./ ]*\s?V\b", head):
            held.append({"page": page_no, "number": num, "reason": "pump spec-bar heading (model name printed elsewhere)",
                         "text": name})
            continue
        if len(toks) > 12:
            held.append({"page": page_no, "number": num, "reason": "long cell text (description sentence)", "text": name})
            continue
        if not re.search(r"[A-Za-zÄÖÜäöüß]{4,}", name):
            held.append({"page": page_no, "number": num, "reason": "name has no product word", "text": name})
            continue
        rows.append((page_no, num, name))
    return rows, held


def is_heading_span(color_white, size, font):
    return color_white and HEAD_MIN <= size <= 11.5 and "Cond" in font


def pass_a(page, page_no):
    lines, heads = [], []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            x0 = min(s["bbox"][0] for s in sp); top = min(s["bbox"][1] for s in sp); bot = max(s["bbox"][3] for s in sp)
            text = "".join(s["text"] for s in l["spans"])
            if all(s["color"] == 0xFFFFFF for s in sp):
                if any(is_heading_span(True, s["size"], s["font"]) for s in sp):
                    heads.append((x0, top, bot, text))
                continue
            bold = "Bold" in sp[0]["font"] or "Black" in sp[0]["font"]
            lines.append((x0, top, bot, text, bold))
    rules = []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "l":
                a, c = it[1], it[2]
                if abs(a.y - c.y) < 0.6 and abs(a.x - c.x) > 25:
                    rules.append((min(a.x, c.x), max(a.x, c.x), (a.y + c.y) / 2))
            elif it[0] == "re":
                r = it[1]
                if r.height < 1.2 and r.width > 25:
                    rules.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
    return build(lines, heads, rules, page_no)


def pass_b(pl_page, page_no):
    words = pl_page.extract_words(keep_blank_chars=True, use_text_flow=False, extra_attrs=["fontname", "size",
                                                                                              "non_stroking_color"])

    def white(c):
        if c is None:
            return False
        c = tuple(c) if isinstance(c, (list, tuple)) else (c,)
        if not all(isinstance(v, (int, float)) for v in c):  # pattern / separation colour names (2021 catalogue): not white
            return False
        return all(abs(v - 1) < 0.02 for v in c) and len(c) in (1, 3) or (len(c) == 4 and all(abs(v) < 0.02 for v in c))

    # group words into lines by baseline (bottom within 1.2) and x-adjacency (gap < 6)
    groups = []
    for w in sorted(words, key=lambda w: (-w["size"], w["x0"])):
        for g in groups:
            same = abs(g["bottom"] - w["bottom"]) < 1.6 or (w["top"] >= g["top"] - 1 and w["bottom"] <= g["bottom"] + 1.5)
            if same and g["x0"] - 6 <= w["x0"] <= g["x1"] + 6 and g["white"] == white(w["non_stroking_color"]):
                g["ws"].append(w); g["x1"] = max(g["x1"], w["x1"]); g["x0"] = min(g["x0"], w["x0"])
                break
        else:
            groups.append({"bottom": w["bottom"], "top": w["top"], "x0": w["x0"], "x1": w["x1"], "ws": [w],
                           "white": white(w["non_stroking_color"])})
    lines, heads = [], []
    for g in groups:
        ws = sorted(g["ws"], key=lambda w: w["x0"])
        text = ""
        for i, w in enumerate(ws):
            if i and w["x0"] - ws[i - 1]["x1"] > 1.0 and not text.endswith(" "):
                text += " "
            text += w["text"]
        x0 = ws[0]["x0"]; top = min(w["top"] for w in ws); bot = max(w["bottom"] for w in ws)
        if g["white"]:
            if any(HEAD_MIN <= w["size"] <= 11.5 and "Cond" in w["fontname"] for w in ws):
                heads.append((x0, top, bot, text))
            continue
        f = ws[0]["fontname"]
        lines.append((x0, top, bot, text, "Bold" in f or "Black" in f))
    rules = [(e["x0"], e["x1"], e["top"]) for e in pl_page.edges if e["orientation"] == "h" and e["x1"] - e["x0"] > 25
             and e["object_type"] == "line"]
    return build(lines, heads, rules, page_no)


def main(pdf, outp, label, first_page="1"):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a_rows, b_rows, held, pages_read = [], [], [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            a, ha = pass_a(page, i + 1)
            b, hb = pass_b(pl.pages[i], i + 1)
            if a or b or ha or hb:
                pages_read.append(i + 1)
            a_rows += a; b_rows += b
            held += ha + [h for h in hb if h not in ha]
    sb, sa = set(b_rows), set(a_rows)
    agree = [r for r in a_rows if r in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass A only)", "text": r[2]} for r in a_rows if r not in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "text": r[2]} for r in b_rows if r not in sa]
    seen = {}
    for p, n, d in agree:
        seen.setdefault(n, set()).add(d)
    conflict = {n for n, ds in seen.items() if len(ds) > 1}
    held += [{"number": n, "reason": "number printed with two names", "text": " | ".join(sorted(seen[n]))} for n in sorted(conflict)]
    heldnums = {h["number"] for h in held}
    lines, done, k = [], set(), {}
    for p, n, d in agree:
        if n in conflict or n in done:
            continue
        done.add(n)
        k[p] = k.get(p, 0) + 1
        lines.append(f"{p}|{k[p]}|{n}|{d.replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": bool(agree) and len(agree) == len(a_rows) == len(b_rows),
           "pages_read": pages_read, "pass_a": len(a_rows), "pass_b": len(b_rows), "rows_agree": len(agree),
           "sections": {"0": f"{label}: product cards"}, "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({k2: out[k2] for k2 in ("pass_a", "pass_b", "rows_agree", "agree")} | {"rows": len(lines),
                                                                                             "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

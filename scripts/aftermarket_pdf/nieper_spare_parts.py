"""Two-pass reader for NIEPER-Achsen "Original-Ersatzteile / Original spare parts" (Achsenfabrik H. & F. Nieper, Solingen;
catalogue 07F, February 2026; Michael's folder "Nieper - Original Axle and Brake Spare Parts Catalogue 07F February 2026.pdf").

Layout: one exploded drawing per page with a parts table "Nr. | Bezeichnung / Description | Anz. | Art.-Nr. | Preis / St."
(second header line "No. | Qty. | Item No. | Price/pcs."); German / English names on one line ("Radnabe R950/ Wheel hub").
The page heading under the running title names the assembly ("Radnabe / Wheel hub R950") and a page code (G30) is printed
under the table. Art.-Nr. is Nieper's own number (8 digits, e.g. 98006600). Prices are not read.

Pass A: pymupdf words; Pass B: pdfplumber words. Each pass finds the header words itself (Nr. / Anz. / Art.-Nr. / Preis),
groups words into lines by baseline, and reads a row when the line starts with an item number left of the description,
has exactly one token of part-number shape in the Art.-Nr. column and letters in the description band. A following
line with description words only (no item number, no Art.-Nr.) is a wrapped name and is joined to the row above.
Only rows both passes give identically are kept; a number printed with two different names is held.
Name = description + " [<page heading>, <page code>]".

usage: python3 -I nieper_spare_parts.py <pdf> <out.json>
"""
import collections
import hashlib
import json
import re
import sys

ARTNR = re.compile(r"^\d{6,9}$|^\d{2,3}\.\d{3}\.\d{2,3}$")
POS = re.compile(r"^(?:\d{1,3}[a-z]?|-)$")  # "-" = kit / set row without a drawing callout (Bremsbackensatz je Achse)
CODE = re.compile(r"^[A-Z]\d{2}(?:\s?-[A-Z])?$")


def rows_from(words, page):
    """words: list of (x0, top, x1, bottom, text). Returns (rows, held)."""
    hdr = {}
    for x0, top, x1, bot, t in words:
        t = "Art.-Nr." if t == "Art.nr." else t  # overrun-device pages print "Art.nr."
        if t in ("Nr.", "Anz.", "Art.-Nr.", "Preis") and t not in hdr:
            hdr[t] = (x0, top, x1, bot)
    if not {"Nr.", "Anz.", "Art.-Nr.", "Preis"} <= set(hdr):
        return [], []
    htop = hdr["Art.-Nr."][1]
    if abs(hdr["Anz."][1] - htop) > 2 or abs(hdr["Preis"][1] - htop) > 2:
        return [], [{"page": page, "reason": "header words not on one line"}]
    desc_lo, desc_hi = hdr["Nr."][2] + 2, hdr["Anz."][0] - 3
    art_lo, art_hi = hdr["Art.-Nr."][0] - 6, hdr["Preis"][0] - 3
    body = [w for w in words if w[1] > htop + 20]  # skip the two header lines
    lines = collections.defaultdict(list)
    for w in body:
        key = round(w[3] * 2) / 2  # bottom, half-point buckets
        for k in list(lines):
            if abs(k - w[3]) < 1.5:
                key = k
                break
        lines[key].append(w)
    rows, held, cur = [], [], None
    for k in sorted(lines):
        ws = sorted(lines[k], key=lambda w: w[0])
        if any(w[4].startswith("Preisangaben") for w in ws):
            break
        pos = [w[4] for w in ws if w[2] <= desc_lo + 1]
        desc = [w[4] for w in ws if desc_lo - 1 <= w[0] < desc_hi]
        art = [w[4] for w in ws if art_lo <= w[0] < art_hi]
        if pos and len(pos) == 1 and POS.match(pos[0]):
            if cur:
                rows.append(cur)
            cur = None
            if len(art) != 1 or not ARTNR.match(art[0]):
                held.append({"page": page, "reason": "Art.-Nr. cell not one number", "text": " ".join(desc) + f" {art}"})
                continue
            if not re.search(r"[A-Za-zÄÖÜäöüß]", " ".join(desc)):
                held.append({"page": page, "reason": "no name", "number": art[0]})
                continue
            cur = [page, art[0], " ".join(desc)]
        elif desc and not pos and not art and cur:
            cur[2] += " " + " ".join(desc)
        elif cur:
            rows.append(cur); cur = None
    if cur:
        rows.append(cur)
    return [tuple(r) for r in rows], held


def page_heading(page):
    lines = [l.strip() for l in page.get_text().split("\n") if l.strip()]
    head = lines[1] if len(lines) > 1 and lines[0].startswith("NIEPER-Achsen") else ""
    code = next((l for l in lines if CODE.match(l)), "")
    return head, code


def main(pdf, outp):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a_rows, b_rows, held, heads = [], [], [], {}
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            wa = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
            ra, ha = rows_from(wa, i + 1)
            wb = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[i].extract_words(keep_blank_chars=False)]
            rb, hb = rows_from(wb, i + 1)
            heads[i + 1] = page_heading(page)
            a_rows += ra; b_rows += rb
            held += ha + [h for h in hb if h not in ha]
    sa, sb = collections.Counter(a_rows), collections.Counter(b_rows)
    agree = [r for r in a_rows if r in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass A only)", "text": r[2]} for r in a_rows if r not in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "text": r[2]} for r in b_rows if r not in sa]
    names = collections.defaultdict(set)
    for pg, num, name in agree:
        names[num].add("".join(name.split()).casefold())
    conflict = {n for n, v in names.items() if len(v) > 1}
    held += [{"number": n, "reason": "number printed with two names", "text": " | ".join(sorted(names[n]))} for n in sorted(conflict)]
    lines, seen, k, where = [], set(), {}, collections.defaultdict(list)
    for pg, num, name in agree:
        h, c = heads[pg]
        where[num].append(", ".join(x for x in (h, c) if x))
    for pg, num, name in agree:
        if num in conflict or num in seen:
            continue
        seen.add(num)
        k[pg] = k.get(pg, 0) + 1
        ws = list(dict.fromkeys(where[num]))
        ctx = "; ".join(ws[:2]) + (f"; +{len(ws) - 2} more assemblies" if len(ws) > 2 else "")
        desc = f"{name} [{ctx}]" if ctx else name
        lines.append(f"{pg}|{k[pg]}|{num}|{desc.replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "pass_a": len(a_rows), "pass_b": len(b_rows), "rows_agree": len(agree),
           "agree": len(agree) == len(a_rows) == len(b_rows), "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({x: out[x] for x in ("pass_a", "pass_b", "rows_agree", "agree")} | {"rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])

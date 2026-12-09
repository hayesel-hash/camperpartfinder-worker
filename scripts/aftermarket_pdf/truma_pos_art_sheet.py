"""Two-pass reader for Truma German web-printed spare-parts sheets "<Gerät>" with a table
   Pos. | Art.-Nr. | Benennung | Information
(e.g. "Ultraheat für S 3002 / S 5002", printed from a Truma parts CD/viewer to PDF on 22-6-2012, footer
"file://C:\\Documents and Settings\\...  22-6-2012", "Page 1 of 2"). No ruled grid; page 2 continues the table without
a header row (the page-1 header columns are reused).

Row assembly (same in both passes, only the word source differs):
  - columns from the header words "Pos.", "Art.-Nr.", "Benennung", "Information" (first page that has them);
  - a row starts at a line whose first word is a 2-digit Pos ("01", "10") in the Pos column and whose Art.-Nr. cell is a
    Truma number (ddddd-ddddd or ddddd-dd, e.g. 34201-01); following lines without a Pos are continuation lines of the
    Benennung / Information cells ("Bedienteil Ultraheat" / "(Kontinent)");
  - footer lines ("Page n of m", the date, "file://...") end the table on that page.
  - Truma placeholders 00000-nnnnn ("nur über Truma UK zu bestellen", "nicht mehr lieferbar") are not part numbers:
    skipped and counted.
Description = Benennung + " (" + Information + ")" when there is information. A number printed twice with different
text on the sheet is held. Pass A: pymupdf words; pass B: pdfplumber words; only rows both passes give identically are
returned.
usage: python3 -I truma_pos_art_sheet.py <pdf> <out.json> "<label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

POS = re.compile(r"^(\d{2}[a-z]?|x)$")  # "x" = part without illustration ("Beipack ... ohne Abbildung"), 8 Dec 2026
ART = re.compile(r"^\d{5}-(\d{5}|\d{2})$")
PLACEHOLDER = re.compile(r"^00000-\d{5}$")
FOOT = re.compile(r"^(Page|file://|\d{1,2}-\d{1,2}-\d{4}$)")


def sp(s):
    return " ".join(s.split())


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def header_cols(words):
    hx = {}
    for w in words:
        t = w[4]
        if t in ("Pos.", "Art.-Nr.", "Benennung", "Information") and t not in hx:
            hx[t] = (w[0], (w[1] + w[3]) / 2)
    if len(hx) == 4:
        return {"pos": hx["Pos."][0], "art": hx["Art.-Nr."][0], "ben": hx["Benennung"][0], "info": hx["Information"][0],
                "y": max(v[1] for v in hx.values())}
    return None


def read_pages(pages_words):
    """pages_words: list of word lists (x0, top, x1, bottom, text). -> rows [(page, pos, number, desc)], skipped, title"""
    cols = None
    rows, skipped = [], []
    for pno, words in enumerate(pages_words, 1):
        hc = header_cols(words)
        y0 = -1
        if hc:
            cols, y0 = hc, hc["y"] + 3
        if not cols:
            continue
        cur = None
        for yc, ws in lines_of([w for w in words if (w[1] + w[3]) / 2 > y0]):
            text = sp(" ".join(w[4] for w in ws))
            if FOOT.match(text) or text.startswith("file://"):
                if cur:
                    rows.append(cur)
                    cur = None
                continue
            first = ws[0]
            if POS.match(first[4]) and first[0] < cols["art"] - 5:
                art = [w for w in ws if cols["art"] - 5 <= w[0] < cols["ben"] - 5]
                if cur:
                    rows.append(cur)
                    cur = None
                if len(art) == 1 and (ART.match(art[0][4]) or PLACEHOLDER.match(art[0][4])):
                    cur = {"page": pno, "pos": first[4], "number": art[0][4], "ben": [], "info": []}
                else:
                    skipped.append({"page": pno, "pos": first[4], "reason": "Art.-Nr. cell not one Truma number",
                                    "text": text})
                    continue
            elif cur is None:
                continue
            cur["ben"] += [w[4] for w in ws if cols["ben"] - 5 <= w[0] < cols["info"] - 5]
            cur["info"] += [w[4] for w in ws if w[0] >= cols["info"] - 5]
        if cur:
            rows.append(cur)
    out = []
    for r in rows:
        if PLACEHOLDER.match(r["number"]):
            skipped.append({"page": r["page"], "pos": r["pos"], "number": r["number"],
                            "reason": "Truma placeholder number (not a part number)", "text": sp(" ".join(r["ben"] + r["info"]))})
            continue
        ben, info = sp(" ".join(r["ben"])), sp(" ".join(r["info"]))
        out.append((r["page"], r["pos"], r["number"], f"{ben} ({info})" if info else ben))
    return out, skipped


def title_of(words):
    for yc, ws in lines_of(words):
        t = sp(" ".join(w[4] for w in ws))
        if t and not FOOT.match(t) and t not in ("Pos. Art.-Nr. Benennung Information",):
            return t
    return ""


def main(pdf, outp, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    wa = [[(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")] for p in doc]
    with pdfplumber.open(pdf) as pl:
        wb = [[(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5)]
              for p in pl.pages]
    ra, sa = read_pages(wa)
    rb, sb = read_pages(wb)
    setb = {(p, n, d) for p, _, n, d in rb}
    seta = {(p, n, d) for p, _, n, d in ra}
    agree = [r for r in ra if (r[0], r[2], r[3]) in setb]
    held = [{"page": p, "pos": pos, "number": n, "reason": "passes disagree (pass A only)", "text": d}
            for p, pos, n, d in ra if (p, n, d) not in setb]
    held += [{"page": p, "pos": pos, "number": n, "reason": "passes disagree (pass B only)", "text": d}
             for p, pos, n, d in rb if (p, n, d) not in seta]
    seen, conflict = {}, set()
    for p, pos, n, d in agree:
        if n in seen and seen[n] != d:
            conflict.add(n)
        seen.setdefault(n, d)
    held += [{"number": c, "reason": "number printed with two texts on the sheet"} for c in sorted(conflict)]
    lines, done, k = [], set(), 0
    for p, pos, n, d in agree:
        if n in conflict or n in done:
            continue
        done.add(n)
        k += 1
        lines.append(f"{p}|{k}|{n}|{d.replace('|', '/')[:200]}|{pos}")
    res = {"label": label, "file": pdf, "doc": sha, "pages": doc.page_count, "title": title_of(wa[0]),
           "rows": "\n".join(lines), "n_rows": len(lines), "pass_a": len(ra), "pass_b": len(rb), "agree": len(agree),
           "skipped": sa, "skipped_b": len(sb), "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "title": res["title"], "a": len(ra), "b": len(rb), "rows": len(lines),
                      "held": len(held), "skipped": len(sa)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])

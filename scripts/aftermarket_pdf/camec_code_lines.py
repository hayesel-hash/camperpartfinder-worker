"""Reader for the Camec (Australia) catalogue DOORS section (printed pp 216-227, InDesign): code-first lines
"044437 - KEYLESS ENTRY SPARE KEY TAG TEAL, UNCODED" (code, optional dash, description) and the spare-parts list
"015646<TAB>BSD AFTER MKT GAS STRUT KIT".  A description that wraps continues on the next line(s), indented to the right
of the code (x0 >= code x0 + 10) and directly below it (< 14 pt); bold lines are section headings, never continuations.

Not read (reported): door specification tables "CODE | SIZE | INFILL | HINGE | VENT | FRAME [| BLIND | KEYLESS]" (a code
line whose text starts with a size "1540 X 572" - empty cells make the column assignment a geometry question), drawing
call-outs "Outer Trim 039273" / "Main Door Lock - 014384 LH 014385 RH" (code not first) and lone codes under a label.

  pass A: pymupdf dict lines (text frames keep their own lines; font name from the first span);
  pass B: pdfplumber words (fontname) grouped by baseline and cut where the gap between words is > 14 pt.
Only (code, description) pairs both passes give identically are kept; a code printed again with other wording is
reported, the first wording is kept.
Product-block pages (printed p226 "ONE KEY FITS ALL ...": "042091 - REPLACEMENT HANDLE" under two different bold block
titles) need the block title in the description and are not read: pass the pages to read (pdf numbers, e.g. "3,14").
usage: python3 -I camec_code_lines.py <pdf> <out.json> "<document label>" <printed number of pdf page 1> <pages>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^(0\d{5})(-?)$")
SIZE = re.compile(r"^\d{3,4}\s*[Xx]\s*\d{3,4}")


def clean(s):
    return " ".join(s.replace("\t", " ").split())


def lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if t.strip():
                sp = next(s for s in l["spans"] if s["text"].strip())
                out.append((l["bbox"][1], l["bbox"][0], clean(t), "Bold" in sp["font"], round(sp["size"], 1), sp["font"]))
    return out


def lines_b(pp):
    ws = pp.extract_words(x_tolerance=1.5, y_tolerance=2, extra_attrs=["fontname", "size"])
    ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
    rows = []
    for w in ws:
        if rows and abs(rows[-1][0][-1]["top"] - w["top"]) < 2 and w["x0"] - rows[-1][0][-1]["x1"] < 14 and w["x0"] > rows[-1][0][-1]["x0"]:
            rows[-1][0].append(w)
        else:
            rows.append(([w],))
    out = []
    for (g,) in rows:
        out.append((g[0]["top"], g[0]["x0"], clean(" ".join(x["text"] for x in g)), "Bold" in g[0]["fontname"],
                    round(g[0]["size"], 1), g[0]["fontname"].split("+")[-1]))
    return out


def rows_from(lines):
    lines = sorted(lines, key=lambda l: (round(l[0]), l[1]))
    if any(l[2] == "CODE" or l[2].startswith("CODE ") for l in lines):
        return [], sum(1 for l in lines if CODE.match(l[2].split(" ")[0])), []  # specification-table page: not read
    rows, tables, lone = [], 0, []
    for i, (y, x, t, bold, size, font) in enumerate(lines):
        toks = t.split(" ")
        m = CODE.match(toks[0])
        if not m or bold:
            continue
        rest = toks[1:]
        if rest and rest[0] == "-" and not m.group(2):
            rest = rest[1:]
        desc = " ".join(rest)
        if not desc:
            lone.append(m.group(1)); continue
        if SIZE.match(desc):
            tables += 1; continue
        cont, last_y = [], y
        for y2, x2, t2, b2, s2, f2 in sorted((l for l in lines if l[0] > y), key=lambda l: l[0]):
            if y2 - last_y > 14:
                break
            if b2 or abs(s2 - size) > 0.3 or f2.split("-")[0] != font.split("-")[0] or re.search(r"(?<!\d)0\d{5}(?!\d)", t2):
                if abs(x2 - x) < 3:
                    break  # next row / heading / body text at the code column
                continue
            if abs(x2 - x) < 3 or x + 10 <= x2 <= x + 140:  # right-aligned "BLACK" under 013556 sits ~80 pt in
                cont.append(t2); last_y = y2
        rows.append((m.group(1), clean(desc + " " + " ".join(cont))))
    return rows, tables, lone


def main(pdf, outp, label, first_printed, pages):
    want = {int(x) for x in pages.split(",")}
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    seen, lines, other, diffs, tables, lone = {}, [], [], [], 0, []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            if i + 1 not in want:
                continue
            ra, ta, la = rows_from(lines_a(page))
            rb, tb, lb = rows_from(lines_b(pl.pages[i]))
            if set(ra) != set(rb):
                diffs.append({"page": i + 1, "only_a": sorted(set(ra) - set(rb))[:6], "only_b": sorted(set(rb) - set(ra))[:6]})
            tables += ta; lone += [(i + 1, c) for c in la]
            n = 0
            for code, desc in [r for r in ra if r in set(rb)]:
                if code in seen:
                    if seen[code][1] != desc:
                        other.append({"page": i + 1, "number": code, "as_printed": desc, "first": seen[code]})
                    continue
                seen[code] = (i + 1, desc)
                n += 1
                printed = int(first_printed) + i
                lines.append(f"{i + 1}|{n}|{code}|{desc.replace('|', '/')} ({label}, printed p{printed})|0")
    res = {"doc": sha, "pages": doc.page_count, "agree": bool(lines) and not diffs, "diffs": diffs, "numbers": len(seen),
           "spec_table_codes_not_read": tables, "lone_codes": lone, "other_wording": other,
           "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("agree", "numbers", "spec_table_codes_not_read", "diffs", "other_wording")}, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main(*sys.argv[1:6])

"""Two-pass reader for the Dexter-branded tables of Dexter's "Trailer Parts & Accessories" catalogue V1-24
(dexterindex.com, Dexter's distribution branches; Drive splits "Dexter - Trailer Parts and Accessories Catalogue V1-24 -
pp NNN-MMM.pdf").

The catalogue is multi-brand: every table is "PART # | REF # | DESCRIPTION [| attribute columns]" (LEFT-HAND / RIGHT-HAND
tables repeat PART # / REF # on the right) under a 14 pt green heading ("GENUINE DEXTER BRAKE ASSEMBLIES", "TRAILER
PARTS PRO ...", "DEMCO ...", "REPLACEMENT COMPONENTS" ...). Only tables whose own heading names Dexter as the maker are
read: the heading starts with "GENUINE DEXTER" or "DEXTER " and does not contain FITS / FOR / KODIAK / AND / PRO (mixed or
fitment headings). REF # is the branch stock number: never a part. PART # cells in Dexter's full form (K23-312-00,
D099-384-00, 013-044-00, HAP-161-01) are rows; short forms (23-312, 10-19, 99-184-24) are held (Dexter short-form rule, 8 Dec: no mapping
without a Dexter document printing both forms for the same part) and so is any other shape.

Pass A: pymupdf spans; pass B: pdfplumber words (with font name and size). Both find the 14 pt headings, the header rows
(a line with "PART #"), bind each header row to the nearest heading above it whose left edge lines up with the
table (within 15 pt), and read the body lines until the next header row or heading: a PART # token (bold "Black" face)
at a PART # column ("Blac" matches pymupdf's truncated "InterstateCondensed-Blac"), the DESCRIPTION cell (light face between the REF # column and the next column) and attribute cells
(header: value; tables without a DESCRIPTION column are named by their attributes, e.g. "MODEL: DX7.5L; CAPACITY:
7.5K ..."). Columns are bands halfway between neighbouring header cells; a cell is the spans whose centre lies in the
band. Two PART # columns = LEFT-HAND / RIGHT-HAND (" - LH" / " - RH" added). Only rows both passes give
identically are kept; a number printed with two names is held. Name = description [attributes] + " [heading]".

usage: python3 -I dexter_v124_genuine_tables.py <out.json> <pdf> [<pdf> ...]   (pages are numbered per file)
"""
import collections
import hashlib
import json
import re
import sys

FULL = re.compile(r"^(?:[A-Z]?\d{3}-\d{3}-\d{2}|K\d{2}-\d{3}-\d{2}|[A-Z]{2,4}-\d{3}-\d{2})$")  # 099-184-24 / D099-384-00 / K23-312-00 / HAP-161-01
BAD_HEAD = re.compile(r"\b(FITS|FOR|KODIAK|AND|PRO)\b")


def spans_pymupdf(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = " ".join(s["text"].split())
                if t:
                    out.append((s["bbox"][0], s["bbox"][1], s["bbox"][2], s["bbox"][3], t, s["font"], round(s["size"], 1)))
    return out


def spans_pdfplumber(page):
    ws = page.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
    # join words of one line, same font and size, gap < 4 pt into spans (pymupdf spans are font runs)
    ws = sorted(ws, key=lambda w: (round(w["top"]), w["x0"]))
    out, cur = [], None
    for w in ws:
        f = w["fontname"].split("+")[-1]
        if cur and abs(cur[1] - w["top"]) < 1.5 and cur[5] == f and abs(cur[6] - round(w["size"], 1)) < 0.2 and w["x0"] - cur[2] < 4:
            cur[2] = w["x1"]; cur[4] += " " + w["text"]
        else:
            if cur:
                out.append(tuple(cur))
            cur = [w["x0"], w["top"], w["x1"], w["bottom"], w["text"], f, round(w["size"], 1)]
    if cur:
        out.append(tuple(cur))
    return out


def rows_from(spans, page):
    heads = [s for s in spans if s[6] >= 13 and "Bold" in s[5]]
    hdr_parts = [s for s in spans if s[4] == "PART #"]
    hdr_lines = collections.defaultdict(list)
    for s in hdr_parts:
        hdr_lines[round(s[1])].append(s)
    rows, held = [], []
    tops = sorted(hdr_lines)
    for ti, top in enumerate(tops):
        parts = sorted(hdr_lines[top], key=lambda s: s[0])
        line = sorted([s for s in spans if abs(s[1] - top) < 1.5 and s[6] < 10], key=lambda s: s[0])
        x_left = parts[0][0]
        cand = [h for h in heads if h[3] <= top and abs(h[0] - x_left) < 15]
        if not cand:
            continue
        head = max(cand, key=lambda h: h[1])[4]
        if not (head.startswith("GENUINE DEXTER") or head.startswith("DEXTER ")) or BAD_HEAD.search(head):
            continue
        # table bottom: next header row or next heading below
        nxt = [t for t in tops if t > top + 2] + [h[1] for h in heads if h[1] > top + 2]
        bottom = min(nxt) - 1 if nxt else 10_000
        cols = [(s[0], s[2], s[4]) for s in line]
        bands = []  # column band = halfway to the neighbouring header cells
        for i, (c0, c1, cn) in enumerate(cols):
            lo = (cols[i - 1][1] + c0) / 2 if i > 0 else 0
            hi = (c1 + cols[i + 1][0]) / 2 if i + 1 < len(cols) else 10_000
            bands.append((lo, hi, cn))
        part_i = [i for i, b in enumerate(bands) if b[2] == "PART #"]
        body = [s for s in spans if top + 4 < s[1] < bottom and s[6] < 10]
        blines = collections.defaultdict(list)
        for s in body:
            k = next((k for k in blines if abs(k - s[1]) < 1.5), s[1])
            blines[k].append(s)
        for k in sorted(blines):
            ls = blines[k]
            cells = {}
            for i, (lo, hi, cn) in enumerate(bands):
                cells[i] = " ".join(s[4] for s in sorted(ls, key=lambda s: s[0]) if lo <= (s[0] + s[2]) / 2 < hi)
            nums = [(j, cells[i]) for j, i in enumerate(part_i)
                    if cells[i] and any("Blac" in s[5] and s[4] == cells[i] for s in ls)]
            if not nums:
                if any(cells[i] for i in part_i):
                    held.append({"page": page, "reason": "PART # cell not one bold token", "text": f"{head}: {cells}"})
                continue
            desc = " ".join(cells[i] for i, b in enumerate(bands) if b[2] == "DESCRIPTION")
            av = [f"{b[2]}: {cells[i]}" for i, b in enumerate(bands)
                  if b[2] not in ("PART #", "REF #", "DESCRIPTION") and cells[i]]
            if not desc and not av:
                held.append({"page": page, "reason": "no description", "text": f"{head}: {[n for _, n in nums]}"})
                continue
            if not desc:
                desc, av = "; ".join(av), []
            part_x = part_i
            name = desc + (f" ({'; '.join(av)})" if av else "")
            for i, n in nums:
                side = (" - LH" if i == 0 else " - RH") if len(part_i) == 2 else ""
                if FULL.match(n):
                    rows.append((page, n, f"{name}{side} [{head}]"))
                else:
                    held.append({"page": page, "number": n, "reason": "not Dexter's full form (short form or other shape)",
                                 "text": f"{name}{side} [{head}]"})
    return rows, held


def main(outp, *pdfs):
    import pdfplumber
    import pymupdf
    result = {}
    for pdf in pdfs:
        sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
        doc = pymupdf.open(pdf)
        if not doc.permissions & pymupdf.PDF_PERM_COPY:
            raise SystemExit(f"{pdf}: copy/extraction not permitted by the PDF's owner password: not read")
        a_rows, b_rows, held = [], [], []
        with pdfplumber.open(pdf) as pl:
            for i, page in enumerate(doc):
                ra, ha = rows_from(spans_pymupdf(page), i + 1)
                rb, hb = rows_from(spans_pdfplumber(pl.pages[i]), i + 1)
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
        lines, seen, k = [], set(), {}
        for pg, num, name in agree:
            if num in conflict or num in seen:
                continue
            seen.add(num)
            k[pg] = k.get(pg, 0) + 1
            lines.append(f"{pg}|{k[pg]}|{num}|{name.replace('|', '/')[:200]}|0")
        result[pdf.split("/")[-1]] = {"doc": sha, "pages": doc.page_count, "pass_a": len(a_rows), "pass_b": len(b_rows),
                                      "rows_agree": len(agree), "agree": len(agree) == len(a_rows) == len(b_rows),
                                      "rows": "\n".join(lines), "held": held}
        print(pdf.split("/")[-1], json.dumps({x: result[pdf.split("/")[-1]][x] for x in ("pass_a", "pass_b", "rows_agree", "agree")}
                                             | {"rows": len(lines), "held": len(held)}))
    json.dump(result, open(outp, "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main(*sys.argv[1:])

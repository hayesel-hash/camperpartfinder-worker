"""Two-pass reader for Webasto five-language "Ersatzteilliste / Spare Parts List" PDFs of the 2012 layout (e.g. Thermo 90 /
90 S, 70972F 07/2012): portrait table pages with the header "Pos. | Stück | Benzin | Diesel | Bestell_nr. | Benennung |
Description + Denominazione | Désignation + Benämning | Bemerkungen", one row per Bestell_nr.  Two languages share each of
the last two description columns: English (resp. French) is printed at the top of the cell, on the part number's line,
and Italian (resp. Swedish) below it, after a wider line gap.

Columns come from the header words of each page (x0 of "Pos.", "Stück", "Bestell_nr.", "Benennung", "Description",
"Désignation", "Bemerkungen"); a row band runs from a part number's top to the next part number's top on the page (the
last band ends at the page's footer margin).  In each band: Pos = first word left of "Stück", quantity = words between
"Stück" and "Bestell_nr.", German = every word of the Benennung column, English = the lines of the Description column
from the part number's line on while the gap to the next line is < EN_GAP (Italian follows after a wider gap), remarks
= words right of "Bemerkungen".
Pass A: pymupdf words.  Pass B: pdfplumber words (its own word segmentation and line grouping).  A row is kept only when
both passes give the same Pos, quantity, number, German, English and remarks.  Rows are held when the band holds another
number-like token in a description column (a reference to another part) or when the remarks are not empty (e.g.
"replaces blocked 70939A": a same-maker renumbering lead for legacy-map v2, never a description).
Description = English as printed.  Section = English part of the page's chapter line (text before the first " / ").
Output: supplied-documents JSON (rows page|n|number|description|section).
usage: python3 -I webasto_five_language_list.py <pdf> <out.json>"""
import hashlib, json, re, sys

NUM = re.compile(r"^\d{5,9}[A-Z]?$")
TOK = re.compile(r"(?<![\w.])\d{5,9}[A-Z](?![\w.])|(?<![\w.,/-])\d{6,9}(?![\w.,/-])")
HDR = {"pos": "Pos.", "qty": "Stück", "num": "Bestell_nr.", "de": "Benennung", "en": "Description", "fr": "Désignation",
       "rem": "Bemerkungen"}
EN_GAP = 10.0
FOOT = 40.0


def norm(s):
    return " ".join(s.split())


def lines(words, tol=2.0):
    """words (x0, top, x1, bottom, text) -> [(top, text)] grouped by top, words sorted by x"""
    out = []
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        if out and abs(out[-1][0] - w[1]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(t, norm(" ".join(x[4] for x in sorted(ws, key=lambda x: x[0])))) for t, ws in out]


def columns(words):
    first = {}
    for k, h in HDR.items():
        hs = [w for w in words if w[4] == h]
        if not hs:
            return None
        first[k] = min(hs, key=lambda w: w[1])
    y = max(w[3] for w in words if w[4] in ("Anmärking", "Best.", "Pos.") and abs(w[0] - first["pos"][0]) < 200
            and w[1] < first["num"][1] + 60)
    return {k: w[0] for k, w in first.items()}, y


def section(words, top_y):
    """the chapter line names the part group in five languages ("Replacement Heaters / Ersatz-Heizgeräte / ..."): the
    line above the table with the most " / " separators (the page title "Thermo 90 / 90 S" has one)"""
    ls = [t for y, t in lines([w for w in words if w[1] < top_y]) if "Siehe" not in t]  # "* = Siehe /see / voir ..." notes
    best = max(ls, key=lambda t: t.count(" / "), default="")
    return best.split(" / ")[0].strip() if best.count(" / ") >= 2 else ""


def read_page(words, height):
    col = columns(words)
    if not col:
        return None
    x, hy = col
    sec = section(words, hy - 60)
    body = [w for w in words if w[1] > hy + 1 and w[3] < height - FOOT]
    nums = sorted([w for w in body if x["num"] - 5 <= w[0] < x["de"] - 2 and NUM.match(w[4])], key=lambda w: w[1])
    rows, held = [], []
    for i, nw in enumerate(nums):
        ya = nw[1] - 2
        yb = nums[i + 1][1] - 2 if i + 1 < len(nums) else height - FOOT

        def cell(x0, x1):
            return [w for w in body if x0 <= w[0] < x1 and ya <= (w[1] + w[3]) / 2 < yb]

        pos = lines(cell(0, x["qty"] - 2))
        qty = lines(cell(x["qty"] - 2, x["num"] - 5))
        de = lines(cell(x["de"] - 2, x["en"] - 2))
        enl = lines(cell(x["en"] - 2, x["fr"] - 2))
        rem = lines(cell(x["rem"] - 2, 10_000))
        en = []
        for j, (t, s) in enumerate(enl):
            if j == 0 and abs(t - nw[1]) > 2.5:
                break
            if j and t - enl[j - 1][0] >= EN_GAP:
                break
            en.append(s)
        r = {"pos": pos[0][1] if pos else "", "qty": qty[0][1] if qty else "", "number": nw[4],
             "de": norm(" ".join(s for _, s in de)), "en": norm(" ".join(en)), "rem": norm(" ".join(s for _, s in rem)),
             "section": sec}
        refs = [m.group(0) for _, s in de + enl for m in TOK.finditer(s)]
        if refs:
            held.append({**r, "reason": "another part number in the description: " + ", ".join(refs)})
        elif r["rem"]:
            held.append({**r, "reason": "remarks printed (" + r["rem"] + ")"})
        elif not r["en"] or not r["de"]:
            held.append({**r, "reason": "no English / German description on the number's line"})
        else:
            rows.append(r)
    return rows, held


def pass_a(pdf):
    import pymupdf
    out = []
    for i, p in enumerate(pymupdf.open(pdf)):
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        out.append(read_page(ws, p.rect.height))
    return out


def pass_b(pdf):
    import pdfplumber
    out = []
    with pdfplumber.open(pdf) as d:
        for p in d.pages:
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"])
                  for w in p.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False)]
            out.append(read_page(ws, float(p.height)))
    return out


def key(r):
    return (r["pos"], r["qty"], r["number"], r["de"], r["en"], r["rem"])


def read(pdf):
    a, b = pass_a(pdf), pass_b(pdf)
    rows, held, n_a, n_b = [], [], 0, 0
    for pg, (pa, pb) in enumerate(zip(a, b), 1):
        if pa is None and pb is None:
            continue
        ra, ha = pa or ([], [])
        rb, hb = pb or ([], [])
        n_a += len(ra) + len(ha)
        n_b += len(rb) + len(hb)
        kb = {key(r) for r in rb}
        ka = {key(r) for r in ra}
        n = 0
        for r in ra:
            if key(r) in kb:
                n += 1
                rows.append({"page": pg, "n": n, **r})
            else:
                held.append({"page": pg, **r, "reason": "passes disagree (pass A only)"})
        for r in rb:
            if key(r) not in ka:
                held.append({"page": pg, **r, "reason": "passes disagree (pass B only)"})
        hbk = {(h["number"], h["reason"]) for h in hb}
        for h in ha:
            h = {"page": pg, **h}
            if (h["number"], h["reason"]) not in hbk:
                h["reason"] += " [pass A only]"
            held.append(h)
    return rows, held, n_a, n_b


def main(pdf, outp):
    raw = open(pdf, "rb").read()
    rows, held, n_a, n_b = read(pdf)
    sections, body = {}, []
    for r in rows:
        sid = sections.setdefault(r["section"], str(len(sections) + 1))
        body.append(f"{r['page']}|{r['n']}|{r['number']}|{r['en']}|{sid}")
    out = {"doc": hashlib.sha256(raw).hexdigest(), "rows": "\n".join(body), "n_rows": len(body),
           "sections": {v: k for k, v in sections.items()}, "pass_a": n_a, "pass_b": n_b, "held": held,
           "detail": rows}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": out["doc"][:16], "pass_a": n_a, "pass_b": n_b, "rows": len(body), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])

"""Two-pass reader for the AL-KO "RANGIERHILFEN MAMMUT UND RANGER" brochure (499 796 D, 08/2022): the ÜBERSICHT page
(tables "RANGIERSYSTEM <MAMMUT|RANGER>": Typ | [Achsen] | Gewicht kg | Best.-Nr.) and the "OPTIONALES MONTAGEZUBEHÖR"
page (Zusatzkit ... | Inhalt | empfohlen für MAMMUT | empfohlen für RANGER | Best.-Nr.).

A row is one 7-digit number in the Best.-Nr. column.
  - Übersicht tables: Typ / Achsen / Gewicht words on the number's baseline (+-2.5 pt); name =
    "<table heading> <Typ> - [Achsen n - ]Gewicht <w> kg".  The table's footnote ("Max. zul. Ges.-Gewicht ...") is kept as
    the section text.
  - Montagezubehör table: the number sits in the vertical middle of its row; the row band runs from the midpoint to the
    previous number (or the header bottom) to the midpoint to the next number (or as far below as above).  Name =
    first-column text + " (Inhalt: ...; empfohlen für MAMMUT: X|–, RANGER: X|–)".
Pass A: pymupdf words; pass B: pdfplumber words.  Rows are kept only when both passes give the same (number, name).
Brochure text (feature lists, the comparison page) is not read.
usage: python3 -I alko_mover_brochure.py <pdf> <out.json>
"""
import hashlib, json, re, sys

NUM = re.compile(r"^\d{7}$")


def clean(s):
    return " ".join(s.replace("­", "").split())


def line_text(ws):
    return clean(" ".join(w[4] for w in sorted(ws, key=lambda w: w[0])))


def read_page(words):
    """words: [(x0, y0, x1, y1, text)] -> rows [(number, name, section)], held"""
    rows, held = [], []
    hdrs = sorted([w for w in words if w[4] == "Best.-Nr."], key=lambda w: w[1])
    for hi, h in enumerate(hdrs):
        top = h[1] - 2
        bottom = hdrs[hi + 1][1] - 30 if hi + 1 < len(hdrs) else 1e9
        # header row words: same band as the Best.-Nr. header (header cells can wrap onto 2 lines)
        hrow = [w for w in words if top - 3 <= w[1] <= top + 14]
        hrow_words = {w[4] for w in hrow}
        # heading: the nearest large line above the header
        above = [w for w in words if h[1] - 40 < w[3] < h[1] - 4]
        heading = line_text([w for w in above if abs(w[3] - max(a[3] for a in above)) < 3]) if above else ""
        nums = sorted([w for w in words if NUM.match(w[4]) and abs(w[0] - h[0]) < 6 and top < w[1] < bottom],
                      key=lambda w: w[1])
        if not nums:
            continue
        hdr_bottom = max(w[3] for w in hrow)
        if "Typ" in hrow_words:
            xs = {t: min(w[0] for w in hrow if w[4] == t) for t in ("Typ", "Gewicht", "Achsen") if t in hrow_words}
            gx = xs["Gewicht"]; ax = xs.get("Achsen")
            # footnote under the table
            last = nums[-1][3]
            foot = [w for w in words if last + 4 < w[1] < last + 40 and w[0] < h[0]]
            footnote = line_text_lines(foot)
            for n in nums:
                yc = (n[1] + n[3]) / 2
                same = [w for w in words if abs((w[1] + w[3]) / 2 - yc) <= 2.5 and w is not n and w[0] < h[0]]
                typ = line_text([w for w in same if w[0] < (ax if ax else gx) - 2])
                ach = line_text([w for w in same if ax and ax - 2 <= w[0] < gx - 2])
                gew = line_text([w for w in same if w[0] >= gx - 2])
                if not typ or not gew:
                    held.append((n[4], "no Typ / Gewicht on the number's baseline", line_text(same)))
                    continue
                gew = gew if gew.endswith("kg") else gew + " kg"
                name = f"{heading} {typ} - " + (f"Achsen {ach} - " if ach else "") + f"Gewicht {gew}"
                rows.append((n[4], clean(name), clean(heading + (" - " + footnote if footnote else ""))))
        elif any(t.startswith("Zusatzkit") for t in hrow_words):
            cols = sorted({round(min(w[0] for w in hrow if abs(w[0] - x) < 3)) for x in [w[0] for w in hrow]})
            # column starts: description, Inhalt, MAMMUT, RANGER, Best.-Nr.
            ix = min(w[0] for w in hrow if w[4] == "Inhalt")
            emp = sorted({round(w[0]) for w in hrow if w[4] == "empfohlen"})
            if len(emp) != 2:
                held.append((None, "header: expected two 'empfohlen für' columns", line_text(hrow)))
                continue
            mx, rx = emp
            ys = [(n[1] + n[3]) / 2 for n in nums]
            for i, n in enumerate(nums):
                lo = (ys[i - 1] + ys[i]) / 2 if i else hdr_bottom + 1
                hi_ = (ys[i] + ys[i + 1]) / 2 if i + 1 < len(nums) else ys[i] + (ys[i] - lo)
                band = [w for w in words if lo < (w[1] + w[3]) / 2 < hi_ and w is not n]
                desc = line_text_lines([w for w in band if w[0] < ix - 2])
                inh = line_text_lines([w for w in band if ix - 2 <= w[0] < mx - 2])
                m = line_text([w for w in band if mx - 2 <= w[0] < rx - 2])
                r = line_text([w for w in band if rx - 2 <= w[0] < h[0] - 2])
                if not desc or m not in ("X", "–") or r not in ("X", "–"):
                    held.append((n[4], "row cells not read cleanly", f"{desc} | {inh} | {m} | {r}"))
                    continue
                name = f"{desc} (Inhalt: {inh}; empfohlen für MAMMUT: {m}, RANGER: {r})"
                rows.append((n[4], clean(name), heading))
    return rows, held


def line_text_lines(ws):
    """words of one cell -> text, line by line (top to bottom, left to right)"""
    out, cur, cy = [], [], None
    for w in sorted(ws, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if cy is not None and abs(yc - cy) > 2.5:
            out.append(line_text(cur)); cur = []
        cur.append(w); cy = yc
    if cur:
        out.append(line_text(cur))
    return clean(" ".join(out))


def pass_a(path):
    import pymupdf
    doc = pymupdf.open(path)
    res = []
    for p in doc:
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        res.append(read_page(ws))
    return res


def pass_b(path):
    import pdfplumber
    res = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(keep_blank_chars=False, use_text_flow=False)]
            res.append(read_page(ws))
    return res


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    rows, held, sections = [], [], {}
    n = 0
    for pi, ((ra, ha), (rb, hb)) in enumerate(zip(a, b)):
        sb = set(rb)
        for r in ra:
            if r in sb:
                if r[2] not in sections.values():
                    sections[str(len(sections) + 1)] = r[2]
                sec = [k for k, v in sections.items() if v == r[2]][0]
                n += 1
                rows.append(f"{pi + 1}|{n}|{r[0]}|{r[1]}|{sec}")
            else:
                held.append({"page": pi + 1, "number": r[0], "reason": "pass B differs", "a": r[1]})
        for r in rb:
            if r not in set(ra):
                held.append({"page": pi + 1, "number": r[0], "reason": "pass A differs", "b": r[1]})
        for h in ha:
            held.append({"page": pi + 1, "number": h[0], "reason": h[1], "text": h[2]})
    json.dump({"doc": sha, "pages": len(a), "agree": not any(h["reason"].startswith("pass") for h in held),
               "sections": sections, "rows": "\n".join(rows), "held": held}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""Two-pass reader for the WAP Fahrzeugtechnik spare parts catalogue ("ERSATZTEILKATALOG / SPARE PARTS CATALOG /
CATALOGUE DES PIECES DETACHEES", 03/2015, WAP Fahrzeugtechnik GmbH, Borchen; Michael's folder "WAP - Light Trailer Brakes
Hubs Axles and Couplings Spare Parts Catalogue March 2015.pdf").

Layout: an exploded drawing on the even page, the parts table on the odd page. Table header: a grey row with the variant
columns (Futura-CondensedBold: "WAP 15 / 15.1 | WAP 15 / 15.3 | ..." or "W 184 RS | 4x100 - ET 35 | 5x112 - ET 35"), then
"Pos. | Bezeichnung / Bemerkung (Designation / Remark, Désignation / Remarque) | Artikel-Nr. (Item-No., Article-No.)" with
one Artikel-Nr. column per variant. Each row: Pos cell (B1, B1L, 22 ...; bold), a description cell (German line bold,
English and French lines oblique, optional bold "Pos. (1, 12-14)" line naming the drawing items of a kit) and the
Artikel-Nr. cells: one number centred over all columns, or one cell per column ("/" = not available, "Auf Anfrage /
On request" = no number). WAP's own Artikel-Nr. (7 digits, swing arms with side and suffix: 8301360L-6).

Pass A: pymupdf spans (get_text("dict")); pass B: pdfplumber characters grouped into cells by line and x-gap. Both passes
classify cells by font (bold / oblique / book) and run the same row logic: a row starts at a bold description line that
is not a "Pos. (...)" line and follows a non-bold line; the row band runs to the next row start; inside it exactly one
Pos token, the German line(s), the oblique lines (English, then French: the first, English, line is kept)
and the number tokens of the Artikel-Nr. area. Every number token in the band is a row (column applicability is not
stored: a centred number cannot be told from a middle-column number without the cell rules). Tokens in the number area
that are not "/", "Auf Anfrage / On request / Sur demande" or a WAP number are held. Only rows both passes give
identically are kept; a number printed with two different names is held.
Name = "<German> / <English>"; section = "p<page>: <variant header>".

usage: python3 -I wap_spare_parts.py <pdf> <out.json>
"""
import collections
import hashlib
import json
import re
import sys

NUM = re.compile(r"^\d{7}[LR]?(?:-\d{1,2})?$")
POS = re.compile(r"^[A-Z]?\d{1,3}[A-Z]{0,2}$")
SKIP = {"/", "Auf", "Anfrage", "On", "request", "Sur", "demande"}
GAP = "\u2423"  # marks a glyph missing from the text layer (pass A)


def kind(font):
    f = font.lower()
    if "oblique" in f or "italic" in f:
        return "o"
    if "bold" in f or "demi" in f or "heavy" in f:
        return "b"
    return "r"


def cells_pymupdf(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            cur = None
            for s in l["spans"]:
                t = s["text"]
                if not t.strip():
                    continue
                k = kind(s["font"]) + ("c" if "condensed" in s["font"].lower() else "")
                x0, y0, x1, y1 = s["bbox"]
                if cur and cur[5] == k and x0 - cur[2] < 3:
                    cur[2] = x1; cur[4] += t
                else:
                    if cur:
                        out.append(cur)
                    cur = [x0, y0, x1, y1, t, k]
            if cur:
                out.append(cur)
    # A symbol missing from the text layer (the square-section sign of "Klemmbock mit Bügel, [square] 64", p67) leaves a
    # double space inside the span: mark it so the row is held instead of loaded with the symbol silently dropped.
    return merge_touching([(c[0], c[1], c[2], c[3], " ".join(re.sub(r"(?<=\S) {2,}(?=\S)", f" {GAP} ", c[4]).split()), c[5])
                           for c in out if c[4].strip()])


def cells_pdfplumber(page):
    chars = sorted(page.chars, key=lambda c: (round(c["top"], 0), c["x0"]))
    lines = collections.defaultdict(list)
    for c in page.chars:
        key = None
        for k in lines:
            if abs(k - c["top"]) < 1.2:
                key = k
                break
        lines[c["top"] if key is None else key].append(c)
    out = []
    for k in sorted(lines):
        cs = sorted(lines[k], key=lambda c: c["x0"])
        cur = None
        for c in cs:
            kd = kind(c["fontname"]) + ("c" if "condensed" in c["fontname"].lower() else "")
            if cur and cur[5] == kd and c["x0"] - cur[2] < 3:
                cur[2] = max(cur[2], c["x1"]); cur[3] = max(cur[3], c["bottom"]); cur[4] += c["text"]
            else:
                if cur:
                    out.append(cur)
                cur = [c["x0"], c["top"], c["x1"], c["bottom"], c["text"], kd]
        if cur:
            out.append(cur)
    return merge_touching([(c[0], c[1], c[2], c[3], " ".join(c[4].split()), c[5]) for c in out if c[4].strip()])


def merge_touching(cells):
    """Join cells on one line that touch (gap < 0.8 pt) even when their fonts differ: WAP sets single letters in the
    upright face inside oblique lines ("L" + "inkage for tandem axle M8", p65). The longer part gives the font class."""
    out = []
    for c in sorted(cells, key=lambda c: (round(c[1]), c[0])):
        if out and abs(out[-1][1] - c[1]) < 1.2 and 0 <= c[0] - out[-1][2] < 0.8 and c[5] != out[-1][5]:
            a = out[-1]
            k = a[5] if len(a[4]) >= len(c[4]) else c[5]
            out[-1] = (a[0], min(a[1], c[1]), c[2], max(a[3], c[3]), a[4] + c[4], k)
        else:
            out.append(c)
    return out


def split_tokens(cells):
    """Number-area cells may hold several tokens ("8502274" alone, or "Auf Anfrage"); split on spaces."""
    out = []
    for x0, y0, x1, y1, t, k in cells:
        for tok in t.split():
            out.append((x0, y0, x1, y1, tok, k))
    return out


def rows_from(cells, page):
    desc = [c for c in cells if c[4].startswith("Bezeichnung") and c[5] == "b"]
    if len(desc) != 1:
        return [], ([{"page": page, "reason": "Bezeichnung header not found once"}] if desc else []), ""
    desc_x0 = desc[0][0]
    hdr_pos = [c for c in cells if c[4] in ("Pos", "Pos.") and c[5] == "b" and c[2] < desc_x0
               and abs(c[1] - desc[0][1]) < 14]
    arts = sorted(c for c in cells if c[4].startswith("Artikel-Nr") and c[5] == "b" and abs(c[1] - desc[0][1]) < 3)
    if not arts:
        return [], [], ""  # product-information pages ("Bezeichnung Achsen ...") have no Artikel-Nr. column
    if len(hdr_pos) != 1:
        return [], [{"page": page, "reason": "Pos header not found"}], ""
    centers = [(a[0] + a[2]) / 2 for a in arts]
    w = (centers[1] - centers[0]) if len(centers) > 1 else 82.0
    num_lo, num_hi = centers[0] - w / 2, centers[-1] + w / 2
    hdr_bottom = max(c[3] for c in cells if c[4].startswith("Article-No") or c[4].startswith("Artikel-Nr")) + 1
    variant = " | ".join(c[4] for c in sorted(cells, key=lambda c: c[0])
                         if c[5] == "bc" and c[3] <= arts[0][1] + 1 and c[1] > arts[0][1] - 40)
    body = [c for c in cells if c[1] >= hdr_bottom - 0.5 and not c[4].startswith("*") and "vorbehalten" not in c[4]
            and c[1] < 780]
    dcol = sorted([c for c in body if desc_x0 - 2 <= c[0] < num_lo - 2], key=lambda c: (c[1], c[0]))
    starts, prev_bold = [], False
    for c in dcol:
        is_head = c[5] == "b" and not c[4].startswith("Pos.")
        if is_head and not prev_bold:
            starts.append(c[1])
        prev_bold = is_head
    rows, held = [], []
    if starts:
        early = [c[4] for c in split_tokens([c for c in body if c[0] >= num_lo - 2 and c[2] <= num_hi + 2
                                             and c[1] < starts[0] - 1]) if NUM.match(c[4])]
        if early:  # numbers above the first row's name: rows split into dimension sub-rows (A / B lengths, p65)
            return [], [{"page": page, "reason": "numbers above the first row name (dimension sub-rows): page not read",
                         "text": " ".join(early[:6])}], variant
    for i, y0 in enumerate(starts):
        y1 = starts[i + 1] if i + 1 < len(starts) else 10_000
        band = [c for c in body if y0 - 1 <= c[1] < y1 - 1]
        pos = [c[4] for c in band if c[2] < desc_x0 - 1 and c[5] == "b"]
        dl = sorted([c for c in band if desc_x0 - 2 <= c[0] < num_lo - 2], key=lambda c: (c[1], c[0]))
        german = " ".join(c[4] for c in dl if c[5] == "b" and not c[4].startswith("Pos."))
        obl = [c[4] for c in dl if c[5] == "o"]
        nums = [t for t in split_tokens([c for c in band if c[0] >= num_lo - 2 and c[2] <= num_hi + 2])]
        if band and min(c[1] for c in band) > 770:
            continue
        if len(pos) != 1 or not POS.match(pos[0]):
            held.append({"page": page, "reason": "Pos cell not one item", "text": german + f" {pos}"})
            continue
        bad = [t[4] for t in nums if t[4] not in SKIP and not NUM.match(t[4])]
        good = [t[4] for t in nums if NUM.match(t[4])]
        if bad:
            held.append({"page": page, "reason": "number area holds other text", "text": f"{pos[0]} {german}: {bad}"})
            continue
        if not good:
            continue  # "/" only, or "Auf Anfrage / On request"
        if len(set(good)) > len(arts):
            held.append({"page": page, "reason": "more numbers than Artikel-Nr. columns (sub-rows)",
                         "text": f"{pos[0]} {german}: {good}"})
            continue
        en = obl[0] if obl else ""
        name = f"{german} / {en}" if en else german
        if GAP in name or "(cid:" in name:
            held.append({"page": page, "reason": "symbol missing from the text layer in the name", "text": f"{good} {name}"})
            continue
        if not re.search(r"[A-Za-zÄÖÜäöüß]", german):
            held.append({"page": page, "reason": "no German name", "text": f"{pos[0]} {good}"})
            continue
        for g in dict.fromkeys(good):
            rows.append((page, g, name))
    return rows, held, variant


def main(pdf, outp):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a_rows, b_rows, held, variants = [], [], [], {}
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            ra, ha, va = rows_from(cells_pymupdf(page), i + 1)
            rb, hb, vb = rows_from(cells_pdfplumber(pl.pages[i]), i + 1)
            if va != vb:
                held.append({"page": i + 1, "reason": "variant header differs between passes", "text": f"{va} || {vb}"})
            variants[i + 1] = va if va == vb else ""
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
    lines, seen, k, sections = [], set(), {}, {}
    for pg, num, name in agree:
        if num in conflict or num in seen:
            continue
        seen.add(num)
        k[pg] = k.get(pg, 0) + 1
        sections[str(pg)] = f"p{pg}: {variants.get(pg, '')}".strip()
        lines.append(f"{pg}|{k[pg]}|{num}|{name.replace('|', '/')[:200]}|{pg}")
    out = {"doc": sha, "pages": doc.page_count, "pass_a": len(a_rows), "pass_b": len(b_rows), "rows_agree": len(agree),
           "agree": len(agree) == len(a_rows) == len(b_rows), "sections": sections, "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({x: out[x] for x in ("pass_a", "pass_b", "rows_agree", "agree")} | {"rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])

"""Two-pass reader for the older Webasto five-language "Ersatzteil-Liste / Spare parts list" PDFs printed with Acrobat
Distiller (DBW 2010 / 2012 Sensoric 70975E, DBW 2020 / 300 / 350, Air Top 24 / 32 ...; ButlerTechnik-hosted copies):
portrait table pages with the header "Pos. | Stück | Bestell-Nr. | A/N | Benennung | Description over Désignation |
Denominazione over Benämning | Bemerkungen". Variant of webasto_five_language_list.py (Thermo 90 70972F layout, where
English shares its column with Italian); here English is printed on the part number's line and French directly below it
in the same column, Italian / Swedish in the next column.

Part numbers are printed in groups of digits ("425 060", "157 06B", "13 007 44A"); Webasto's own unspaced form (as in
the 70972F list and the North-America catalogue: 82413B, 1320294A, 600146) is stored and the printed form is kept in
the description ("[printed 425 060]"). Only the shapes NNN NNN, NNN NNX and NN NNN NNX are read; an "A" / "N" in the
A/N column (modified / new part) is not part of the number.

Columns come from each page's header words (x0 of "Pos.", "Stück", "Bestell-Nr.", the "A" of A/N, "Benennung",
"Description", "Denominazione", "Bemerkungen"). Lines without a part number that print several languages separated by
" / " are taken out of the body: group headings ("Teile für Heizgerät / parts for heater / ...", "Elektrische Teile",
"Normteile ...") name the section of the rows below them (English = the text after the first " / ", carried to later
pages); "Ende ..." / "x = ..." lines are ignored; every other such line is a note ("paarweise austauschen / change in
pairs", "ersetzbar durch Pos. 20 / can be replaced by item 20", "please also order the associated type plate") and holds
the row whose band it falls in. A row band runs from a part number's top to the next number's top.
In each band: German = the Benennung words, English = the Description-column line on the number's line; the column may
hold at most two lines (English, French) - a third line (wrapped English or French, a note) holds the row. Rows are also
held when the band holds remarks (except a figure reference "fig. 3", dropped, and a list of heater variants "DBW 2012.21",
kept as "[remark: ...]"), another part number in a description cell, or no English / German. German is compared between
the passes as a sorted word list without the "•" level bullets (the passes order bullets and superscripts differently);
the English is output, followed by pass A's German ("[DE: ...]") when it holds a digit or a second line.
Pass A: pymupdf words. Pass B: pdfplumber words. A row is kept only when both passes give the same Pos, quantity,
number, German, English and remarks.
Output: supplied-documents JSON (rows page|n|number|description|section).
usage: python3 -I webasto_dbw_list.py <pdf> <out.json>"""
import hashlib, json, re, sys

SHAPES = (re.compile(r"^\d{3} \d{3}$"), re.compile(r"^\d{3} \d{2}[A-Z]$"), re.compile(r"^\d{2} \d{3} \d{2}[A-Z]$"))
TOK = re.compile(r"(?<![\w.])\d{5,9}[A-Z](?![\w.])|(?<![\w.,/-])\d{6,9}(?![\w.,/-])|(?<![\w.])\d{3} \d{2,3}[A-Z]?(?![\w.])")
HDR = {"pos": "Pos.", "qty": "Stück", "num": "Bestell-Nr.", "de": "Benennung", "en": "Description", "it": "Denominazione",
       "rem": "Bemerkungen"}
FOOT = 40.0


def norm(s):
    return " ".join(s.split())


def lines(words, tol=2.0):
    """words (x0, top, x1, bottom, text) -> [(top, text, words)] grouped by top, words sorted by x"""
    out = []
    for w in sorted(words, key=lambda w: (w[1], w[0])):
        if out and abs(out[-1][0] - w[1]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(t, norm(" ".join(x[4] for x in sorted(ws, key=lambda x: x[0]))), ws) for t, ws in out]


def columns(words):
    first = {}
    for k, h in HDR.items():
        hs = [w for w in words if w[4] == h]
        if not hs:
            return None
        first[k] = min(hs, key=lambda w: w[1])
    x = {k: w[0] for k, w in first.items()}
    hy = max(w[3] for w in words if w[4] in ("Antal", "Best.", "nr.", "Anmärkning", "Benämning", "Pos.")
             and w[1] < first["num"][1] + 60 and w[1] >= first["pos"][1] - 5)
    an = [w for w in words if w[4] == "A" and x["num"] < w[0] < x["de"] and first["num"][1] - 5 <= w[1] <= hy]
    x["an"] = an[0][0] if an else x["de"]
    return x, hy


FIG = re.compile(r"^fig\. \d+(, \d+)*$")  # a figure reference: not kept
MODELS = re.compile(r"^DBW \d{2,4}\.\d{2}(/\d{2})*( DBW \d{2,4}\.\d{2}(/\d{2})*)*$")  # heater variants: kept as a remark
HEADING = re.compile(r"^(Teile |Elektrische Teile|Mechanische Teile|Normteile|Montageteile|Zubehör)")
NEUTRAL = re.compile(r"^(Ende |x = )")


def read_page(words, height):
    col = columns(words)
    if not col:
        return None
    x, hy = col
    body = [w for w in words if w[1] > hy + 1 and w[3] < height - FOOT]
    heads, notes, keep = [], [], []
    for t, s, ws in lines(body):
        if any(p.match(norm(" ".join(w[4] for w in sorted(ws) if x["num"] - 5 <= w[0] < x["an"] - 1))) for p in SHAPES):
            keep += ws  # a table row (its remark may hold " / ")
        elif s.count(" / ") >= 2 or (s.startswith("/ ") and s.count(" / ") >= 1):
            if HEADING.match(s):
                heads.append((t, re.split(r"\s*/\s*", s)[1].strip()))  # German / English / French ...: English = 2nd
                # part ("Teile zum Abgassystem /Parts of exhaust system / ..." is printed without the space)
            elif not NEUTRAL.match(s):
                notes.append((t, s))
        else:
            keep += ws
    body = keep
    nl = []
    for t, s, ws in lines([w for w in body if x["num"] - 5 <= w[0] < x["an"] - 1]):
        tx = norm(s)
        if any(p.match(tx) for p in SHAPES):
            nl.append((t, tx, ws))
    rows, held = [], []
    for i, (top, num_p, nws) in enumerate(nl):
        ya = top - 2
        yb = nl[i + 1][0] - 2 if i + 1 < len(nl) else height - FOOT

        def cell(x0, x1):
            return [w for w in body if x0 <= w[0] < x1 and ya <= (w[1] + w[3]) / 2 < yb]

        pos = lines(cell(0, x["qty"] - 2))
        qty = lines(cell(x["qty"] - 2, x["num"] - 5))
        de = lines(cell(x["de"] - 2, x["en"] - 2))
        enl = lines(cell(x["en"] - 2, x["it"] - 2))
        rem = lines(cell(x["rem"] - 2, 10_000))
        an = lines(cell(x["an"] - 1, x["de"] - 2))
        sec = ""
        for ht, hs in heads:
            if ht < top:
                sec = hs
        note = [ns for nt, ns in notes if ya <= nt < yb]
        r = {"pos": pos[0][1] if pos else "", "qty": qty[0][1] if qty else "", "number": num_p.replace(" ", ""),
             "printed": num_p, "an": " ".join(s for _, s, _ in an), "de": " ".join(sorted(" ".join(s for _, s, _ in de).replace("•", " ").split())),
             "de_text": norm(" ".join(s for _, s, _ in de).replace("•", " ")), "de_lines": len(de),
             "en": enl[0][1] if enl and abs(enl[0][0] - top) <= 2.5 else "",
             "rem": norm(" ".join(s for _, s, _ in rem)), "section": sec}
        refs = [m.group(0) for _, s, _ in de + enl for m in TOK.finditer(s)]
        if refs:
            held.append({**r, "reason": "another part number in the description: " + ", ".join(refs)})
        elif r["rem"] and not (FIG.match(r["rem"]) or MODELS.match(r["rem"])):
            held.append({**r, "reason": "remarks printed (" + r["rem"] + ")"})
        elif note:
            held.append({**r, "reason": "note printed in the row band: " + " | ".join(note)[:200]})
        elif len(enl) > 2:
            held.append({**r, "reason": "Description column holds %d lines (English / French wrap or a note)" % len(enl)})
        elif not r["en"] or not r["de"]:
            held.append({**r, "reason": "no English / German description on the number's line"})
        else:
            rows.append(r)
    return rows, held, heads


def pass_a(pdf):
    import pymupdf
    out = []
    for p in pymupdf.open(pdf):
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
    return (r["pos"], r["qty"], r["number"], r["de"], r["en"], r["rem"], r["section"])


def read(pdf):
    a, b = pass_a(pdf), pass_b(pdf)
    rows, held, n_a, n_b, carry = [], [], 0, 0, ""
    for pg, (pa, pb) in enumerate(zip(a, b), 1):
        if pa is None and pb is None:
            continue
        ra, ha, hda = pa or ([], [], [])
        rb, hb, _ = pb or ([], [], [])
        n_a += len(ra) + len(ha)
        n_b += len(rb) + len(hb)
        kb = {key(r) for r in rb}
        ka = {key(r) for r in ra}
        n = 0
        for r in ra:
            if key(r) in kb:
                n += 1
                rows.append({"page": pg, "n": n, **r, "section": r["section"] or carry})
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
        if hda:
            carry = hda[-1][1]
    return rows, held, n_a, n_b


def main(pdf, outp):
    raw = open(pdf, "rb").read()
    import pymupdf
    if not pymupdf.open(pdf).permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    rows, held, n_a, n_b = read(pdf)
    sections, body, seen, dup = {}, [], {}, []
    for r in rows:
        if r["number"] in seen:
            if seen[r["number"]] != r["en"]:
                dup.append(r["number"])
            continue
        seen[r["number"]] = r["en"]
        sid = sections.setdefault(r["section"], str(len(sections) + 1))
        mod = f" [remark: {r['rem']}]" if MODELS.match(r["rem"]) else ""
        # the German name often carries what the English omits (size, voltage, heater model: "Runddichtring 5x1",
        # "Ersatz-Heizgerät 24 V Air Top 24 D.20"): kept when it has a digit or a second line
        ger = f" [DE: {r['de_text']}]" if re.search(r"\d", r["de_text"]) or r["de_lines"] > 1 else ""
        body.append(f"{r['page']}|{r['n']}|{r['number']}|{r['en']}{ger}{mod} [printed {r['printed']}]|{sid}")
    if dup:  # one number printed with two different English names: hold every row of it
        body = [l for l in body if l.split("|")[2] not in set(dup)]
        held += [{"number": d, "reason": "printed with two different English names"} for d in sorted(set(dup))]
    out = {"doc": hashlib.sha256(raw).hexdigest(), "rows": "\n".join(body), "n_rows": len(body),
           "sections": {v: k for k, v in sections.items()}, "pass_a": n_a, "pass_b": n_b, "held": held,
           "detail": rows}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": out["doc"][:16], "pass_a": n_a, "pass_b": n_b, "rows": len(body), "held": len(held),
                      "sections": out["sections"]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])

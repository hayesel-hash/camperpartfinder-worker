"""Two-pass reader for the old AL-KO "Ersatzteilliste" ETI sheets (1990s-2004 German edition, e.g. ETI 811035, 811061,
811268, 811284): title "Ersatzteilliste", "ETI.-Nr.: 811 035", then one or two side-by-side tables
"Pos. | Benennung | Ersatzteil-Nummer" (or "Zeichnungs-Nummer") with NO ruled grid and the numbers printed in spaced
groups ("357 419", "217 171 00 01", "205 318 02"; newer numbers unspaced, "1213889").

Row assembly (the same in both passes; only the word source differs):
  - columns per table half from the header words: Pos. column around the "Pos." header, number cell from just left of
    the "Ersatzteil-"/"Zeichnungs-" header to the half's right edge, description zone in between;
  - a logical row starts at a Pos token ("1", "3.1", "25.2") and runs to the next Pos token; the last row of a half ends
    at the first vertical gap > 15 pt (the drawing and the bold sheet notes are not rows) or at a sheet-note line
    ("AE = Auflaufeinrichtung", "Bitte bei Bestellung ...") printed with no gap (30 Nov 2026, ETI 811037);
  - description words are everything right of the widest Pos token and left of the number cell (30 Nov 2026: ETI 811335
    Pos 48-52 start 4 pt left of the other rows);
  - a number-cell line = optional label ("DIN", "NATO", "Italien", "Ausf. A:", "Links:") + digit groups; the number is
    the digit groups joined ("208 880 04 05" -> 2088800405; shapes ddd ddd [dd [dd]] or 7 digits);
  - each description line is split at a gap > 8 pt into a description part and a variant part (variant part must start
    > 50 pt right of the description column, e.g. "Bremstrommel   98x4 M12x1,5", "Hüllenlänge:  380");
  - one number: name = every description text of the row (+ the number's label);
    several numbers: (a) every number has a variant (variant part or label on its baseline) and description parts sit
    only on non-number baselines or the first number's baseline -> name = base + " - " + variant;
    (b) every number has its own description part on its baseline -> name = base lines (no number) + " - " + that part,
    or just that part when there are no base lines; anything else is held.
  - footnote markers ("*", "**", "+") hold the row; a row with no number is skipped (e.g. "Bestellung siehe Einprägung");
    a 6-7 digit number in the description zone holds the row (e.g. "in SET 1213889 enthalten" notes).
Pass A: pymupdf words.  Pass B: pdfplumber extract_words.  Rows are kept only when both passes give the same
(number, name); a number printed with two different names on one sheet is held.
usage: python3 -I alko_ersatzteilliste.py <out.json> "<label>" <pdf> [<pdf> ...]
"""
import hashlib
import json
import re
import sys

POS = re.compile(r"^\d{1,2}[a-z]?(\.\d{1,2})?$")
GRP = re.compile(r"^\d+$")
MARK = re.compile(r"^(\*+|\++)$")
NUM_HDR = ("Ersatzteil-", "Zeichnungs-")
NOTE_LINE = re.compile(r"^(Bitte bei Bestellung|[A-Z]{1,3} = [A-Z])")


def clean(s):
    # pdfplumber decodes the diameter sign of these sheets as U+02D8 (a stand-alone token), pymupdf as U+2205; the page
    # image shows a diameter sign, so both are written as U+2205
    return " ".join("\u2205" if t == "\u02d8" else t for t in s.split()).strip(" .")


def lines_of(words, tol=3.0):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def parse_number(tokens):
    """tokens of one number-cell line -> (label, number) or None"""
    texts = [t[4] for t in tokens]
    k = len(texts)
    while k > 0 and GRP.match(texts[k - 1]):
        k -= 1
    groups = texts[k:]
    if not groups:
        return None
    if len(groups) == 1:
        if not re.match(r"^\d{7}$", groups[0]):
            return None
    else:
        if len(groups[0]) != 3 or len(groups[1]) != 3 or any(len(g) != 2 for g in groups[2:]) or len(groups) > 4:
            return None
    return clean(" ".join(texts[:k])), "".join(groups)


def headers(words):
    nums = sorted([w for w in words if w[4] in NUM_HDR], key=lambda w: w[0])
    # the header "Pos." sits on the same line as the number header ("Pos." also occurs in descriptions: "in Pos. 11")
    pos = []
    for n in nums:
        cand = [w for w in words if w[4] == "Pos." and -3 < w[1] - n[1] < 9 and w[0] < n[0]
                and any(b[4] == "Benennung" and abs(b[1] - w[1]) < 2 and w[0] < b[0] < n[0] for b in words)]
        if cand:
            pos.append((max(cand, key=lambda w: w[0]), n))
    halves = []
    for i, (p, n) in enumerate(pos):
        # the next table to the right is the next header on the SAME header line: a third table lower down (ETI 811299
        # "Sonderausführung" table under the left half, its "Pos." further right than the top-left one) does not end
        # the top-left half
        nxt = [q for q, m in pos if q[0] > p[0] and abs(m[1] - n[1]) < 20]
        right = min(q[0] for q in nxt) - 4 if nxt else 10000
        right = min(right, n[2] + 16)  # number cells end ~9 pt right of the header word
        top = max(p[3], n[3]) + 9  # below the two-line header ("Ersatzteil-" / "Nummer")
        halves.append({"x0": p[0] - 12, "x1": right, "pos": (p[0] - 8, p[2] + 6), "num_x0": n[0] - 13, "top": top})
    return halves


def read_half(words, h):
    ws = [w for w in words if h["x0"] <= w[0] < h["x1"] and w[1] >= h["top"] - 2]
    poss = sorted([w for w in ws if POS.match(w[4]) and w[0] >= h["pos"][0] and w[2] <= h["pos"][1]],
                  key=lambda w: w[1])
    # the table ends at the first vertical gap > 15 pt whose next line does not start with a Pos token (blank lines
    # between rows occur, e.g. before "26 Anbaufall Klemmschelle"; the drawing and the bold notes start without one)
    def is_pos(w):
        return POS.match(w[4]) and w[0] >= h["pos"][0] and w[2] <= h["pos"][1]
    ls = lines_of(ws)
    end = None
    if poss:
        prev = None
        for yc, lw in ls:
            if yc < poss[0][1]:
                continue
            if prev is not None and yc - prev > 15 and not is_pos(lw[0]):
                end = yc - 4  # strictly above the first line after the gap
                break
            # the bold sheet notes ("AE = Auflaufeinrichtung", "Bitte bei Bestellung die ETI-Nr. angeben") can follow the
            # last row with no 15 pt gap (ETI 811037 Pos 24, 811261 Pos 25.5): they end the table (added 30 Nov 2026)
            if prev is not None and NOTE_LINE.match(" ".join(w[4] for w in lw)):
                end = yc - 4
                break
            prev = yc
    if end is not None:
        poss = [w for w in poss if w[1] < end]
    rows, held = [], []
    desc_x0 = h["pos"][1] + 2
    # description words may start a few points left of desc_x0 (ETI 811335 Pos 48-52: "Skt.-Mutter" at x 328.3 while the
    # other rows start at 332.6, so desc_x0 - 4 dropped the first word and both passes agreed on "M10 DIN 934-8 A3C");
    # anything right of the widest Pos token of this half is description (added 30 Nov 2026)
    desc_lo = min(desc_x0 - 4, max((w[2] for w in poss), default=desc_x0 - 4) + 3)
    for i, p in enumerate(poss):
        if end is not None and p[1] >= end:
            break
        top = p[1] - 1.5
        bot = poss[i + 1][1] - 1.5 if i + 1 < len(poss) else (end if end is not None else 10000)
        if end is not None:
            bot = min(bot, end)
        band = [w for w in ws if top <= (w[1] + w[3]) / 2 - 0 and (w[1] + w[3]) / 2 < bot + 1.5 and w is not p
                and not (w[0] >= h["pos"][0] and w[2] <= h["pos"][1] and POS.match(w[4]) and abs(w[1] - p[1]) < 2)]
        numw = [w for w in band if w[0] >= h["num_x0"]]
        descw = [w for w in band if w[0] < h["num_x0"] and w[0] >= desc_lo]
        posno = p[4]
        if any(MARK.match(w[4]) for w in band) or any("*" in w[4] for w in band):
            held.append((posno, None, "footnote marker in the row", " ".join(w[4] for w in band)))
            continue
        nlines = []
        bad = False
        for yc, lw in lines_of(numw):
            pn = parse_number(lw)
            if pn is None:
                if any(ch.isdigit() for t in lw for ch in t[4]):
                    bad = True
                nlines.append((yc, None, clean(" ".join(t[4] for t in lw))))
            else:
                nlines.append((yc, pn[1], pn[0]))
        numbers = [n for n in nlines if n[1]]
        dtext_all = clean(" ".join(w[4] for w in descw))
        if not numbers:
            if bad:
                held.append((posno, None, "unreadable number cell", " ".join(w[4] for w in numw)))
            continue
        if bad or any(n[1] is None and n[2] for n in nlines):
            held.append((posno, numbers[0][1], "text in the number cell without a number", dtext_all))
            continue
        if any(re.match(r"^\d{6,7}$", w[4]) for w in descw):
            held.append((posno, numbers[0][1], "part number inside the description text", dtext_all))
            continue
        # description lines split into description part / variant part
        dl = []
        for yc, lw in lines_of(descw):
            cut = len(lw)
            for j in range(1, len(lw)):
                if lw[j][0] - lw[j - 1][2] > 8 and lw[j][0] > desc_x0 + 50:
                    cut = j
                    break
            if lw[0][0] > desc_x0 + 50:
                cut = 0
            dl.append((yc, clean(" ".join(w[4] for w in lw[:cut])), clean(" ".join(w[4] for w in lw[cut:]))))
        if not dl:
            held.append((posno, numbers[0][1], "no description printed", ""))
            continue

        def on(yc):
            return [d for d in dl if abs(d[0] - yc) <= 3]

        if len(numbers) == 1:
            name = clean(" ".join((d[1] + " " + d[2]) for d in dl))
            if numbers[0][2]:
                name += " - " + numbers[0][2]
            rows.append((numbers[0][1], name, posno))
            continue
        nys = [n[0] for n in numbers]
        variants, dparts = [], []
        for yc, num, label in numbers:
            o = on(yc)
            v = clean(" ".join([d[2] for d in o] + ([label] if label else [])))
            variants.append(v)
            dparts.append(clean(" ".join(d[1] for d in o)))
        base_lines = [d for d in dl if not any(abs(d[0] - y) <= 3 for y in nys)]
        if any(d[0] > nys[0] + 3 for d in base_lines):
            # a line with no number below the first number (e.g. "(für DIN und NATO)" under one of two items): which
            # item it belongs to is a layout guess
            held.append((posno, numbers[0][1], "description line without a number below the first number", dtext_all))
            continue
        desc_on_later = any(dparts[k] for k in range(1, len(numbers)))
        if all(variants) and not desc_on_later and not any(d[2] for d in base_lines):
            base = clean(" ".join([d[1] for d in dl if d[1] and (d in base_lines or abs(d[0] - nys[0]) <= 3)]))
            if not base:
                held.append((posno, numbers[0][1], "several numbers, no base description", dtext_all))
                continue
            for (yc, num, label), v in zip(numbers, variants):
                sep = " " if base.endswith(":") else " - "
                rows.append((num, base + sep + v, posno))
            continue
        if all(dparts) and not any(variants):
            base = clean(" ".join(d[1] for d in base_lines))
            for (yc, num, label), dp in zip(numbers, dparts):
                rows.append((num, (base + " - " + dp) if base else dp, posno))
            continue
        held.append((posno, numbers[0][1], "several numbers without one clear name each", dtext_all))
    return rows, held


def read_words(words):
    rows, held = [], []
    for h in headers(words):
        r, hd = read_half(words, h)
        rows += r
        held += hd
    return rows, held


def pass_a(pdf):
    import pymupdf
    doc = pymupdf.open(pdf)
    out = []
    for page in doc:
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
        r, h = read_words(ws)
        out.append((page.number + 1, r, h))
    title = ""
    t = doc[0].get_text()
    m = re.search(r"ETI\.-Nr\.:\s*([\d ]+)\s*\n\s*Benennung:\s*\n?(.*?)(?:\n\s*\n|\n\s*Pos\.\s*\n)", t, re.S)
    if m:
        title = "AL-KO ETI " + "".join(m.group(1).split()) + ": " + clean(m.group(2).replace("\n", " "))
    return title, out


def pass_b(pdf):
    import pdfplumber
    out = []
    with pdfplumber.open(pdf) as doc:
        for i, page in enumerate(doc.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words(x_tolerance=1.5)]
            r, h = read_words(ws)
            out.append((i + 1, r, h))
    return out


def main(outp, label, *pdfs):
    res = []
    for f in pdfs:
        sha = hashlib.sha256(open(f, "rb").read()).hexdigest()
        title, a = pass_a(f)
        b = pass_b(f)
        lines, held, n = [], [], 0
        seen = {}
        agree_all = []
        for (pg, ra, ha), (_, rb, hb) in zip(a, b):
            sa = {(x[0], x[1]) for x in ra}
            sb = {(x[0], x[1]) for x in rb}
            agree = [x for x in ra if (x[0], x[1]) in sb]
            held += [{"page": pg, "pos": x[0], "number": x[1], "reason": x[2], "text": x[3]} for x in ha]
            held += [{"page": pg, "pos": x[2], "number": x[0], "reason": "passes disagree (pass A only)", "text": x[1]}
                     for x in ra if (x[0], x[1]) not in sb]
            held += [{"page": pg, "pos": x[2], "number": x[0], "reason": "passes disagree (pass B only)", "text": x[1]}
                     for x in rb if (x[0], x[1]) not in sa]
            for x in agree:
                agree_all.append((pg,) + x)
        conflict = set()
        for pg, num, name, pos in agree_all:
            if num in seen and seen[num] != name:
                conflict.add(num)
            seen.setdefault(num, name)
        done = set()
        for pg, num, name, pos in agree_all:
            if num in conflict or num in done:
                continue
            done.add(num)
            n += 1
            lines.append(f"{pg}|{n}|{num}|{name.replace('|', '/')[:200]}|1")
        held += [{"number": c, "reason": "number printed with two names on the sheet", "text": ""} for c in sorted(conflict)]
        res.append({"file": f, "doc": sha, "pages": len(a), "title": title, "rows": "\n".join(lines), "n_rows": len(lines),
                    "pass_a": sum(len(x[1]) for x in a), "pass_b": sum(len(x[1]) for x in b), "agree": len(agree_all),
                    "held": held})
        print(json.dumps({"sha16": sha[:16], "title": title[:70], "a": res[-1]["pass_a"], "b": res[-1]["pass_b"],
                          "rows": len(lines), "held": len(held)}, ensure_ascii=False))
    json.dump({"label": label, "sheets": res}, open(outp, "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main(*sys.argv[1:])

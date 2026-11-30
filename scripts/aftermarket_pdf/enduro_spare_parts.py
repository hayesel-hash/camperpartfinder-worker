"""Two-pass reader for the Enduro (EAL GmbH) "Ersatzteile Katalog für das Enduro Wohnwagenzubehör" (99472, 03/2019): one
parts page per mover model (EM 203 ... EM 505, AutoSteady), each row "<callout>  <Bezeichnung>  Art.-Nr. <number>" under
bold group headings ("Verkleidungen und Abdeckungen", "Antrieb und Getriebe", ...), model name in large type at the top.

A row is a baseline holding "Art.-Nr." followed by one token.  The words left of "Art.-Nr." are split into cells at gaps
over 8 pt: two or more cells -> first = drawing callout (dropped), rest = description; one cell starting right of the
page's callout column -> description only; otherwise held.  Group heading = the last baseline above without "Art.-Nr."
whose first word starts left of the callout column; model = the last large-type line (size > 14) above the row.
Held, never expanded: slash shorthand ("90908/9", "90737/38", "90449R/S", "90900/90901"); rows with a qualifier printed
before "Art.-Nr." on the Montageset pages ("unter 140 mm  Art.-Nr. 11791"); a number printed with two different
descriptions anywhere in the catalogue.
Pass A: pymupdf words (+ span sizes for the model line); pass B: pdfplumber words with size.  Rows kept only when both
passes give the same (page, number, description, section).
usage: python3 -I enduro_spare_parts.py <pdf> <out.json>
"""
import hashlib, json, re, sys
from collections import defaultdict

NUM = re.compile(r"^\d{5}[A-Z]?$")


def clean(s):
    return " ".join(s.split())


def baselines(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def cells(ws, gap=8):
    out = []
    for w in ws:
        if out and w[0] - out[-1][-1][2] <= gap:
            out[-1].append(w)
        else:
            out.append([w])
    return [clean(" ".join(w[4] for w in c)) for c in out], [c[0][0] for c in out]


def read_page(words):
    """words: (x0, y0, x1, y1, text, size) -> rows [(number, desc, section)], held"""
    bls = baselines(words)
    # Model block at the top right: each model line = large-type words (>= 14 pt) right of x 400 in the top 110 pt that
    # do not continue a large-type line starting further left ("Montageset für AL-KO Vario III" is a heading, not a
    # model), plus words whose vertical centre lies inside the first word and that start within 6 pt of the previous
    # word's end (joined without a space when under 3 pt: "EM303" + superscript "+", "EM405" + "SMART"); the first
    # "Art.-Nr. <n>" whose centre is 0-30 pt below the model line's centre is that unit's number (the complete mover).
    # The parts list stays left of x 480.
    rows, held = [], []
    top = [w for w in words if w[0] >= 400 and w[1] < 110]
    used, models = set(), []
    for w0 in sorted([w for w in top if w[5] >= 14], key=lambda w: (w[1], w[0])):
        if w0 in used:
            continue
        if any(w[5] >= 14 and w0[1] < (w[1] + w[3]) / 2 < w0[3] and -1 <= w0[0] - w[2] <= 10 for w in words if w is not w0):
            continue
        line = [w0]
        for w in sorted(top, key=lambda w: w[0]):
            if w in line or w in used or w[0] < line[-1][0]:
                continue
            if w0[1] < (w[1] + w[3]) / 2 < w0[3] and -1 <= w[0] - line[-1][2] <= 6:
                line.append(w)
        name = line[0][4]
        for prev, w in zip(line, line[1:]):
            name += ("" if w[0] - prev[2] < 3 else " ") + w[4]
        used.update(line)
        mc = (w0[1] + w0[3]) / 2
        art = sorted([w for w in top if w[4] == "Art.-Nr." and 0 < (w[1] + w[3]) / 2 - mc <= 30 and w not in used],
                     key=lambda w: w[1])
        if art:
            a = art[0]
            tail = [w for w in top if abs(w[1] - a[1]) < 2.5 and w[0] > a[0] and w not in used]
            used.add(a); used.update(tail)
            num = clean(" ".join(w[4] for w in sorted(tail, key=lambda w: w[0])))
            if NUM.match(num):
                rows.append((num, f"Enduro {name}", f"Enduro {name}"))
            else:
                held.append((num, "number is not one article number (slash shorthand or extra text)", name))
        models.append(name)
    bmodel = ", ".join(models)
    if used:
        words = [w for w in words if w not in used]
        bls = baselines(words)
    art_rows = []
    for yc, ws in bls:
        idx = [i for i, w in enumerate(ws) if w[4] == "Art.-Nr."]
        if len(idx) == 1 and idx[0] + 1 < len(ws):
            art_rows.append((yc, ws, idx[0]))
    if not art_rows:
        return rows, held
    firsts = [ws[0][0] for _, ws, i in art_rows if i > 0]
    if not firsts:
        return rows, held + [(clean(" ".join(w[4] for w in ws[i + 1:])), "Art.-Nr. with no text before it", "")
                             for _, ws, i in art_rows]
    callout_x = min(firsts)
    for yc, ws, i in art_rows:
        tail = ws[i + 1:]
        num = clean(" ".join(w[4] for w in tail))
        left = ws[:i]
        texts, xs = cells(left)
        if bmodel:
            model = bmodel
        else:
            model_ws = [w for _, b in bls if _ < yc for w in b if w[5] > 14]
            model = clean(" ".join(w[4] for w in baselines(model_ws)[-1][1])) if model_ws else ""
        heads = [b for _, b in bls if _ < yc and not any(w[4] == "Art.-Nr." for w in b) and b[0][0] < callout_x - 8
                 and all(w[5] <= 14 for w in b)]
        head = clean(" ".join(w[4] for w in heads[-1])) if heads else ""
        section = f"Enduro {model}: {head}" if head else f"Enduro {model}"
        if not NUM.match(num):
            held.append((num, "number is not one article number (slash shorthand or extra text)", " | ".join(texts)))
            continue
        if len(texts) >= 2:
            desc = " ".join(texts[1:])
        elif len(texts) == 1 and xs[0] > callout_x + 30:
            desc = texts[0]
        else:
            held.append((num, "cannot tell callout from description", " | ".join(texts)))
            continue
        if xs and xs[0] > 300:
            held.append((num, "qualifier printed before Art.-Nr. (Montageset layout)", " | ".join(texts)))
            continue
        rows.append((num, clean(desc), section))
    return rows, held


def pass_a(path):
    import pymupdf
    res = []
    for p in pymupdf.open(path):
        sizes = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    sizes.append((pymupdf.Rect(s["bbox"]), s["size"]))
        ws = []
        for w in p.get_text("words"):
            r = pymupdf.Rect(w[:4]); c = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            sz = max([s for rr, s in sizes if rr.x0 - 1 <= c[0] <= rr.x1 + 1 and rr.y0 - 1 <= c[1] <= rr.y1 + 1] or [0])
            ws.append((w[0], w[1], w[2], w[3], w[4], sz))
        res.append(read_page(ws))
    return res


def pass_b(path):
    import pdfplumber
    res = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"], w["size"])
                  for w in p.extract_words(extra_attrs=["size"])]
            res.append(read_page(ws))
    return res


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    agreed, held = [], []
    for pi, ((ra, ha), (rb, hb)) in enumerate(zip(a, b)):
        sa, sb = set(ra), set(rb)
        agreed += [(pi + 1,) + r for r in ra if r in sb]
        held += [{"page": pi + 1, "number": r[0], "reason": "pass B differs", "a": r[1]} for r in ra if r not in sb]
        held += [{"page": pi + 1, "number": r[0], "reason": "pass A differs", "b": r[1]} for r in rb if r not in sa]
        held += [{"page": pi + 1, "number": h[0], "reason": h[1], "text": h[2]} for h in ha]
    descs = defaultdict(set)
    for r in agreed:
        descs[r[1]].add(r[2])
    conflicts = {k: sorted(v) for k, v in descs.items() if len(v) > 1}
    sections, rows, n = {}, [], 0
    for pg, num, desc, sec in agreed:
        if num in conflicts:
            continue
        if sec not in sections.values():
            sections[str(len(sections) + 1)] = sec
        k = [k for k, v in sections.items() if v == sec][0]
        n += 1
        rows.append(f"{pg}|{n}|{num}|{desc}|{k}")
    json.dump({"doc": sha, "pages": len(a), "agree": not any(h["reason"].startswith("pass") for h in held),
               "sections": sections, "rows": "\n".join(rows), "conflicts": conflicts, "held": held},
              open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "numbers": len({r.split('|')[2] for r in rows}),
                      "conflicts": len(conflicts), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

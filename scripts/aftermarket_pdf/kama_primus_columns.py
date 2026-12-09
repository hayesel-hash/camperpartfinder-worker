"""Two-pass reader for Kama Fritid's Primus heater spare-parts lists with a labelled "Primus nr" column
("Kama Fritid - Primus Heater Spare Parts with Primus and KAMA Number Columns - undated.pdf", Michael's folder).

Layout: one list per heater model ("Reservdelslista Primus 2400 (GPS-240051)"), landscape pages printed rotated 90 degrees.
Header row "Nr | Benämning | Primus nr | KAMA nr | Pris"; a status word ("Utgått" = discontinued) may sit between the
Primus nr and KAMA nr cells; a row without Nr is a variant of the item above ("Vattentermostat 90°C (ersätter 860501)").
Kama Fritid is a Swedish distributor: the KAMA nr (GPS-858801) is Kama's stock number and is never a part; the Primus nr is
the maker's number printed in a column labelled with the maker's name (Larry's 27 Nov 2026 distributor decision).
"ersätter 860501" is Kama's note about Primus's own renumbering: kept in the name as printed, never a replacement link
(not the maker's own statement).

Pass A: pymupdf words in unrotated page space (columns are y bands, rows are x positions).
Pass B: pdfplumber words (upright coordinates after the /Rotate 90).
A row is read only when its Primus nr cell is one 4-8 digit token; both passes must give the same (number, name, model).
Name = Benämning cell + " [Primus <model> heater, item <Nr>]" (+ " [Utgått]" when the status word is printed).
The same number under several heater lists with the same name -> one row listing every model; different names -> held.

usage: python3 -I kama_primus_columns.py <pdf> <out.json>
"""
import collections
import hashlib
import json
import re
import sys

PRIMUS_NR = re.compile(r"^\d{4,8}$")
MODEL = re.compile(r"Reservdelslista\s+Primus\s+(\S+)")
NR = re.compile(r"^\d{1,2}[a-z]?\.$")


def build(lines, cols, model, page):
    """lines: list of word lists in reading order of the row axis; each word = (pos_along_columns, text).
    cols: dict name -> (lo, hi) along the column axis."""
    rows, held = [], []
    last_nr = None
    for ws in lines:
        cell = collections.defaultdict(list)
        for pos, t in sorted(ws, key=lambda w: w[0]):
            for name, (lo, hi) in cols.items():
                if lo <= pos < hi:
                    cell[name].append(t)
                    break
        if not cell.get("benamning") and not cell.get("primus"):
            continue
        nr = " ".join(cell.get("nr", []))
        if nr and NR.match(nr):
            last_nr = nr.rstrip(".")
        elif nr:
            held.append({"page": page, "reason": "Nr cell not a position", "text": nr})
            continue
        num = cell.get("primus", [])
        name = " ".join(cell.get("benamning", []))
        if len(num) != 1 or not PRIMUS_NR.match(num[0]):
            held.append({"page": page, "reason": "Primus nr cell not one number", "text": f"{num} {name}"})
            continue
        if not re.search(r"[A-Za-zÅÄÖåäö]", name):
            held.append({"page": page, "reason": "no name", "number": num[0]})
            continue
        status = " ".join(cell.get("status", []))
        desc = f"{name} [Primus {model} heater, item {last_nr}]" + (f" [{status}]" if status else "")
        rows.append((page, num[0], name, model, desc))
    return rows, held


def pass_a(page, pno):
    import pymupdf  # noqa: F401
    words = page.get_text("words")
    nrs = [w for w in words if w[4] == "Nr"]
    if not nrs:
        return [], [], None
    hx = nrs[0][0]
    # header words share the "Nr" label's line (the title "Reservdelslista Primus 2400" is on another line)
    head = {w[4]: w for w in words if w[4] in ("Nr", "Benämning", "Primus", "KAMA", "Pris") and abs(w[0] - hx) < 3}
    if not {"Nr", "Benämning", "Primus", "KAMA", "Pris"} <= set(head):
        return [], [], None
    # column axis = y (descending as the page reads left to right after rotation): use -y
    y = lambda w: -(w[1] + w[3]) / 2
    cy = lambda k: -(head[k][1] + head[k][3]) / 2
    primus_lo = -head["Primus"][3] - 8           # start of the "Primus nr" label minus tolerance
    kama_lo = -head["KAMA"][3] - 30              # KAMA cells (GPS-858801) start before the label
    cols = {"nr": (cy("Nr") - 15, -head["Benämning"][3] - 6), "benamning": (-head["Benämning"][3] - 6, primus_lo),
            "primus": (primus_lo, primus_lo + 50), "status": (primus_lo + 50, kama_lo),
            "kama": (kama_lo, cy("Pris") - 15), "pris": (cy("Pris") - 15, 1e9)}
    text = page.get_text()
    m = MODEL.search(text)
    model = m.group(1) if m else None
    byrow = collections.defaultdict(list)
    for w in words:
        if w[0] <= hx + 5:  # header and title lines
            continue
        byrow[round(w[0], 0)].append((y(w), w[4]))
    lines = [byrow[k] for k in sorted(byrow)]
    rows, held = build(lines, cols, model, pno)
    return rows, held, model


def pass_b(pl_page, pno):
    words = pl_page.extract_words(keep_blank_chars=False)
    head = {}
    for w in words:
        if w["text"] in ("Nr", "Benämning", "Primus", "KAMA", "Pris") and w["text"] not in head and w["top"] > 60:
            head[w["text"]] = w
    if not {"Nr", "Benämning", "Primus", "KAMA", "Pris"} <= set(head):
        return [], [], None
    htop = head["Nr"]["top"]
    primus_lo = head["Primus"]["x0"] - 8
    kama_lo = head["KAMA"]["x0"] - 30
    cols = {"nr": (0, head["Benämning"]["x0"] - 6), "benamning": (head["Benämning"]["x0"] - 6, primus_lo),
            "primus": (primus_lo, primus_lo + 50), "status": (primus_lo + 50, kama_lo),
            "kama": (kama_lo, head["Pris"]["x0"] - 15), "pris": (head["Pris"]["x0"] - 15, 1e9)}
    text = pl_page.extract_text() or ""
    m = MODEL.search(text.replace("\n", " "))
    model = m.group(1) if m else None
    byrow = collections.defaultdict(list)
    for w in words:
        if w["top"] <= htop + 5:
            continue
        byrow[round(w["top"], 0)].append(((w["x0"] + w["x1"]) / 2, w["text"]))
    lines = [byrow[k] for k in sorted(byrow)]
    rows, held = build(lines, cols, model, pno)
    return rows, held, model


def main(pdf, outp):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a_rows, b_rows, held = [], [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            ra, ha, _ = pass_a(page, i + 1)
            rb, hb, _ = pass_b(pl.pages[i], i + 1)
            a_rows += ra; b_rows += rb
            held += ha + [h for h in hb if h not in ha]
    sa, sb = collections.Counter(a_rows), collections.Counter(b_rows)
    agree = [r for r in a_rows if r in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass A only)", "text": r[4]} for r in a_rows if r not in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "text": r[4]} for r in b_rows if r not in sa]
    names, models, first = collections.defaultdict(set), collections.defaultdict(list), {}
    for pg, num, name, model, desc in agree:
        names[num].add("".join(name.split()).casefold())
        models[num].append(model)
        first.setdefault(num, (pg, name, desc))
    conflict = {n for n, v in names.items() if len(v) > 1}
    held += [{"number": n, "reason": "number printed with two names"} for n in sorted(conflict)]
    lines, k = [], {}
    for num, (pg, name, desc) in first.items():
        if num in conflict:
            continue
        ms = list(dict.fromkeys(models[num]))
        if len(ms) > 1:
            status = " [Utgått]" if desc.endswith(" [Utgått]") else ""
            desc = f"{name} [Primus heaters {', '.join(ms)}]" + status
        k[pg] = k.get(pg, 0) + 1
        lines.append(f"{pg}|{k[pg]}|{num}|{desc.replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "pass_a": len(a_rows), "pass_b": len(b_rows), "rows_agree": len(agree),
           "agree": len(agree) == len(a_rows) == len(b_rows), "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({x: out[x] for x in ("pass_a", "pass_b", "rows_agree", "agree")} | {"rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])

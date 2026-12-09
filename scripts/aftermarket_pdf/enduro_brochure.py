"""Two-pass reader for the Enduro (EAL GmbH) product brochure "Rangiersysteme für Wohnwagen und Zubehör" (August 2025):
free-layout marketing pages where article numbers appear inside running text lines:
  "Technische Daten EM515FL       Art.-Nr. 11774"            (mover model)
  "• EM315                     Art.-Nr. 11773     (S.9)"     (model list on the Bluetooth-adapter page)
  "Bluetooth-Adapter  BC101 als Zubehör, Art.-Nr. 11797 (S.21)"
  "2 x Montageklammer für Rangierhilfe 50 x 50 ink.  inkl. 1x Spacer 15 mm" / "Art. Nr.11776"   (number on its own line)
  "Spacer" / "15 mm     Art.-Nr. 90400"                       (short label: the line above is prepended)

Per occurrence: description = the text left of "Art.-Nr." on the same line, cleaned (bullets, "Technische Daten",
"als Zubehör", page references "(S.n)", leading ":" dropped); a model code alone (EM515FL, LI1230BT) is kept as it is;
otherwise, when it has fewer than 2 words of 3+ letters (or is empty), the previous text line is prepended unless that
line itself carries an article number (number alone on its line -> previous line only; "bis 1800 kg" ->
"Montageset AL-KO M bis 1800 kg"). pdfplumber chars are de-duplicated first (fake-bold text is drawn twice). A number printed with several different
descriptions keeps the one from a "Technische Daten" line if every other description is contained in it; otherwise
it is held. Lines naming two article numbers are split at each "Art.-Nr.". A number whose description names
another maker's product (AL-KO / BPW in brackets is the chassis version and is kept as printed) is NOT treated as that
maker's part. Pages whose text never names ENDURO (the PROUSER lithium-battery page) are another brand and are not read.
The output keeps each page's ENDURO product heading (17-19 pt line, pass A) as context for the drop's description.

Pass A = pymupdf text lines (dict, spans joined, block order); pass B = pdfplumber words grouped into lines by
baseline (top-to-bottom, left-to-right). Only (number, description) pairs both passes give are kept.
usage: python3 -I enduro_brochure.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

ART = re.compile(r"Art\.?\s*-?\s*Nr\.?\s*:?\s*(\d{5}(?:[A-Z]{1,2})?)\b")
PAGEREF = re.compile(r"\(\s*S\.\s*\d+\s*\)")


def clean(s):
    s = PAGEREF.sub(" ", s)
    s = re.sub(r"^[•·\-–\s]+", "", s)
    s = re.sub(r"\bTechnische Daten\b", " ", s)
    s = re.sub(r"\bals Zubehör\b", " ", s)
    s = re.sub(r"[,:;\s]+$", "", " ".join(s.split()))
    return s.strip(" ,:")


MODEL = re.compile(r"^[A-Z]{2,}\d{2,}[A-Z0-9+]*(?: \((?:AL-KO|BPW)\))?$")


def words_ok(s):
    """A model code alone (EM515FL, LI1230BT, AS201 (AL-KO)) or at least two words of 3+ letters."""
    return bool(MODEL.match(s)) or len(re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", s)) >= 2


def occurrences(lines, page):
    out = []
    for k, line in enumerate(lines):
        ms = list(ART.finditer(line))
        if not ms:
            continue
        start = 0
        for m in ms:
            left = line[start:m.start()]
            start = m.end()
            td = "Technische Daten" in left
            d = clean(left)
            if not words_ok(d):
                prev = clean(lines[k - 1]) if k > 0 and not ART.search(lines[k - 1]) else ""
                d = clean((prev + " " + d).strip())
            if d:
                out.append({"page": page, "number": m.group(1), "desc": d, "td": td})
    return out


def page_heading(page):
    """The page's ENDURO product heading (17-19 pt line naming ENDURO), '' if none; pages whose text never names ENDURO
    (e.g. the PROUSER lithium battery page) are another brand: None (not read)."""
    if "ENDURO" not in page.get_text().upper():
        return None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = " ".join(" ".join(s["text"] for s in l["spans"]).split())
            if l["spans"] and 17 <= max(s["size"] for s in l["spans"]) <= 19 and "ENDURO" in t.upper():
                return t
    return ""


def pass_a(path):
    import pymupdf
    res = []
    for i, p in enumerate(pymupdf.open(path)):
        if page_heading(p) is None:
            continue
        lines = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = " ".join(s["text"] for s in l["spans"]).strip()
                if t:
                    lines.append(" ".join(t.split()))
        res += occurrences(lines, i + 1)
    return res


def pass_b(path):
    import pdfplumber
    res = []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            if "ENDURO" not in (p.extract_text() or "").upper():
                continue
            ws = sorted(p.dedupe_chars().extract_words(x_tolerance=1.5, keep_blank_chars=False), key=lambda w: (round(w["bottom"]), w["x0"]))
            rows = []
            for w in ws:
                if rows and abs(rows[-1][0] - w["bottom"]) <= 2.0:
                    rows[-1][1].append(w)
                else:
                    rows.append([w["bottom"], [w]])
            lines = [" ".join(x["text"] for x in sorted(r[1], key=lambda x: x["x0"])) for r in rows]
            res += occurrences(lines, i + 1)
    return res


def resolve(occ):
    by = {}
    for o in occ:
        by.setdefault(o["number"], []).append(o)
    rows, held = {}, {}
    for n, os_ in by.items():
        descs = {o["desc"] for o in os_}
        if len(descs) == 1:
            rows[n] = (descs.pop(), sorted({o["page"] for o in os_}))
            continue
        td = {o["desc"] for o in os_ if o["td"]}
        if len(td) == 1:
            t = next(iter(td))
            if all(d in t or t in d for d in descs):
                rows[n] = (t, sorted({o["page"] for o in os_}))
                continue
        held[n] = sorted(descs)
    return rows, held


def main(pdf, out):
    a_rows, a_held = resolve(pass_a(pdf))
    b_rows, b_held = resolve(pass_b(pdf))
    agreed = {n: v for n, v in a_rows.items() if b_rows.get(n, (None,))[0] == v[0]}
    disagree = sorted((set(a_rows) | set(b_rows)) - set(agreed))
    doc = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    import pymupdf
    heads = {i + 1: page_heading(p) for i, p in enumerate(pymupdf.open(pdf))}
    json.dump({"doc": doc, "headings": heads,
               "agreed": {n: {"desc": d, "pages": p} for n, (d, p) in sorted(agreed.items())},
               "disagree": {n: [a_rows.get(n), b_rows.get(n)] for n in disagree},
               "held": {**a_held, **b_held}}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc16": doc[:16], "agreed": len(agreed), "disagree": len(disagree), "held": len(set(a_held) | set(b_held))}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

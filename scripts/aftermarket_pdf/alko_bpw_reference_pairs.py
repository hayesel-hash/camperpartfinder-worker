"""AL-KO "Zusatzkatalog Anhängerkomponenten - Referenz BPW Fahrzeugtechnik" (2018): Bestell-Nr. / Referenz-Nr. pairs.

The supplement lists the former BPW Fahrzeugtechnik (BPW-FZT) light-trailer range under AL-KO order numbers
("Bestell-Nr.", 7 digits) with the old BPW reference number ("Referenz-Nr.", e.g. 47.23.403.010 or
05.447.26.23.1) printed directly to its right on the same baseline. This reader returns only those
same-baseline pairs, on pages whose text has both "Bestell-Nr." and "Referenz-Nr." headers.

Two independent passes must agree on (page, Bestell-Nr., Referenz-Nr.):
  A  pymupdf words, B  pdfplumber extract_words.
Rows with more than one pair on the same baseline (axle tables: one pair per wheel-connection column) are
returned with multi=True so callers can hold them until a column-attribute reader exists.

Description (pass A): the page heading (spans >= 18 pt in the top 150 pt), the "Verkaufsbezeichnung" text left
of the Bestell-Nr. on the same row (carried down to the following rows of the same table until the next one),
the table's header words, and the row's other printed values in order - not interpreted.

Usage: python3 -I alko_bpw_reference_pairs.py <pdf> <first_printed_page> [--json]
"""
import json, re, sys

import pdfplumber
import pymupdf

BEST = re.compile(r"^\d{7}$")
REF = re.compile(r"^\d{2}\.\d{2,4}\.\d{2,3}\.\d{2,3}(?:\.\d)?$")


def _pairs(words):
    """words: list of (x0, top, x1, bottom, text). Returns [(bestell_word, referenz_word)]."""
    out = []
    for w in words:
        if not REF.match(w[4]):
            continue
        left = [v for v in words if abs(v[3] - w[3]) < 1.5 and v[2] <= w[0] + 0.5 and w[0] - v[2] < 40]
        if not left:
            continue
        v = max(left, key=lambda v: v[2])
        if BEST.match(v[4]):
            out.append((v, w))
    return out


def pass_a(path, first):
    doc = pymupdf.open(path)
    res = {}
    for pi, page in enumerate(doc):
        t = page.get_text()
        if "Bestell-Nr." not in t or "Referenz-Nr." not in t:
            continue
        # drop rotated text (side tabs such as "Kegelrollenlager", diagonal header labels)
        rot = [pymupdf.Rect(l["bbox"]) for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])
               if abs(l["dir"][1]) > 0.01]
        allw = [tuple(w[:5]) for w in page.get_text("words")]
        words = [w for w in allw
                 if not any(r.contains(pymupdf.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)) for r in rot)]
        heading = []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["size"] >= 18 and s["bbox"][1] < 150 and s["text"].strip():
                        heading.append(s["text"].strip())
        heading = " ".join(heading)
        pairs = _pairs(words)
        rows = {}
        for b, r in pairs:
            rows.setdefault(round(b[3]), []).append((b, r))
        # header line: the "Bestell-Nr." word nearest above each row
        heads = [w for w in allw if w[4] == "Bestell-Nr."]  # header labels are often printed diagonally
        current_vb = {}
        for y in sorted(rows):
            prs = rows[y]
            line = sorted([w for w in words if abs(w[3] - y) < 1.5], key=lambda w: w[0])
            hb = [h for h in heads if h[1] < y]
            hdr = max(hb, key=lambda h: h[1]) if hb else None
            hdr_words = []
            if hdr is not None:
                hdr_words = [w[4] for w in sorted(allw, key=lambda w: (round(w[3]), w[0]))
                             if hdr[1] - 14 <= w[1] <= hdr[3] + 12 and w[0] >= hdr[0] - 120]
            has_vb = any(w.startswith("Verkaufs") for w in hdr_words)
            # group title: nearest text line between the header and this row that holds no order number
            # (e.g. "Achsaggregat RONDO DB2/1355, Radbremse S2005-7 RASK")
            group = ""
            if hdr is not None:
                above = {}
                for w in words:
                    if hdr[3] + 12 < w[1] and w[3] < y - 1.5:
                        above.setdefault(round(w[3]), []).append(w)
                for k in sorted(above, reverse=True):
                    L = sorted(above[k], key=lambda w: w[0])
                    if any(BEST.match(w[4]) for w in L):
                        continue
                    if L and re.match(r"[A-Za-zÄÖÜ]", L[0][4]) and len(L) >= 2:
                        group = " ".join(w[4] for w in L)
                    break
            for b, r in prs:
                left = [w[4] for w in line if w[2] <= b[0]]
                # Verkaufsbezeichnung only where the table has that column: the words left of the number after
                # the leading weight band ("bis 1200", "540-1000"), carried down until the next one in this table
                lt = " ".join(left)
                lt = re.sub(r"^(bis\s+[\d.]+|\d{3,4}\s*[-–]\s*\d{3,4})\s*", "", lt).strip() if has_vb else ""
                key = hdr[1] if hdr is not None else None
                if lt:
                    current_vb[key] = lt
                vb = current_vb.get(key, "") if has_vb else ""
                res[(pi + first, b[4], r[4])] = {
                    "printed_page": pi + first, "pdf_page": pi + 1, "bestell_nr": b[4], "referenz_nr": r[4],
                    "multi": len(prs) > 1, "heading": heading, "verkaufsbezeichnung": vb if len(prs) == 1 else "",
                    "verkaufsbezeichnung_on_row": bool(lt) and len(prs) == 1,
                    "group": group, "header": " ".join(hdr_words), "row_text": " ".join(w[4] for w in line)}
    return res


def pass_b(path, first):
    res = set()
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            # pdfplumber scrambles the condensed header cells ("B est el i l n - c N l r"), so pass B has no
            # header gate: the same-baseline 7-digit + dotted-reference pattern is specific enough, and only
            # pairs pass A also found on a page with both headers are kept.
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words(keep_blank_chars=False)]
            for b, r in _pairs(words):
                res.add((pi + first, b[4], r[4]))
    return res


def read(path, first):
    a = pass_a(path, first)
    b = pass_b(path, first)
    agreed = [a[k] for k in sorted(a) if k in b]
    only_a = sorted(k for k in a if k not in b)
    only_b = sorted(k for k in b if k not in a)
    return agreed, only_a, only_b


if __name__ == "__main__":
    agreed, only_a, only_b = read(sys.argv[1], int(sys.argv[2]))
    if "--json" in sys.argv:
        print(json.dumps({"rows": agreed, "only_a": only_a, "only_b": only_b}, ensure_ascii=False, indent=1))
    else:
        for r in agreed[:15]:
            print(r)
        print("agreed", len(agreed), "single", sum(not r["multi"] for r in agreed), "only_a", len(only_a), "only_b", len(only_b))
        print(only_a[:10], only_b[:10])

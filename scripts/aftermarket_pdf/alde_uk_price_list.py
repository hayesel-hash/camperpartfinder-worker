"""Two-pass reader for the Alde UK price list (e.g. "Alde UK Catalogue 24 2019 Price List.xlsx", Acrobat print of an
Excel sheet): one ruled row per line, columns Product Code (x < 100) | Page (catalogue page or N/S) | Description
(x 128-450) | GBP Ex-VAT | Incl. VAT.  Section headings ("COMPACT 3020 HE COMBI BOILERS") are description-only lines.

Numbers: Alde prints "3010‐615" (U+2010 hyphen) here, "3020 011" in its catalogues and 3010615 in its own lists; the
supplied lane stores the 7 digits without the separator (same rule as the Alde catalogue drops, 27 Nov), and the
printed form is kept at the end of the description.  7-digit codes printed without a separator (0714871) are kept.
Not rows: "—" codes, descriptions that are only a pointer ("[SEE 3020‐9051]", "[AS CATALOGUE p64]"), codes of any
other shape (3020‐9090 has 8 digits), and a number printed with two different descriptions.

Pass A: pymupdf words; pass B: pdfplumber words.  Rows are kept only when both passes give them identically.
usage: python3 -I alde_uk_price_list.py <pdf> <out.json> "<section prefix>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^(\d{4})[‐‑–-](\d{3})$|^(\d{7})$")


def _rows(words, page_no):
    """words: (x0, top, bottom, text). Returns [(section, number, printed, description)], held."""
    lines = {}
    for w in words:
        y = round((w[1] + w[2]) / 2)
        key = next((k for k in lines if abs(k - y) <= 2), y)
        lines.setdefault(key, []).append(w)
    out, held, section = [], [], ""
    for y in sorted(lines):
        ws = sorted(lines[y], key=lambda w: w[0])
        code = [w for w in ws if w[0] < 100]
        desc_w = [w for w in ws if 128 <= w[0] < 450]
        desc = " ".join(w[3] for w in desc_w).strip()
        if not code:
            if desc and desc.upper() == desc and not desc.startswith("["):
                section = desc
            continue
        if len(code) != 1:
            held.append({"page": page_no, "text": " ".join(w[3] for w in ws), "reason": "several words in the code column"})
            continue
        c = code[0][3]
        m = CODE.match(c)
        if not m:
            if c not in ("—", "Product"):
                held.append({"page": page_no, "code": c, "reason": "code shape not a 7-digit Alde number"})
            continue
        if not desc or desc.startswith("["):
            held.append({"page": page_no, "code": c, "text": desc, "reason": "pointer or empty description"})
            continue
        number = m.group(3) or (m.group(1) + m.group(2))
        out.append((section, number, c, desc))
    return out, held


def main(pdf, out, prefix):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    rows_a, rows_b, held = [], [], []
    with pdfplumber.open(pdf) as pl:
        for i in range(doc.page_count):
            a, ha = _rows([(w[0], w[1], w[3], w[4]) for w in doc[i].get_text("words")], i + 1)
            b, _ = _rows([(w["x0"], w["top"], w["bottom"], w["text"]) for w in pl.pages[i].extract_words(x_tolerance=1.5)], i + 1)
            rows_a += [(i + 1,) + r for r in a]
            rows_b += [(i + 1,) + r for r in b]
            held += ha
    sb = set(rows_b)
    agree = [r for r in rows_a if r in sb]
    descs = {}
    for r in agree:
        descs.setdefault(r[2], set()).add(r[4])
    conflicts = sorted(n for n, d in descs.items() if len(d) > 1)
    sections, lines, seen = {}, [], set()
    k = {}
    for page, sec, num, printed, desc in agree:
        if num in conflicts or num in seen:
            continue
        seen.add(num)
        sid = sections.setdefault(f"{prefix} - {sec}" if sec else prefix, str(len(sections)))
        k[page] = k.get(page, 0) + 1
        printed_note = "" if printed == num else f" (printed {printed})"
        lines.append(f"{page}|{k[page]}|{num}|{desc}{printed_note}|{sid}")
    res = {"doc": sha, "pages": doc.page_count, "agree": set(rows_a) == sb,
           "only_a": sorted(set(rows_a) - sb)[:20], "only_b": sorted(sb - set(rows_a))[:20],
           "sections": {v: s for s, v in sections.items()}, "rows": "\n".join(lines),
           "conflicts": conflicts, "held": held}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({"doc": sha[:16], "agree": res["agree"], "rows": len(lines), "conflicts": len(conflicts),
                      "held": len(held), "only_a": res["only_a"][:3], "only_b": res["only_b"][:3]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

"""Apuljack Electronics fridge-display fitting sheets (Doc Ref AE-FI-nnnnn): the page-1 instruction sentence
"... replacement display for <MODEL> <BRAND> <fridge models> (Equivalent to part number <code> or EAN <ean>)"
plus "Product Code: <code>" or "Part Number: <code>".

The maker states that its display is equivalent to the named brand's part number: aftermarket_xref lane,
relation `replaces`. The brand must be printed in the same sentence (exactly one candidate word after removing
the sheet's own vocabulary); otherwise the sheet is held. The EAN is kept as printed for qualifiers only (it is an
alternative identifier of the same part, not a second target). Fridge models in the sentence are fitment.

Two independent passes over page 1: A pymupdf plain text, B pdfplumber extract_text; accepted only when both
yield the same (product_code, brand, oem_number, ean).

Usage: python3 -I apuljack_equivalent_line.py <pdf> [--json]
"""
import json
import re
import sys

PRODUCT = re.compile(r"(?:Product\s+Code|Part\s+Number):\s*([A-Z0-9][A-Z0-9-]{3,39})")
SENTENCE = re.compile(r"Installation\s+instructions\s+(.*?)\(\s*Equivalent\s+to\s+part\s+number\s+"
                      r"([A-Za-z0-9][A-Za-z0-9./-]{1,39})(?:\s+or\s+(EAN\s*\d+))?\s*\)", re.I | re.S)
CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$")
DOCREF = re.compile(r"Doc\W*Ref:\W*(AE-[A-Z]+-\d+)\W*(V[\d.]+|Issue\s*\d+)?")
OWN_WORDS = {"for", "replacement", "display", "fridge", "aes", "mes", "and", "the", "led", "two-door", "2-door"}


def _norm(s):
    return " ".join(s.replace("Ê", " ").replace("ﬁ", "fi").split())


def parse_text(text):
    """(product_code, brand, oem_number, ean_as_printed, held_reason, doc_ref) from page-1 text."""
    t = _norm(text)
    dm = DOCREF.search(t)
    doc_ref = (dm.group(1) + (" " + dm.group(2) if dm.group(2) else "")) if dm else None
    pm = PRODUCT.search(t)
    sm = SENTENCE.search(t)
    if not pm or not sm:
        return None, None, None, None, "no Product Code / Part Number or no Equivalent sentence", doc_ref
    words = [w.strip(",") for w in sm.group(1).split()]
    brands = sorted({w for w in words if w.isalpha() and w[0].isupper() and w.lower() not in OWN_WORDS})
    if len(brands) != 1:
        return pm.group(1), None, None, None, "brand not exactly one word in the sentence: %s" % brands, doc_ref
    oem = sm.group(2)
    if not CODE.match(oem):
        return pm.group(1), brands[0], None, None, "target is not one printed code: " + oem, doc_ref
    return pm.group(1), brands[0], oem, sm.group(3), None, doc_ref


def pass_a(path):
    import pymupdf
    return parse_text(pymupdf.open(path)[0].get_text())


def pass_b(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return parse_text(pdf.pages[0].extract_text() or "")


def read(path):
    a, b = pass_a(path), pass_b(path)
    out = {"pass_a": a, "pass_b": b, "rows": [], "held": None}
    if a != b:
        out["held"] = "passes disagree"
    elif a[4]:
        out["held"] = a[4]
    else:
        out["rows"] = [{"aftermarket_maker": "Apuljack", "aftermarket_number": a[0], "oem_brand": a[1],
                        "oem_number": a[2], "ean_as_printed": a[3], "doc_ref": a[5], "page": 1}]
    return out


if __name__ == "__main__":
    res = read(sys.argv[1])
    print(json.dumps(res, indent=1) if "--json" in sys.argv else res)

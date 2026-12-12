"""Apuljack Electronics sheets whose page-1 title reads
"Replacement <item words> for <Brand> <MODEL> (<number>)" plus "Product Code: <code>"
(e.g. AE-UI-00009 V2.0: "Replacement Control Panel PCB for Nordelettronica NE183-T56 (1432.183.02)").

Maker's own explicit replacement statement, replaced brand named on the page (aftermarket_xref lane).
Two independent passes over page 1:
  A  pymupdf plain text (whitespace normalised);
  B  pdfplumber extract_text.
Both must give the same (product_code, brand, model, bracketed number). The model designation is the
replaced part's identity as printed; the bracketed number is unlabelled on the page and is returned only
as a qualifier (it is not known to be the brand's own number). "Replacement for <Brand> ..." (no item
words) belongs to apuljack_replaces_line.py and does not match here; "for the ..." does not match, except
"for the original <Brand> <MODEL>" (AE-FI-00008 V2.1: "Replacement PCB for the original Sargent EM40", 6 Dec 2026).
A title with "or" / "/" / "," / "&" / "and" after the brand is held (never split).

Usage: python3 -I apuljack_replacement_pcb_for.py <pdf> [--json]
"""
import json
import re
import sys

PRODUCT = re.compile(r"Product\s+Code:\s*([A-Z0-9][A-Z0-9-]{3,39})")
TITLE = re.compile(
    r"\bReplacement((?:\s+[A-Z][A-Za-z]*){1,5})\s+for\s+(?:the\s+original\s+)?([A-Z][a-z]{2,})\s+"
    r"([A-Z0-9][A-Za-z0-9./-]{1,39})(?:\s+\(([A-Za-z0-9./-]{2,40})\))?([^\n]{0,20})"
)
DOCREF = re.compile(r"Doc\W*Ref:\W*(AE-[A-Z]+-\d+)\W*(V[\d.]+|Issue\s*\d+)?")
MULTI = re.compile(r"^\s*(?:or|and|/|,|&)\b|^\s*[/,&]")


def _norm(s):
    s = s.replace("Ê", " ").replace("ﬁ", "fi")
    return " ".join(s.split())


def parse_text(text):
    """(product_code, brand, model, bracketed, item, held_reason, doc_ref)."""
    t = _norm(text)
    pm, tm, dm = PRODUCT.search(t), TITLE.search(t), DOCREF.search(t)
    doc_ref = (dm.group(1) + (" " + dm.group(2) if dm.group(2) else "")) if dm else None
    if not pm or not tm:
        return None, None, None, None, None, "no Product Code or no 'Replacement ... for <Brand>' title", doc_ref
    item, brand, model, bracketed, tail = (tm.group(1).strip(), tm.group(2), tm.group(3).rstrip("."),
                                          tm.group(4), tm.group(5))
    if MULTI.search(tail or ""):
        return pm.group(1), brand, None, None, item, "alternatives after the replaced model: " + tm.group(0), doc_ref
    return pm.group(1), brand, model, bracketed, item, None, doc_ref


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
        return out
    code, brand, model, bracketed, item, held, doc_ref = a
    if held:
        out["held"] = held
        return out
    out["rows"] = [{"page": 1, "product_code": code, "brand": brand, "target": model,
                    "bracketed_as_printed": bracketed, "item": item, "doc_ref": doc_ref}]
    return out


if __name__ == "__main__":
    res = read(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res["rows"]:
            print(r["product_code"], "replaces", r["brand"], r["target"], "(", r["bracketed_as_printed"], ")",
                  r["doc_ref"])
        print("held:", res["held"])

"""Apuljack Electronics installation sheets (Doc Ref AE-xx-nnnnn): "Product Code: <code>" plus a
"Replaces <BRAND> <code>, <code> & <code>." sentence on the first page.

This is the maker's own explicit replacement statement with the replaced brand named on the page
(aftermarket_xref lane). Two independent passes over the first page:
  A  pymupdf plain text (lines joined, whitespace normalised);
  B  pdfplumber extract_text.
Some sheets (AE-UI charger / panel series) print the statement as a title line instead:
"Replacement for <BRAND> <code> and <code>" (a line of its own on page 1). That line is read the same way
(same brand / alternatives / one-printed-code rules); "Replacement PCB for the ..." lines do not match.

Each pass yields (product_code, brand, [targets as printed]); the sheet is accepted only when both
passes agree exactly. Targets are kept as printed (no case or letter/digit changes). A sentence that
names no brand-like word before the first code, or a list with "or" / "/" alternatives, is reported
as `held` (never split or guessed). Wiring tables, enhancements and "suits" lines are fitment/notes.

Usage: python3 -I apuljack_replaces_line.py <pdf> [--json]
"""
import json
import re
import sys

PRODUCT = re.compile(r"Product\s+Code:\s*([A-Z0-9][A-Z0-9-]{3,39})")
REPLACES = re.compile(r"\bReplaces\s+(.+?)\.(?:\s|$)", re.S)
REPLACEMENT_FOR = re.compile(r"^[ \t]*Replacement for[ \t]+(\S.*?)[ \t.]*$", re.M)
CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$")
DOCREF = re.compile(r"Doc\W*Ref:\W*(AE-[A-Z]+-\d+)\W*(V[\d.]+|Issue\s*\d+)?")


def _norm(s):
    s = s.replace("Ê", " ").replace("ﬁ", "fi")
    return " ".join(s.split())


def parse_text(text):
    """(product_code, brand, targets, held_reason, doc_ref) from one page's text."""
    t = _norm(text)
    pm = PRODUCT.search(t)
    rm = REPLACES.search(t)
    dm = DOCREF.search(t)
    doc_ref = (dm.group(1) + (" " + dm.group(2) if dm.group(2) else "")) if dm else None
    if rm:
        body = rm.group(1).strip()
    else:
        fm = REPLACEMENT_FOR.search(text.replace("\u00ca", " "))
        body = _norm(fm.group(1)) if fm else None
    if not pm or not body:
        return None, None, [], "no Product Code or no Replaces sentence", doc_ref
    if re.search(r"\bor\b|/", body):
        return pm.group(1), None, [], "alternatives in the Replaces sentence: " + body, doc_ref
    parts = [p.strip() for p in re.split(r",|&|\band\b", body) if p.strip()]
    first = parts[0].split()
    if len(first) != 2 or CODE.match(first[0]) is None or not first[0].isalpha():
        return pm.group(1), None, [], "brand not a single word before the first code: " + body, doc_ref
    brand, parts[0] = first[0], first[1]
    if not all(CODE.match(p) and " " not in p for p in parts):
        return pm.group(1), brand, [], "a target is not one printed code: " + body, doc_ref
    return pm.group(1), brand, parts, None, doc_ref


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
    code, brand, targets, held, doc_ref = a
    if held:
        out["held"] = held
        return out
    out["rows"] = [{"page": 1, "product_code": code, "brand": brand, "target": t, "doc_ref": doc_ref}
                   for t in targets]
    return out


if __name__ == "__main__":
    res = read(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res["rows"]:
            print(r["product_code"], "replaces", r["brand"], r["target"], r["doc_ref"])
        print("held:", res["held"])

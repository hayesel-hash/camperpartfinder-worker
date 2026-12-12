"""Apuljack Electronics user-instruction sheets (Doc Ref AE-UI-nnnnn) whose page 1 prints only the model and
"Part Number: <code>", and whose overview / installation text says
"The <MODEL> Plus is a direct swap for the original <Brand> <MODEL>" (e.g. AE-UI-00022 ZF0268 PLUS).

The maker states that its unit directly replaces the named brand's model: aftermarket_xref lane, relation
`replaces`. Accepted only when
  - page 1 has exactly one "Part Number:" code (the Apuljack number),
  - exactly one "direct swap for the original <Brand> <MODEL>" sentence exists in the document, with one
    brand word and one printed model code (kept exactly as printed),
  - the model in that sentence is the model named in the page-1 title ("<MODEL> PLUS") and
  - two independent passes agree: A pymupdf plain text, B pdfplumber extract_text (all pages).
Anything else is held (never split or guessed). Size / connector statements are kept as qualifiers.

Usage: python3 -I apuljack_direct_swap.py <pdf> [--json]
"""
import json
import re
import sys

PART = re.compile(r"Part\s+Number:\s*([A-Z0-9][A-Z0-9-]{2,39})\b")
SWAP = re.compile(r"\bdirect\s+swap\s+for\s+the\s+original\s+([A-Z][A-Za-z]+)\s+([A-Za-z0-9][A-Za-z0-9./-]{1,39}?)[,.]?(?=\s|$)")
TITLE = re.compile(r"\b([A-Z0-9][A-Z0-9-]{2,39})\s+PLUS\b")
DOCREF = re.compile(r"Doc\W*Ref:\W*(AE-[A-Z]+-\d+)\W*(V[\d.]+|Issue\s*\d+)?")


def _norm(s):
    return " ".join(s.replace("Ê", " ").replace("ﬁ", "fi").split())


def parse_pages(pages):
    """(part_number, brand, model, held_reason, doc_ref, swap_page) from a list of page texts."""
    norm = [_norm(p) for p in pages]
    dm = DOCREF.search(norm[0]) if norm else None
    doc_ref = (dm.group(1) + (" " + dm.group(2) if dm.group(2) else "")) if dm else None
    parts = PART.findall(norm[0]) if norm else []
    if len(set(parts)) != 1:
        return None, None, None, "page 1 has not exactly one Part Number: %s" % parts, doc_ref, None
    swaps = [(i + 1, m.group(1), m.group(2)) for i, t in enumerate(norm) for m in SWAP.finditer(t)]
    if len({(b, c) for _, b, c in swaps}) != 1:
        return parts[0], None, None, "not exactly one direct-swap statement: %s" % swaps, doc_ref, None
    page, brand, model = swaps[0]
    titles = set(TITLE.findall(norm[0]))
    if titles != {model}:
        return parts[0], brand, model, "page-1 title model %s is not the replaced model" % sorted(titles), doc_ref, page
    return parts[0], brand, model, None, doc_ref, page


def pass_a(path):
    import pymupdf
    return parse_pages([p.get_text() for p in pymupdf.open(path)])


def pass_b(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return parse_pages([(p.extract_text() or "") for p in pdf.pages])


def read(path):
    a, b = pass_a(path), pass_b(path)
    out = {"pass_a": a, "pass_b": b, "rows": [], "held": None}
    if a != b:
        out["held"] = "passes disagree"
    elif a[3]:
        out["held"] = a[3]
    else:
        out["rows"] = [{"aftermarket_maker": "Apuljack", "aftermarket_number": a[0], "oem_brand": a[1],
                        "oem_number": a[2], "doc_ref": a[4], "page": a[5]}]
    return out


if __name__ == "__main__":
    res = read(sys.argv[1])
    print(json.dumps(res, indent=1) if "--json" in sys.argv else res)

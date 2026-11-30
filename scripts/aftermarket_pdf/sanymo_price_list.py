"""Two-pass reader for the SANYMO (VADAC B.V., Deventer NL) "PRICE LIST 2024/25" pages at the back of the
"Product catalog 2024/25": a three-column table "Product | Article Code | Retail Price" with bold group headings
("Water Heaters", "Submersible pumps", "OEM Replacement Parts", "Quick connectors", ...) on their own lines.

Row assembly (the same in both passes; only the word source differs):
  - a price-list page is one whose words include "PRICE" + "LIST" and the header pair "Article" "Code";
  - the Article Code column starts 15 pt left of the "Article" header word; a row is a baseline holding a 7-digit word in
    that column; the product is every word on the same baseline left of the column; the retail price is not kept;
  - a group heading is a baseline with words in the product column only (no code, no price) below the header row.
Checks that hold a row (never corrected):
  - a code printed with two different product texts anywhere in the price list ("6030100" is "SANYMO3" on one page and
    "SANYMO AquaSnap DWP-10" on the next);
  - a product-page conflict: when a catalogue page (not a price-list page) names exactly one of the price-list model
    tokens ("XP-12") and prints exactly one "Article Code: NNNNNNN", that code must equal the price-list code for the
    model (the XP-12 page prints 6020120, the price list 6020020 -> held).
Pass A: pymupdf words.  Pass B: pdfplumber extract_words.  Rows are kept only when both passes give the same
(number, product, heading).
usage: python3 -I sanymo_price_list.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

CODE = re.compile(r"^\d{7}$")


def lines_of(words, tol=3.0):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def is_price_page(words):
    t = [w[4] for w in words]
    return "PRICE" in t and "LIST" in t and "Article" in t and "Code" in t


def read_price_page(words):
    """-> list of (code, product, heading)"""
    art = [w for w in words if w[4] == "Article"]
    if not art:
        return []
    hdr = art[0]
    col = hdr[0] - 15
    rows, heading = [], ""
    for yc, ws in lines_of(words):
        if yc <= (hdr[1] + hdr[3]) / 2 + 3:
            continue
        codes = [w for w in ws if CODE.match(w[4]) and col <= w[0] < hdr[2] + 40]
        left = [w for w in ws if w[2] <= col]
        right = [w for w in ws if w[0] >= col]
        if codes:
            rows.append((codes[0][4], " ".join(w[4] for w in left).strip(), heading))
        elif left and not right:
            heading = " ".join(w[4] for w in left).strip()
    return rows


def product_page_codes(words):
    t = " ".join(w[4] for w in words)
    return re.findall(r"Article Code:\s*(\d{7})", t), t


def assemble(pages):
    """pages: list of word lists -> (rows, held) with rows (page, code, product, heading)"""
    rows, other = [], []
    for i, ws in enumerate(pages):
        if is_price_page(ws):
            rows += [(i + 1,) + r for r in read_price_page(ws)]
        else:
            other.append((i + 1,) + product_page_codes(ws))
    held, keep = [], []
    texts = {}
    for pg, code, prod, head in rows:
        texts.setdefault(code, set()).add(prod)
    tokens = {}
    for pg, code, prod, head in rows:
        tok = prod.split()[1] if prod.startswith("SANYMO ") and len(prod.split()) > 1 else None
        if tok and re.search(r"\d", tok):
            tokens.setdefault(tok, []).append(code)
    conflict = {}
    for pg, codes, text in other:
        named = [t for t in tokens if re.search(r"(?<![\w-])" + re.escape(t) + r"(?![\w-])", text)]
        if len(named) == 1 and len(set(codes)) == 1:
            for c in tokens[named[0]]:
                if c != codes[0]:
                    conflict[c] = f"price list {c} vs catalogue page {pg} 'Article Code: {codes[0]}' for {named[0]}"
    for pg, code, prod, head in rows:
        if len(texts[code]) > 1:
            held.append({"page": pg, "number": code, "reason": "code printed with two product texts", "text": prod})
        elif code in conflict:
            held.append({"page": pg, "number": code, "reason": conflict[code], "text": prod})
        else:
            keep.append((pg, code, prod, head))
    return keep, held


def pass_a(pdf):
    import fitz
    d = fitz.open(pdf)
    return [[tuple(w[:5]) for w in p.get_text("words")] for p in d]


def pass_b(pdf):
    import pdfplumber
    with pdfplumber.open(pdf) as d:
        return [[(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words()] for p in d.pages]


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, ha = assemble(pass_a(pdf))
    b, hb = assemble(pass_b(pdf))
    sb = set(b)
    agree = [r for r in a if r in sb]
    held = ha + [{"page": r[0], "number": r[1], "reason": "passes disagree (pass A only)", "text": r[2]} for r in a if r not in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "text": r[2]} for r in b if r not in set(a)]
    heads = []
    for r in agree:
        if r[3] not in heads:
            heads.append(r[3])
    sections = {str(i + 1): "SANYMO price list 2024/25 - " + h for i, h in enumerate(heads)}
    lines = [f"{pg}|{n + 1}|{code}|{prod.replace('|', '/')[:200]}|{heads.index(head) + 1}"
             for n, (pg, code, prod, head) in enumerate(agree)]
    out = {"doc": sha, "pages": len(pass_a(pdf)), "pass_a": len(a) + len(ha), "pass_b": len(b) + len(hb),
           "agree": len(agree), "sections": sections, "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "a": out["pass_a"], "b": out["pass_b"], "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

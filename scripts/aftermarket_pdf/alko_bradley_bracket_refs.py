"""AL-KO "Bradley and Dixon-Bate" towing hitches catalogue chapter (2018, printed pp 386-412): AL-KO 9-digit part numbers
printed with the former Bradley Doublelock number in brackets ("185007815 (Bradley V352L)", "Part no.: 185013515  (Bradley Kit171)").

Each pair is a renumbering of the same product (AL-KO took over the Bradley range; the chapter sells it under AL-KO part numbers).
The description is the text printed with the pair in the same block (below the pair in the tables, above it on the accessories
page). Some description lines are set in a font whose glyphs sit in the private-use area with a shifted map; `decode_pua` restores
them (A-Z = code-4, a-z = code+8, digits and ( ) - . , = code+2; word spaces are not encoded) and the result must be checked on the
page image.

Pass A: pymupdf text blocks. Pass B: pdfplumber extract_text per page. A pair is kept when both passes find (page, AL-KO, Bradley).
A Bradley number paired with two different AL-KO numbers, or an AL-KO number paired with two Bradley numbers, is held.

usage: python -I alko_bradley_bracket_refs.py <pdf> [first_printed_page]
"""
from __future__ import annotations

import json
import re
import sys

PAIR = re.compile(r"(?:Part no\.:?\s*)?(\d{9})\s+\(Bradley\s+([A-Za-z0-9/-]+)\)")


def decode_pua(s: str) -> str:
    out = []
    for ch in s:
        c = ord(ch)
        if 0xF000 <= c <= 0xF0FF:
            c -= 0xF000
            if 0x3D <= c <= 0x56:
                c += 4
            elif 0x59 <= c <= 0x72:
                c += 8
            else:
                c += 2
        out.append(chr(c))
    return "".join(out)


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", decode_pua(s)).strip()


def pass_a(path: str) -> list[dict]:
    import pymupdf

    rows = []
    for i, page in enumerate(pymupdf.open(path)):
        for b in page.get_text("blocks"):
            text = b[4]
            for m in PAIR.finditer(text):
                before, after = text[: m.start()], text[m.end():]
                # tables: description follows the pair, up to the next pair; accessories page: description precedes "Part no.:"
                nxt = PAIR.search(after)
                desc = after[: nxt.start()] if nxt else after
                if not _clean(desc) and m.group(0).startswith("Part no"):
                    desc = before
                if _clean(desc).startswith("Part no"):
                    desc = before
                rows.append({"page": i + 1, "alko": m[1], "bradley": m[2], "description": _clean(desc),
                             "pua_decoded": any(0xF000 <= ord(c) <= 0xF0FF for c in desc), "x": round(b[0]), "y": round(b[1])})
    return rows


def pass_b(path: str) -> list[tuple]:
    import pdfplumber

    out = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            out += [(i + 1, m[1], m[2]) for m in PAIR.finditer(text)]
    return out


def read(path: str, first_printed: int | None = None) -> dict:
    a, b = pass_a(path), pass_b(path)
    kb = set(b)
    agreed = [r for r in a if (r["page"], r["alko"], r["bradley"]) in kb]
    only_a = [r for r in a if (r["page"], r["alko"], r["bradley"]) not in kb]
    ka = {(r["page"], r["alko"], r["bradley"]) for r in a}
    only_b = [k for k in kb if k not in ka]
    by_brad, by_alko = {}, {}
    for r in agreed:
        by_brad.setdefault(r["bradley"].upper(), set()).add(r["alko"])
        by_alko.setdefault(r["alko"], set()).add(r["bradley"].upper())
    for r in agreed:
        if first_printed:
            r["printed_page"] = first_printed + r["page"] - 1
        if len(by_brad[r["bradley"].upper()]) > 1 or len(by_alko[r["alko"]]) > 1:
            r["hold"] = "number paired differently elsewhere in the chapter"
    pairs = {}
    for r in agreed:
        pairs.setdefault((r["alko"], r["bradley"]), []).append(r)
    return {"pass_a": len(a), "pass_b": len(b), "agreed_rows": len(agreed), "distinct_pairs": len(pairs),
            "only_a": only_a, "only_b": only_b, "rows": agreed}


if __name__ == "__main__":
    fp = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps(read(sys.argv[1], fp), ensure_ascii=False, indent=1))

"""RWA / Raiffeisen Lagerhaus flyers: "passend zu <MAKER>, <size>, passend zu <type>, Vergleichsnummer(n): <MAKER> <number>
Art. Nr. <8-digit Lagerhaus no.> <price>*" rows (Verschleissteile und Zubehoer, Ausgabe Maerz 2017, page 1).

Each row is a retailer comparison: the Lagerhaus Art. Nr. is the retailer's own ordering number (never a part, never the
replacing side of a link); the Vergleichsnummer is the vehicle-component maker's number, printed with a size and the
maker's own type it fits. Output keeps both as printed, plus the product heading the row sits under.

Pass A: pymupdf text in reading order. Pass B: pdfplumber word boxes split into the page's two columns (x < 300 / x >= 300),
sorted by baseline then x, headings = DIN-Black words of 8.5-11 pt. A row is kept when both passes give the same heading,
maker, number, fit text and Art. Nr.; others are reported as held.

usage: python -I rwa_vergleich_rows.py <pdf> [page ...]      (pages 1-based, default all)
"""
from __future__ import annotations

import json
import re
import sys

ROW = re.compile(
    r"passend zu (?P<fit_maker>[A-Z][A-Z-]+),\s*(?P<attrs>.*?),?\s*passend zu\s*(?P<fit>.*?),\s*"
    r"Vergleichsnummer\(n\):\s*(?P<maker>[A-Z][A-Z-]+)\s+(?P<number>[0-9A-Z][0-9A-Z./-]*)\s+"
    r"Art\.\s*Nr\.\s*(?P<art>\d{8})\s+(?P<price>\d+,\d{2})\*?",  # the "*" is a 3.5 pt superscript that pass B drops
    re.S,
)
HEADINGS = ("Auflaufdämpfer", "Bremsbackensatz", "Bremstrommel")


def _norm(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(\d)- (\d)", r"\1-\2", s)  # "S 2005-\n7 RASK" / "20-\n2425/1": hyphen kept, line break dropped
    return s


def _rows(text: str, page: int, pass_name: str) -> list[dict]:
    out = []
    for m in ROW.finditer(text):
        before = text[: m.start()]
        heads = [(before.rfind(h), h) for h in HEADINGS if before.rfind(h) >= 0]
        out.append({
            "page": page,
            "heading": max(heads)[1] if heads else None,
            "fit_maker": m["fit_maker"],
            "attrs": _norm(m["attrs"]),
            "fit": _norm(m["fit"]),
            "maker": m["maker"],
            "number": m["number"],
            "retailer_art_nr": m["art"],
            "price_eur": m["price"],
            "row_text": _norm(m.group(0)),
            "pass": pass_name,
        })
    return out


def pass_a(path: str, pages: list[int]) -> list[dict]:
    import pymupdf

    doc = pymupdf.open(path)
    rows = []
    for p in pages:
        rows += _rows(doc[p - 1].get_text(), p, "A")
    return rows


def pass_b(path: str, pages: list[int]) -> list[dict]:
    import pdfplumber

    rows = []
    with pdfplumber.open(path) as pdf:
        for p in pages:
            page = pdf.pages[p - 1]
            words = page.extract_words(extra_attrs=["size", "fontname"], keep_blank_chars=False)
            for left in (True, False):
                # price badges ("ab 39 90 *", 19-34 pt digits, a 6 pt "ab", an 8.4 pt "*") sit inside the columns
                col = [w for w in words if (w["x0"] < 300) == left and 5.5 <= w["size"] <= 12
                       and w["text"] not in ("ab", "*", "je")]
                col.sort(key=lambda w: (round(w["bottom"]), w["x0"]))
                lines, cur, base = [], [], None
                for w in col:
                    if base is not None and abs(w["bottom"] - base) > 2.5:
                        lines.append(cur)
                        cur = []
                    cur.append(w)
                    base = w["bottom"]
                if cur:
                    lines.append(cur)
                text = "\n".join(" ".join(w["text"] for w in sorted(ln, key=lambda w: w["x0"])) for ln in lines)
                rows += _rows(text, p, "B")
    return rows


KEY = ("page", "heading", "fit_maker", "attrs", "fit", "maker", "number", "retailer_art_nr")


def read(path: str, pages: list[int] | None = None) -> dict:
    import pymupdf

    if not pages:
        pages = list(range(1, pymupdf.open(path).page_count + 1))
    a, b = pass_a(path, pages), pass_b(path, pages)
    ka = {tuple(r[k] for k in KEY): r for r in a}
    kb = {tuple(r[k] for k in KEY) for r in b}
    agreed = [r for k, r in ka.items() if k in kb]
    held = [dict(r, hold="passes disagree") for k, r in ka.items() if k not in kb]
    held += [dict(zip(KEY, k), hold="pass B only") for k in kb if k not in ka]
    for r in agreed:
        r.pop("pass", None)
        if r["fit_maker"] != r["maker"]:
            r["hold"] = "fit maker and comparison maker differ"
    return {"pages": pages, "pass_a": len(a), "pass_b": len(b), "agreed": [r for r in agreed if "hold" not in r],
            "held": held + [r for r in agreed if "hold" in r]}


if __name__ == "__main__":
    pdf = sys.argv[1]
    pg = [int(x) for x in sys.argv[2:]]
    print(json.dumps(read(pdf, pg or None), ensure_ascii=False, indent=1))

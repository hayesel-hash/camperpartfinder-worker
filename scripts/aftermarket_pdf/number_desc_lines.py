"""Part-number lines with the description printed beside / below them (two independent passes).

Fits single pages and short brochures that print "<number>  <description>" rows, e.g. the Dometic
"Mobile Living Made Easy" catalogue page 131 (Atwood water heater parts, 5-digit numbers) and HELLA
leaflets / catalogues ("2VP 343 520-017" then "for vertical flush-fitting, left, ...").

Pass A: pymupdf text lines in reading order; a line that is exactly a number starts a row and the
        following non-number lines (up to `--max-desc` lines, stopping at a blank-ish or heading line)
        form the description.
Pass B: pdfplumber words grouped into lines by `top`; the number is rebuilt from the leading words of a
        line, the description is the rest of that line (or, when nothing else is on the line, the next
        line's words).
A row is `agree` when both passes find the same number on the same page and pass B's description is a
prefix of pass A's (whitespace and case ignored).

Numbers are stored without printed spaces (Alde / AL-KO precedent); the printed form is kept in
`printed`. usage:
  python -I number_desc_lines.py <pdf> --pattern hella|atwood5 [--pages 3,4]
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import pdfplumber
import pymupdf

LIG = {"\ufb01": "fi", "\ufb02": "fl", "\ufb00": "ff", "\ufb03": "ffi", "\ufb04": "ffl"}

PATTERNS = {
    # HELLA: 1-digit + 2 letters, then "NNN NNN-NNN" (2VP 343 520-017, 8GA 002 073-121, 1AL 012 758-001)
    "hella": re.compile(r"^(\d[A-Z]{2}) ?(\d{3}) ?(\d{3})-(\d{3})$"),
    # Atwood 5-digit service numbers
    "atwood5": re.compile(r"^(\d{5})$"),
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace(" ", " ")).strip()


def squash(s: str) -> str:
    for k, v in LIG.items():
        s = s.replace(k, v)
    return re.sub(r"[\s\u00ad]+", "", s).lower()


def store_form(printed: str) -> str:
    return printed.replace(" ", "")


def pass_a(pdf: str, pat: re.Pattern, pages: set[int] | None, max_desc: int = 3) -> list[dict]:
    rows = []
    doc = pymupdf.open(pdf)
    for pno, page in enumerate(doc, start=1):
        if pages and pno not in pages:
            continue
        lines = [norm(l) for l in page.get_text().splitlines()]
        lines = [l for l in lines if l]
        i = 0
        while i < len(lines):
            if pat.match(lines[i]):
                printed = lines[i]
                desc = []
                j = i + 1
                while j < len(lines) and len(desc) < max_desc and not pat.match(lines[j]):
                    desc.append(lines[j])
                    # a description line ending in "," or a lower-case continuation goes on
                    if not lines[j].endswith(","):
                        break
                    j += 1
                rows.append({"page": pno, "printed": printed, "number": store_form(printed),
                             "description": " ".join(desc)})
                i = j if j > i else i + 1
                continue
            i += 1
    return rows




def _segments_b(page, gap: float = 18.0) -> list[list[dict]]:
    """pdfplumber words -> line segments (same top, split where the horizontal gap exceeds `gap`)."""
    words = page.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
    words.sort(key=lambda w: (round(w["top"]), w["x0"]))
    lines: list[list[dict]] = []
    for w in words:
        if lines and abs(lines[-1][0]["top"] - w["top"]) < 2.5:
            lines[-1].append(w)
        else:
            lines.append([w])
    segs = []
    for l in lines:
        l.sort(key=lambda w: w["x0"])
        cur = [l[0]]
        for w in l[1:]:
            if w["x0"] - cur[-1]["x1"] > gap:
                segs.append(cur)
                cur = [w]
            else:
                cur.append(w)
        segs.append(cur)
    return segs


def pass_b(pdf: str, pat: re.Pattern, pages: set[int] | None) -> list[dict]:
    """Number = leading words of a segment; description = the words of the segments that start right of
    the number (within 30 pt) and lie within 16 pt above / below it, read top to bottom."""
    rows = []
    with pdfplumber.open(pdf) as doc:
        for pno, page in enumerate(doc.pages, start=1):
            if pages and pno not in pages:
                continue
            segs = _segments_b(page)
            for seg in segs:
                texts = [w["text"] for w in seg]
                for k in range(min(4, len(texts)), 0, -1):
                    cand = " ".join(texts[:k])
                    if not pat.match(cand):
                        continue
                    top, bot, x1 = seg[0]["top"], seg[0]["bottom"], seg[k - 1]["x1"]
                    desc = [w["text"] for w in seg[k:]]
                    if desc:
                        # a first description line printed just above the number's baseline, same left edge
                        dx = seg[k]["x0"]
                        above = [s for s in segs if abs(s[0]["x0"] - dx) < 3 and top - 14 <= s[0]["top"] < top - 1]
                        if above:
                            desc = [w["text"] for w in above[-1]] + desc
                    else:
                        def isnum(s):
                            return any(pat.match(" ".join(t["text"] for t in s[:m])) for m in range(1, 5))
                        right = [s for s in segs if s is not seg and 0 <= s[0]["x0"] - x1 <= 60 and not isnum(s)]
                        near = [s for s in right if abs(s[0]["top"] - top) < 3]
                        if not near:
                            near = [s for s in right if top - 16 <= s[0]["top"] <= bot + 16]
                        near.sort(key=lambda s: s[0]["top"])
                        desc = [w["text"] for s in near for w in s]
                    rows.append({"page": pno, "printed": cand, "number": store_form(cand),
                                 "description": " ".join(desc)})
                    break
    return rows


def compare(a: list[dict], b: list[dict]) -> dict:
    out = {"agree": [], "a_only": [], "b_only": [], "desc_differ": []}
    bkey: dict[tuple, list[dict]] = {}
    for r in b:
        bkey.setdefault((r["page"], r["number"]), []).append(r)
    used = set()
    for r in a:
        k = (r["page"], r["number"])
        cands = bkey.get(k, [])
        hit = None
        for ci, c in enumerate(cands):
            if (k, ci) in used:
                continue
            sa, sb = squash(r["description"]), squash(c["description"])
            if sa and sb and (sa.startswith(sb) or sb.startswith(sa)):
                hit = ci
                break
        if hit is not None:
            used.add((k, hit))
            out["agree"].append(r)
        elif cands:
            out["desc_differ"].append({"a": r, "b": cands})
        else:
            out["a_only"].append(r)
    for k, cands in bkey.items():
        for ci, c in enumerate(cands):
            if (k, ci) not in used and not any(
                d["a"]["page"] == k[0] and d["a"]["number"] == k[1] for d in out["desc_differ"]
            ):
                out["b_only"].append(c)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pattern", choices=sorted(PATTERNS), required=True)
    ap.add_argument("--pages", default="")
    ap.add_argument("--max-desc", type=int, default=3)
    args = ap.parse_args(argv)
    pages = {int(p) for p in args.pages.split(",") if p} or None
    pat = PATTERNS[args.pattern]
    a = pass_a(args.pdf, pat, pages, args.max_desc)
    b = pass_b(args.pdf, pat, pages)
    res = compare(a, b)
    json.dump({k: v for k, v in res.items()}, sys.stdout, indent=1, ensure_ascii=False)
    print(f"\n# A={len(a)} B={len(b)} agree={len(res['agree'])} a_only={len(res['a_only'])} "
          f"b_only={len(res['b_only'])} desc_differ={len(res['desc_differ'])}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())


def render_check(pdf: str, rows: list[dict], dpi: int = 400) -> list[dict]:
    """Check C: re-read each row's printed number by tesseract from a crop of the page render (number located
    with pymupdf `search_for`). Sets row["ocr"] and row["ocr_ok"]; returns the rows that did not match."""
    import io
    import os

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tess_cli
    from PIL import Image

    tess = tess_cli.load()
    doc = pymupdf.open(pdf)
    bad = []
    for r in rows:
        page = doc[r["page"] - 1]
        hits = page.search_for(r["printed"])
        if not hits:
            r["ocr"], r["ocr_ok"] = "", False
            bad.append(r)
            continue
        oks = []
        for rect in hits:
            clip = pymupdf.Rect(rect.x0 - 2, rect.y0 - 2, rect.x1 + 2, rect.y1 + 2)
            pix = page.get_pixmap(dpi=dpi, clip=clip)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            got = tess.image_to_string(
                img, config="--psm 7 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-").strip()
            oks.append(got)
        r["ocr"] = oks
        r["ocr_ok"] = any(squash(g) == squash(r["printed"]) for g in oks)
        if not r["ocr_ok"]:
            bad.append(r)
    return bad

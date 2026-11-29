"""Scanned Dometic (LaGrange) refrigerator parts lists with no text layer (e.g. RM2410 106847, form 3107294.005).

Layout of each parts page (typeset, scanned at 300 dpi into one grey image per page):
    REFRIGERATOR MODEL RM2410 SERIES
    [Prod. # box: A = 921930801 921931101 / B = 921930901 921931201]     <SECTION HEADING>
    Index #  Part No.     [A  B]   Description
    70       2007648005    A  B    Retainer
             2930715061            Holder, bottle          (second number for the index above)
A "-" in the A or B column means the part is not used on that product group.

Two OCR passes over the page image (tesseract 5):
  pass A  the embedded image as scanned, page segmentation mode 6 (one uniform block)
  pass B  the image upscaled 1.5x and thresholded, page segmentation mode 4 (variable-size column)
Only rows on which both passes give the same index, part number, A/B cells and description are returned.
Every 10-digit number either pass reads on a page and that is not in an agreed row is reported as `unread`.
The OCR passes are not independent of each other in the way two text-layer readers are, so every agreed row must
also be checked against the rendered page image before loading (the intake records that check in the drop's
`verification`).

usage: python3 -I dometic_ocr_parts_list.py <pdf> <out.json>
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys

import pymupdf
from PIL import Image

ROW = re.compile(r"^[^\w]*(?:(\d{1,3})[.,]?\s+)?(\d{10})\s+(?:([AB]|[-–—~_])\s+)?(?:([AB]|[-–—~_])\s+)?(.+?)$")
TEN = re.compile(r"(?<!\d)\d{10}(?!\d)")
LEGEND = re.compile(r"^\W*(?:([AB])\s*=\s*)?(\d{9})\s+(\d{9})\W*$")
HEAD_SKIP = ("REFRIGERATOR MODEL", "PROD", "INDEX", "PART NO", "DESCRIPTION")


def _ocr(img: Image.Image, psm: int) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm)], input=buf.getvalue(),
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")


def _clean_desc(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("’", "'")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\.(?:\s*\.){2,}", "...", s)    # printed ellipsis ". . ." (OCR: ".. .", ". . .")
    if not s.endswith(('..."', "...")):
        s = re.sub(r"[\s~_\-.:;|,'`]+$", "", s)     # scan specks at the line end
    return s


def _is_dash(c: str | None) -> bool:
    return c is not None and c not in ("A", "B")


def parse(text: str) -> tuple[list[tuple], str | None, dict]:
    rows, legend, bare, heading, last_idx = [], {}, [], None, None
    for line in text.splitlines():
        m = LEGEND.match(line)
        if m:
            # labelled "A = n n" / "B = n n"; a pass may drop the labels: then only two unlabelled lines count (A, B)
            if m.group(1):
                legend[m.group(1)] = (m.group(2), m.group(3))
            else:
                bare.append((m.group(2), m.group(3)))
            continue
        m = ROW.match(line)
        if m:
            idx, num, c1, c2, desc = m.groups()
            if idx:
                last_idx = idx
            elif last_idx is None:
                continue
            # a lone A/B/- cell: on two-column pages a single cell is ambiguous -> keep as printed
            cells = (c1, c2)
            if c1 is not None and c2 is None and desc[:2] in ("A ", "B ", "- ", "_ "):
                cells = (c1, desc[0]); desc = desc[2:]
            rows.append((idx or last_idx, num, "" if cells[0] is None else ("-" if _is_dash(cells[0]) else cells[0]),
                         "" if cells[1] is None else ("-" if _is_dash(cells[1]) else cells[1]), _clean_desc(desc)))
            continue
        t = re.sub(r"\s+", " ", line).strip()
        h = re.search(r"[A-Z]{3,}(?:[ ,&/]+[A-Z]{2,})+", t)
        if heading is None and h and len(re.findall(r"[A-Z]{3,}", h.group(0))) >= 2 \
                and not any(k in t.upper() for k in HEAD_SKIP):
            heading = h.group(0)
    if not legend and len(bare) == 2:
        legend = {"A": bare[0], "B": bare[1]}
    return rows, heading, legend


def page_image(doc: pymupdf.Document, page: pymupdf.Page) -> Image.Image | None:
    if page.get_text().strip():
        return None
    imgs = page.get_images()
    if len(imgs) != 1:
        return None
    pix = pymupdf.Pixmap(doc, imgs[0][0])
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")


def read(pdf: str) -> dict:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    doc = pymupdf.open(pdf)
    out_rows, sections, diffs, unread, page_legends, candidates = [], {}, [], [], {}, []
    for i, page in enumerate(doc):
        img = page_image(doc, page)
        if img is None:
            continue
        ta = _ocr(img, 6)
        big = img.resize((img.width * 3 // 2, img.height * 3 // 2), Image.LANCZOS).point(lambda v: 255 if v > 150 else 0)
        tb = _ocr(big, 4)
        ra, ha, la = parse(ta)
        rb, hb, lb = parse(tb)
        if not ra and not rb:
            continue
        page_legends[i + 1] = (la, lb)
        good = [r for r in ra if r in rb]
        if ra != rb:
            diffs.append({"page": i + 1, "only_a": [r for r in ra if r not in rb], "only_b": [r for r in rb if r not in ra]})
        heading = ha if ha == hb else None
        code = str(len(sections) + 1)
        sections[code] = heading or f"pdf page {i + 1}"
        for r in good:
            out_rows.append((i + 1, code) + r)
        # rows only pass A read in full whose part number pass B also read on the page: candidates for the
        # page-image check (description from pass A); never loaded without that check
        for r in ra:
            if r not in good and r[1] in tb and r[1] not in {g[1] for g in good}:
                candidates.append((i + 1, code) + r)
        known = {r[1] for r in good}
        for n in sorted(set(TEN.findall(ta)) | set(TEN.findall(tb))):
            if n not in known:
                unread.append({"page": i + 1, "number": n})
    # A/B applicability: the Prod. # legend is printed on every parts page.  A complete legend read identically by
    # both passes on a page is that page's legend; when all such pages give the same legend it is the document's,
    # and it applies to every page whose partial readings (either pass) do not contradict it.
    agreed = {pg: la for pg, (la, lb) in page_legends.items() if len(la) == 2 and la == lb}
    doc_legend = next(iter(agreed.values())) if agreed and len({json.dumps(v, sort_keys=True) for v in agreed.values()}) == 1 else None
    legends = {}
    for pg, (la, lb) in page_legends.items():
        if pg in agreed:
            legends[pg] = agreed[pg]
        elif doc_legend and all(doc_legend.get(k) == v for x in (la, lb) for k, v in x.items()):
            legends[pg] = doc_legend
    lines, seen, dup, n_on_page = [], set(), [], {}
    for n, (pg, code, idx, num, a, b, desc) in enumerate(out_rows, 1):
        lg = legends.get(pg)
        note = ""
        if (a, b) == ("-", "B") and lg and "B" in lg:
            note = f" (prod. no. {lg['B'][0]}, {lg['B'][1]} only)"
        elif (a, b) == ("A", "-") and lg and "A" in lg:
            note = f" (prod. no. {lg['A'][0]}, {lg['A'][1]} only)"
        elif (a, b) not in (("", ""), ("A", "B")):
            unread.append({"page": pg, "number": num, "why": f"A/B cells {a!r} {b!r} without a legend"})
            continue
        if num in seen:
            dup.append({"page": pg, "number": num, "description": desc + note})
            continue
        seen.add(num)
        # the drop's row key is (page, n): n must be unique on the page, and an index can carry two numbers
        # (e.g. "6  2930715053 / 2930715061 Holder, bottle"), so n is the row's position on the page
        n_on_page[pg] = n_on_page.get(pg, 0) + 1
        lines.append(f"{pg}|{n_on_page[pg]}|{num}|{(desc + note).replace('|', '/')}|{code}")
    cand_lines = [f"{pg}|{idx}|{num}|{desc.replace('|', '/')}|{code}|{a}|{b}"
                  for pg, code, idx, num, a, b, desc in candidates if num not in seen]
    return {"doc": sha, "pages": doc.page_count, "agree": not diffs and bool(lines), "diffs": diffs,
            "numbers": len(seen), "repeated": dup, "unread": unread, "legends": legends, "sections": sections,
            "rows": "\n".join(lines), "candidates": cand_lines}


def main(pdf: str, outp: str) -> None:
    r = read(pdf)
    json.dump(r, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": r["doc"][:16], "agree": r["agree"], "numbers": r["numbers"], "sections": r["sections"],
                      "diffs": r["diffs"], "unread": r["unread"], "repeated": r["repeated"],
                      "candidates": r["candidates"]}, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

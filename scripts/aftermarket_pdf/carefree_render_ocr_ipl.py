"""Carefree of Colorado illustrated parts lists printed with "Microsoft: Print To PDF" (no text layer: every glyph is a
vector outline, e.g. the 2025 Apex, Fiesta, Mirage, Travel'R and Vacation'R lists): the pages are rendered and read
by OCR with word boxes.

Layout of a parts table:
    Item | Part Number | Description [right-aligned qualifier: "10' Room", "pkg of 4", "qty: 3"] | Notes
    5      R062837-010   Front Panel                10' Room    2
           R062837-012   Front Panel                12' Room    2     (no item: same item as the row above)
    2      Superseded    End cap, LH                                  (no number: not a row)
Column boundaries are the table's vertical rules (vector drawings of the page) between the header words; the table
ends at the first horizontal rule under the header or at the "Notes:" line.

Two OCR passes (tesseract 5, TSV word boxes):
  pass A  page rendered at 300 dpi, grey, page segmentation mode 6
  pass B  page rendered at 400 dpi, thresholded, page segmentation mode 6
OCR reads the letter O for zero in Carefree numbers ("ROO1800" for R001800), so each Part Number cell is also read
on its own (psm 7) with a character whitelist without the letter O (Carefree numbers in the database: 0 of 516
contain a letter O).  A number is kept only when both whitelisted reads agree and at least one pass's full-page read
of the cell equals that number once O is read as 0 (so O/0 is the only difference ever accepted).  The description must be
the same in both passes; rows whose numbers agree but whose descriptions differ are listed as `candidates` (load
only after the page-image check, with the description the image shows).  Numbers holding a colour / length placeholder (XXX, xxx, -xx), "NLA" and "Superseded" are
not rows.  OCR passes are not independent like two text-layer readers: every kept row must also be checked against
the rendered page image before loading.

usage: python3 -I carefree_render_ocr_ipl.py <pdf> <out.json>
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys

import pymupdf
from PIL import Image

NUM = re.compile(r"^[A-Z0-9][A-Z0-9-]{3,}$")
WL = "ABCDEFGHIJKLMNPQRSTUVWXYZ0123456789-"


def _render(page: pymupdf.Page, dpi: int, thresh: int | None) -> Image.Image:
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    return img.point(lambda v: 255 if v > thresh else 0) if thresh else img


def _tess(img: Image.Image, args: list[str]) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return subprocess.run(["tesseract", "stdin", "stdout"] + args, input=buf.getvalue(),
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")


def _tsv(img: Image.Image, psm: int) -> list[dict]:
    words = []
    for r in csv.DictReader(io.StringIO(_tess(img, ["--psm", str(psm), "tsv"])), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        t = r.get("text", "").strip().strip("|_[]").strip()     # the table's vertical rules read as "|"
        if r.get("level") == "5" and t:
            x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
            words.append({"t": t, "x0": x, "x1": x + w, "y0": y, "y1": y + h})
    return words


def _lines(words: list[dict]) -> list[list[dict]]:
    """Cluster words into lines by vertical centre (table rows are separate print lines)."""
    lines: list[list[dict]] = []
    for w in sorted(words, key=lambda w: (w["y0"] + w["y1"]) / 2):
        c = (w["y0"] + w["y1"]) / 2
        if lines:
            last = lines[-1]
            lc = sum((v["y0"] + v["y1"]) / 2 for v in last) / len(last)
            lh = max(v["y1"] - v["y0"] for v in last)
            if abs(c - lc) < 0.45 * max(lh, w["y1"] - w["y0"]):
                last.append(w)
                continue
        lines.append([w])
    return [sorted(l, key=lambda w: w["x0"]) for l in lines]


def _clean(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'").replace("|", "/")
    return re.sub(r"\s+", " ", s).strip()


def _join(ws: list[dict], gap: float) -> str:
    """Words of one cell; a wide gap (a right-aligned qualifier) becomes '; '."""
    out, prev = "", None
    for w in ws:
        if prev is not None:
            out += "; " if w["x0"] - prev > gap else " "
        out += w["t"]
        prev = w["x1"]
    return _clean(out)


def _rules(page: pymupdf.Page) -> tuple[list[tuple[float, float, float]], list[tuple[float, float, float]]]:
    """Vertical (x, y0, y1) and horizontal (y, x0, x1) rules of the page in points.  Print To PDF draws a table rule
    as one thin filled shape per row (a 0.72 pt rectangle, or a closed path of line segments); glyph stems are thin
    shapes too, but shorter than a row: only vertical pieces at least 10 pt long are taken, and a rule must be drawn
    at the same x over several rows (see read_page)."""
    vs, hs = [], []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.x - b.x) < 0.5 and abs(a.y - b.y) >= 10:
                    vs.append((a.x, min(a.y, b.y), max(a.y, b.y)))
                elif abs(a.y - b.y) < 0.8 and abs(a.x - b.x) > 30:
                    hs.append((a.y, min(a.x, b.x), max(a.x, b.x)))
            elif it[0] == "re":
                r = it[1]
                if r.width < 1.0 and r.height >= 10:
                    vs.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
                if r.height < 2.5 and r.width > 30:
                    hs.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
    return vs, hs


def read_page(page: pymupdf.Page, dpi: int, thresh: int | None, psm: int) -> dict | None:
    img = _render(page, dpi, thresh)
    s = dpi / 72.0
    lines = _lines(_tsv(img, psm))
    hi = None
    for i, l in enumerate(lines):       # the bold italic header words "Part Number" / "Description" are often lost
        ts = [w["t"].strip(".:").lower() for w in l]
        if ts and ts[0] == "item" and ("notes" in ts or "part" in ts or "partnumber" in ts):
            hi = i
            break
    if hi is None:
        return None
    hdr = lines[hi]
    item = hdr[0]
    notes = next((w for w in hdr if w["t"].strip(".:").lower() == "notes"), None)
    hy0, hy1 = min(w["y0"] for w in hdr) / s, max(w["y1"] for w in hdr) / s
    vs, hs = _rules(page)
    cover: dict[float, float] = {}
    for x, y0, y1 in vs:
        if y1 > hy0 - 2:
            k = round(x * 2) / 2
            cover[k] = cover.get(k, 0.0) + (y1 - y0)
    xs: list[float] = []
    for x in sorted(x for x, c in cover.items() if c >= 30):     # the two edges of one drawn rule are one rule
        if xs and x - xs[-1] <= 1.2:
            continue
        xs.append(x)
    b1 = next((x for x in xs if x > item["x1"] / s), None)
    b2 = next((x for x in xs if b1 is not None and x > b1 + 20), None)
    right = [x for x in xs if b2 is not None and x > b2 + 60]
    if notes:
        b3 = max([x for x in right if x < notes["x0"] / s] or [None])  # type: ignore
    else:                               # header word lost: the last rule, or the one before a right-hand border
        b3 = (right[-2] if right[-1] - right[-2] < 70 else right[-1]) if len(right) >= 2 else (right[0] if right else None)
    if b1 is None or b2 is None:
        return {"rows": [], "unread": [f"no column rules found (b1={b1}, b2={b2})"], "heading": None}
    b3 = b3 if b3 is not None else page.rect.width
    bottom = min([y for y, x0, x1 in hs if y > hy1 + 6 and x0 <= b2 and x1 >= b2] + [page.rect.height])
    heading = _clean(" ".join(w["t"] for l in lines[:hi] for w in l if w["y1"] / s < hy0))[:160] or None
    rows, unread, cur_item = [], [], None
    for l in lines[hi + 1:]:
        cy = (sum(w["y0"] + w["y1"] for w in l) / 2 / len(l)) / s
        if cy > bottom or (l[0]["t"].lower().startswith("notes") and l[0]["x1"] / s < b1 + 4):
            break
        it_w = [w for w in l if (w["x0"] + w["x1"]) / 2 / s < b1]
        nm_w = [w for w in l if b1 <= (w["x0"] + w["x1"]) / 2 / s < b2]
        de_w = [w for w in l if b2 <= (w["x0"] + w["x1"]) / 2 / s < b3]
        no_w = [w for w in l if (w["x0"] + w["x1"]) / 2 / s >= b3]
        if it_w:
            cur_item = "".join(w["t"] for w in it_w).strip(".,")
        raw = "".join(w["t"] for w in nm_w)
        h = max(w["y1"] - w["y0"] for w in l)
        d = _join(de_w, 2.5 * h)
        if not nm_w:
            if d:
                unread.append(f"no number: {d}")
            continue
        y0 = max(0, min(w["y0"] for w in l) - int(0.35 * h))
        y1 = max(w["y1"] for w in l) + int(0.35 * h)
        cell = img.crop((int((b1 + 1.5) * s), y0, int((b2 - 1.5) * s), y1))    # keep the rules out of the cell
        wl = _tess(cell, ["--psm", "7", "-c", f"tessedit_char_whitelist={WL}"]).strip().replace(" ", "").strip("-")  # a rule edge reads as "-"
        rows.append({"item": cur_item, "raw": raw, "wl": wl, "desc": d,
                     "notes": " ".join(w["t"] for w in no_w)})
    return {"rows": rows, "unread": unread, "heading": heading}


def _num_ok(n: str) -> str | None:
    if not NUM.match(n) or not re.search(r"\d", n):
        return "not a part number"
    if "XXX" in n or n.endswith("-XX"):
        return "colour / length placeholder"
    return None


def read(pdf: str) -> dict:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    doc = pymupdf.open(pdf)
    out, held, diffs, sections, unread, cands = [], [], [], {}, [], []
    for page in doc:
        if page.get_text().strip():
            unread.append({"page": page.number + 1, "text": "page has a text layer: not this reader"})
            continue
        a = read_page(page, 300, None, 6)
        b = read_page(page, 400, 160, 6)
        if not a or not b:
            continue
        pg = page.number + 1
        code = str(len(sections) + 1)
        sections[code] = f"pdf page {pg}" + (f": {a['heading']}" if a["heading"] and a["heading"] == b["heading"] else "")
        unread += [{"page": pg, "text": t} for t in sorted(set(a["unread"]) | set(b["unread"]))]
        if len(a["rows"]) != len(b["rows"]):
            diffs.append({"page": pg, "why": f"row count differs: {len(a['rows'])} / {len(b['rows'])}",
                          "a": [(r["wl"], r["desc"]) for r in a["rows"]], "b": [(r["wl"], r["desc"]) for r in b["rows"]]})
            continue
        for ra, rb in zip(a["rows"], b["rows"]):
            why = None
            if ra["wl"] != rb["wl"]:
                why = f"whitelisted number reads differ: {ra['wl']} / {rb['wl']}"
            elif ra["wl"] not in (ra["raw"].replace("O", "0"), rb["raw"].replace("O", "0")):
                why = f"neither full-page read is the number apart from O/0: {ra['raw']} / {rb['raw']} / {ra['wl']}"
            elif ra["desc"] != rb["desc"]:
                why = f"descriptions differ: {ra['desc']!r} / {rb['desc']!r}"
            elif ra["item"] != rb["item"]:
                why = f"items differ: {ra['item']} / {rb['item']}"
            else:
                why = _num_ok(ra["wl"]) if ra["raw"] not in ("NLA", "Superseded") else "no number printed"
            if why:
                if why.startswith("descriptions differ") and not _num_ok(ra["wl"]):
                    cands.append({"page": pg, "item": ra["item"], "number": ra["wl"], "a": ra["desc"], "b": rb["desc"]})
                elif why not in ("no number printed",):
                    held.append({"page": pg, "item": ra["item"], "a": ra, "b": rb, "why": why})
                continue
            out.append((pg, code, ra["item"], ra["wl"], ra["desc"], ra["notes"]))
    seen, lines, repeated, n_on_page = {}, [], [], {}
    for pg, code, item, num, desc, notes in out:
        if num in seen:
            repeated.append({"page": pg, "item": item, "number": num, "description": desc,
                             "same_description": seen[num] == desc})
            continue
        seen[num] = desc
        n_on_page[pg] = n_on_page.get(pg, 0) + 1
        lines.append(f"{pg}|{n_on_page[pg]}|{num}|{desc}|{code}")
    return {"doc": sha, "pages": doc.page_count, "agree": not diffs and bool(lines), "diffs": diffs,
            "numbers": len(seen), "repeated": repeated, "held": held, "candidates": cands, "sections": sections, "unread": unread,
            "items": [{"page": p, "item": i, "number": n, "notes": no} for p, c, i, n, d, no in out],
            "rows": "\n".join(lines)}


def main(pdf: str, outp: str) -> None:
    r = read(pdf)
    json.dump(r, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: r[k] for k in ("agree", "numbers", "sections", "diffs", "held", "candidates", "repeated")},
                     ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

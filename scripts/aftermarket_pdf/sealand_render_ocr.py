"""OCR reader for the sheets of the Dometic SeaLand "Sanitation Replacement Parts Guide" (2016 compilation, Drive splits
pp 001-033 ... pp 100-132) that have no text layer: the sheet text is drawn as vector outlines (thousands of drawing
paths, page text = only the "Page NN  1/25/2016" footer), so the pages render crisply and can be read by OCR.

The sheets are the same "PARTS LIST: <model>" layouts the text-layer reader dometic_sealand_parts_list.py handles
(ITEM | PART NUMBER & DESCRIPTION: "385344088  SEAT/COVER - WHITE"), so the same baseline rule (`rows_from`) is applied
to OCR word boxes converted to PDF points: a 9-digit number word, then the words to its right on the same baseline up
to the next 9-digit number or a gap over 60 pt.  "**INCLUDES ITEM 11." note lines carry no number and are never rows.

Three OCR passes (tesseract 5, TSV word boxes) over the rendered page (page rotation applied, so sheets stored upside
down read upright):
  pass A  300 dpi grey, page segmentation mode 6
  pass B  400 dpi thresholded, page segmentation mode 4
  pass C  400 dpi grey, page segmentation mode 6
Rows are compared with spaces removed (a leading "_" / "." OCR speck dropped).  A row (number + description) that at
least two passes give identically, with no pass giving that number a different description, is `agreed` (on the
first test page pass A misread 3 of 36 numbers, e.g. 386316906 for 385316906, and "/" as "I"; no misreading was shared
by two passes).  Rows whose number two passes read but whose descriptions disagree are `candidates` (load only with the
description the page image shows).  Numbers only one pass read are `one_pass`.  The two OCR passes are not independent like two text-layer
readers: every row must also be checked against the rendered page image before loading.

usage: python3 -I sealand_render_ocr.py <pdf> <out.json> [page ...]   (default: every page with no text layer and
       more than 1000 drawing paths)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

import pymupdf
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dometic_sealand_parts_list import rows_from  # noqa: E402

N9 = re.compile(r"^\d{9}$")


def _render(page: pymupdf.Page, dpi: int, thresh: int | None, turn: int = 0) -> Image.Image:
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")
    if turn:
        img = img.rotate(turn, expand=True, fillcolor=255)
    return img.point(lambda v: 255 if v > thresh else 0) if thresh else img


def _tsv_words(img: Image.Image, psm: int, dpi: int) -> list[tuple]:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    out = subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm), "tsv"], input=buf.getvalue(),
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    s = 72.0 / dpi
    words = []
    for r in csv.DictReader(io.StringIO(out), delimiter="\t", quoting=csv.QUOTE_NONE):
        t = (r.get("text") or "").strip().strip("|[]").strip()   # table rules read as "|"
        if r.get("level") == "5" and t:
            x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
            words.append((x * s, y * s, (x + w) * s, (y + h) * s, t))
    return words


def norm(t: str) -> str:
    t = t.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'").replace("—", "-").replace("–", "-")
    return " ".join(t.split())


def key(t: str) -> str:
    return "".join(norm(t).split()).lstrip("_.,")


def title_of(words: list[tuple]) -> str:
    ws = sorted(words, key=lambda w: (round((w[1] + w[3]) / 2), w[0]))
    for i, w in enumerate(ws):
        if w[4].upper().rstrip(":") == "LIST" or w[4].upper().startswith("LIST:"):
            y = (w[1] + w[3]) / 2
            line = [v for v in ws if abs((v[1] + v[3]) / 2 - y) < 8 and v[0] > w[0] + 1]
            return norm(" ".join(v[4] for v in sorted(line, key=lambda v: v[0]))).lstrip(":").strip()
    return ""


def orientation(page: pymupdf.Page) -> int:
    """Sheets printed turned on the page (every line bottom-to-top, e.g. guide p 19 "PARTS LIST: 310 TALL GRAVITY FLUSH
    TOILET"): the rendered image is turned (PIL angle -90 = clockwise) so the sheet reads upright.  The angle with
    the most 9-digit words in a quick 150 dpi read wins; 0 unless another angle reads at least 5 more."""
    best, cnt0 = 0, None
    counts = {}
    for turn in (0, -90, 90):
        ws = _tsv_words(_render(page, 150, None, turn), 6, 150)
        counts[turn] = sum(1 for w in ws if N9.match(w[4]))
    cnt0 = counts[0]
    alt = max((-90, 90), key=lambda t: counts[t])
    return alt if counts[alt] >= cnt0 + 5 else 0


def read_page(page: pymupdf.Page) -> dict:
    turn = orientation(page)
    passes = {"A": _tsv_words(_render(page, 300, None, turn), 6, 300),
              "B": _tsv_words(_render(page, 400, 170, turn), 4, 400),
              "C": _tsv_words(_render(page, 400, None, turn), 6, 400)}
    got: dict[str, dict[str, list[str]]] = {}
    for name, ws in passes.items():
        rows, _, _ = rows_from(ws)
        for n, t in rows:
            got.setdefault(n, {}).setdefault(name, []).append(norm(t).lstrip("_.,").strip())
    agreed, candidates, one_pass = [], [], []
    for n, per in sorted(got.items()):
        if len(per) < 2:
            one_pass.append({"number": n, **per})
            continue
        ks = {}
        for name, ts in per.items():
            for t in ts:
                ks.setdefault(key(t), []).append((name, t))
        best = max(ks.values(), key=len)
        if len({nm for nm, _ in best}) >= 2 and len(ks) == 1 and all(len(ts) == 1 for ts in per.values()):
            agreed.append((n, best[0][1]))
        elif len({nm for nm, _ in best}) >= 2 and all(len(ts) == 1 for ts in per.values()):
            # two passes agree, the third reads the description differently: listed with the majority wording
            agreed.append((n, best[0][1]))
        else:
            candidates.append({"number": n, **per})
    return {"turn": turn, "title": title_of(passes["A"]) or title_of(passes["C"]), "agreed": agreed, "candidates": candidates,
            "one_pass": one_pass,
            "numbers": {k: sorted({w[4] for w in ws if N9.match(w[4])}) for k, ws in passes.items()}}


def main(pdf: str, outp: str, pages: list[int]) -> None:
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf)
    if not pages:
        pages = [i + 1 for i, p in enumerate(d) if len(p.get_text().strip()) < 40 and len(p.get_drawings()) > 1000]
    out = {"doc": sha, "pages": {}}
    for pg in pages:
        r = read_page(d[pg - 1])
        out["pages"][str(pg)] = r
        print(pg, r["title"][:50], "agreed", len(r["agreed"]), "cand", len(r["candidates"]), "one_pass",
              len(r["one_pass"]), "nums", {k: len(v) for k, v in r["numbers"].items()}, flush=True)
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]])

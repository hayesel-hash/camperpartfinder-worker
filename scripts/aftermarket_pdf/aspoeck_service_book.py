"""Two-pass reader for the Aspöck Systems connector "SERVICE BOOK" (mounting instructions, 2023, AAW 120.01).

Layout (landscape spreads, one PDF page = two printed pages):
- Mounting-instruction spreads: right-hand header "Mounting instruction <connector>" and one
  "SPARE PART NO.: 13-0246-004" box. Row = (number, connector name from the header).
- Standard-connector spreads (ISO 1185 / 3731 / 12098 / 1724 / 11446, DIN 9680, VBG): numbers printed above the
  plug / socket photos with no text label; the connector is named by the 12 pt side tab on the same half of the
  spread, nearest in y. Row = (number, tab label). Plug vs socket is only pictorial, so it is not stated.
- The back cover's "Part N.: 10-0350-027" is the book's own order number and is not read.

Pass A: pymupdf text dict (lines + span sizes). Pass B: pdfplumber words (independent extraction, word heights).
Check C (render): every number and its connector name re-read by tesseract from a 400 dpi crop.
Only rows where A and B agree on (page, number, name) and C confirms the digits are kept.

usage: python3 -I aspoeck_service_book.py <pdf> <out.json>
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NUM = re.compile(r"\d{2}-\d{4}-\d{3}")
SPARE = re.compile(r"SPARE\s+PART\s+NO\.:\s*(\d{2}-\d{4}-\d{3})")
MOUNT = re.compile(r"^Mounting instruction\s+(.+?)\s*$")


def _norm(s: str) -> str:
    return " ".join(s.split())


def pass_a(doc) -> list[dict]:
    rows = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if "Part N.:" in text and "SPARE PART" not in text:
            continue
        lines = []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t:
                    lines.append((l["bbox"], l["spans"][0]["size"], t))
        spare = SPARE.findall(_norm(text))
        if spare:
            names = {MOUNT.match(_norm(t)).group(1) for _, _, t in lines if MOUNT.match(_norm(t))}
            if len(spare) != 1 or len(names) != 1:
                continue
            rows.append({"page": i + 1, "number": spare[0], "name": names.pop(), "kind": "spare"})
            continue
        mid = page.rect.width / 2
        tabs = [(bb, t) for bb, sz, t in lines if 11.5 <= sz <= 12.5 and (bb[0] < 100 or bb[0] > page.rect.width - 100)]
        # join stacked tab lines ("ISO 1185" over "7 pin")
        groups = []
        for bb, t in sorted(tabs, key=lambda x: (x[0][0] > mid, x[0][1])):
            if groups and (groups[-1]["x"] > mid) == (bb[0] > mid) and bb[1] - groups[-1]["y1"] < 6:
                groups[-1]["t"] += " " + t
                groups[-1]["y1"] = bb[3]
            else:
                groups.append({"x": bb[0], "y0": bb[1], "y1": bb[3], "t": t})
        groups = [g for g in groups if not re.fullmatch(r"\d+", g["t"])]
        for bb, sz, t in lines:
            if NUM.fullmatch(t) and 9.5 <= sz <= 10.5:
                side = [g for g in groups if (g["x"] > mid) == (bb[0] > mid)]
                if not side:
                    continue
                g = min(side, key=lambda g: abs(g["y0"] - bb[1]))
                rows.append({"page": i + 1, "number": t, "name": _norm(g["t"]), "kind": "standard",
                             "bbox": [round(v, 1) for v in bb]})
    return rows


def pass_b(pdf) -> list[dict]:
    rows = []
    for i, page in enumerate(pdf.pages):
        words = page.extract_words(extra_attrs=["size"], keep_blank_chars=False)
        toks = [w["text"] for w in words]
        if "N.:" in toks and "SPARE" not in toks:
            continue
        # spare-part spreads: "NO.:" followed by a number
        nums = [words[k + 1]["text"] for k in range(len(words) - 1)
                if words[k]["text"] == "NO.:" and NUM.fullmatch(words[k + 1]["text"])]
        nums += [w["text"][4:] for w in words if w["text"].startswith("NO.:") and NUM.fullmatch(w["text"][4:])]
        if nums:
            k0 = [k for k in range(len(words) - 1) if words[k]["text"] == "Mounting" and words[k + 1]["text"] == "instruction"]
            names = set()
            for k in k0:
                top = words[k]["top"]
                seq, last = [], words[k + 1]["x1"]
                for w in sorted((w for w in words if abs(w["top"] - top) < 2 and w["size"] == words[k]["size"]
                                 and w["x0"] > words[k + 1]["x0"]), key=lambda w: w["x0"]):
                    if w["x0"] - last > 20:  # next header on the spread
                        break
                    seq.append(w)
                    last = w["x1"]
                names.add(" ".join(w["text"] for w in seq))
            if len(nums) != 1 or len(names) != 1:
                continue
            rows.append({"page": i + 1, "number": nums[0], "name": names.pop(), "kind": "spare"})
            continue
        mid = page.width / 2
        tabw = [w for w in words if 11.5 <= w["size"] <= 12.5 and (w["x0"] < 100 or w["x0"] > page.width - 100)]
        # group tab words into label boxes: same side, gap < 8 pt between successive lines
        tabw.sort(key=lambda w: (w["x0"] > mid, w["top"], w["x0"]))
        boxes = []
        for w in tabw:
            if boxes and (boxes[-1]["right"] == (w["x0"] > mid)) and w["top"] - boxes[-1]["bottom"] < 8:
                boxes[-1]["words"].append(w)
                boxes[-1]["bottom"] = max(boxes[-1]["bottom"], w["bottom"])
            else:
                boxes.append({"right": w["x0"] > mid, "top": w["top"], "bottom": w["bottom"], "words": [w]})
        labels = []
        for b in boxes:
            ws = sorted(b["words"], key=lambda w: (round(w["top"]), w["x0"]))
            t = " ".join(w["text"] for w in ws)
            if not re.fullmatch(r"[\d ]+", t):
                labels.append((b["right"], b["top"], t))
        for w in words:
            if NUM.fullmatch(w["text"]) and 9.5 <= w["size"] <= 10.5:
                side = [l for l in labels if l[0] == (w["x0"] > mid)]
                if not side:
                    continue
                lab = min(side, key=lambda l: abs(l[1] - w["top"]))
                rows.append({"page": i + 1, "number": w["text"], "name": _norm(lab[2]), "kind": "standard"})
    return rows


def render_check(doc, rows) -> None:
    """Tesseract re-read of each number (and the connector name) from a 400 dpi crop."""
    import pymupdf
    from PIL import Image
    import tess_cli
    tess = tess_cli.load()
    for r in rows:
        page = doc[r["page"] - 1]
        hits = page.search_for(r["number"])
        if len(hits) != 1:
            r["ocr_number"] = None
            continue
        rect = hits[0]
        clip = pymupdf.Rect(rect.x0 - 4, rect.y0 - 3, rect.x1 + 4, rect.y1 + 3)
        pix = page.get_pixmap(dpi=400, clip=clip)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        got = tess.image_to_string(img, config="--psm 7 -c tessedit_char_whitelist=0123456789-").strip()
        r["ocr_number"] = got
        nh = page.search_for(r["name"])
        if nh:
            c = nh[0]
            pix = page.get_pixmap(dpi=400, clip=pymupdf.Rect(c.x0 - 3, c.y0 - 3, c.x1 + 3, c.y1 + 3))
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            txt = _norm(tess.image_to_string(img, config="--psm 7").strip())
            r["ocr_name_ratio"] = round(difflib.SequenceMatcher(None, txt.lower(), r["name"].lower()).ratio(), 2)
        else:
            r["ocr_name_ratio"] = None


def agree(a: list[dict], b: list[dict]) -> tuple[list[dict], list]:
    ka = {(r["page"], r["number"], r["name"]) for r in a}
    kb = {(r["page"], r["number"], r["name"]) for r in b}
    keep = [r for r in a if (r["page"], r["number"], r["name"]) in kb]
    return keep, sorted(ka ^ kb)


def description(r: dict) -> str:
    if r["kind"] == "spare":
        return f"{r['name']} - spare part (mounting instruction)"
    return f"{r['name']} connector"


def main(path: str, out: str, viewed: set[tuple[int, str]] = frozenset()) -> None:
    """viewed: (page, number) pairs confirmed by looking at a page render when tesseract misreads a crop."""
    import hashlib
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    doc = pymupdf.open(path)
    a = pass_a(doc)
    with pdfplumber.open(path) as pdf:
        b = pass_b(pdf)
    keep, diff = agree(a, b)
    render_check(doc, keep)
    for r in keep:
        if (r["page"], r["number"]) in viewed:
            r["viewed"] = True
    ok = [r for r in keep if r.get("viewed") or
          (r.get("ocr_number") == r["number"] and (r.get("ocr_name_ratio") or 0) >= 0.85)]
    for r in ok:
        r["description"] = description(r)
    json.dump({"sha256": sha, "pass_a": len(a), "pass_b": len(b), "agreed": len(keep), "render_ok": len(ok),
               "disagree": diff, "render_fail": [r for r in keep if r not in ok], "rows": ok},
              open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agreed": len(keep), "render_ok": len(ok),
                      "disagree": len(diff)}))


if __name__ == "__main__":
    # optional third argument: --viewed=43:13-3128-024,44:13-3040-004
    seen = set()
    for arg in sys.argv[3:]:
        if arg.startswith("--viewed="):
            for item in arg.split("=", 1)[1].split(","):
                p, n = item.split(":")
                seen.add((int(p), n))
    main(sys.argv[1], sys.argv[2], seen)

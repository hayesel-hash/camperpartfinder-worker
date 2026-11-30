"""Timken "TRAILER WHEEL BEARING KITS" table (Bearing and Seal Application Catalog 7564, BSAC 2010, printed p623).

Columns: Axle Size | Timken Kit Number | Component Description | Bore | O.D. | Width | Qty.  Each kit (BT100 ...)
lists its Timken bearing set(s) (SETn, cone and cup below it), the seal, a cotter pin and a grease pack.  The kit
number is the only number loaded: cone / cup numbers are industry bearing numbers (held with the industry-standard
bearing question) and the seal line names no maker, so they stay in the kit description as printed.

Pass A: pymupdf text lines in reading order (axle size, kit number, then component lines; the Qty of a SET line is
the next number, of a seal line the 4th number after it, of cotter pin / grease pack the next number).
Pass B: pdfplumber words, columns from the header words; one baseline per component row, Qty from the Qty column;
a kit's rows run from a SET row after "Grease Pack" to the next "Grease Pack"; its kit number and axle size are
the words of those columns inside that vertical band.  A kit is kept only when both passes give the same
number and description.

usage: python3 -I timken_trailer_kits.py <pdf> <out.json> [pdf_page=656]
"""
from __future__ import annotations

import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

KIT = re.compile(r"^BT\d{3}$")
SET = re.compile(r"^SET\d+$")
NUM = re.compile(r"^\d+(\.\d+)?$")
COMP = re.compile(r"^(SET\d+|\S+ \((Cone|Cup|Seal)\)|Cotter Pin|Grease Pack)$")


def describe(axle: str, comps: list[tuple[str, str]]) -> str:
    parts, i = [], 0
    while i < len(comps):
        name, qty = comps[i]
        if SET.match(name):
            sub = [c for c, _ in comps[i + 1:i + 3] if c.endswith("(Cone)") or c.endswith("(Cup)")]
            parts.append(f"{name} ({' / '.join(sub)}) x {qty}")
            i += 1 + len(sub)
            continue
        parts.append(f"{name} x {qty}")
        i += 1
    return f"Trailer Wheel Bearing Kit for {axle}: " + ", ".join(parts)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("″", "”")).strip()


def pass_a(page) -> list[tuple[str, str]]:
    lines = [norm(l) for l in page.get_text("text").split("\n") if norm(l)]
    kits, axle, cur, comps = [], [], None, []
    i = 0
    while i < len(lines):
        l = lines[i]
        if ("”" in l and not COMP.match(l)) or l in ("Straight Axle", "Tapered Axle"):
            if cur and comps and comps[-1][0] == "Grease Pack":
                kits.append((cur, describe(" ".join(axle_done), comps)))
                cur, comps = None, []
            if l.endswith("”") or "”" in l:
                axle = [l]
            else:
                axle.append(l)
            i += 1
            continue
        if KIT.match(l):
            cur, comps, axle_done = l, [], list(axle)
            i += 1
            continue
        if cur and COMP.match(l):
            nums = []
            j = i + 1
            while j < len(lines) and NUM.match(lines[j]):
                nums.append(lines[j])
                j += 1
            qty = None
            if SET.match(l) or l in ("Cotter Pin", "Grease Pack"):
                qty = nums[0] if nums else None
            elif l.endswith("(Seal)"):
                qty = nums[3] if len(nums) >= 4 else None
            comps.append((l, qty) if qty else (l, "-"))
            i = j
            continue
        i += 1
    if cur and comps:
        kits.append((cur, describe(" ".join(axle_done), comps)))
    return kits


def pass_b(ppage) -> list[tuple[str, str]]:
    words = ppage.extract_words()
    head = {}
    for w in words:  # the header font's text layer mixes case in pdfplumber ("timken", "O.d.")
        t = w["text"].lower()
        if t in ("axle", "timken", "component", "bore", "o.d.", "width", "qty") and t.title() not in head:
            head[t.title()] = w
    y_head = head["Component"]["bottom"]
    x_kit, x_comp, x_bore, x_qty = head["Timken"]["x0"], head["Component"]["x0"], head["Bore"]["x0"], head["Qty"]["x0"]
    lines: dict[float, list] = {}
    for w in words:
        if w["top"] > y_head + 1 and x_comp - 2 <= w["x0"] < x_bore - 2:
            lines.setdefault(round(w["top"], 0), []).append(w)
    rows = []
    for top in sorted(lines):
        name = norm(" ".join(w["text"] for w in sorted(lines[top], key=lambda w: w["x0"])))
        if not COMP.match(name):
            continue
        q = [w["text"] for w in words if w["x0"] >= x_qty - 2 and abs(w["top"] - top) < 2]
        rows.append((top, name, q[0] if q else "-"))
    groups, cur = [], []
    for r in rows:
        cur.append(r)
        if r[1] == "Grease Pack":
            groups.append(cur)
            cur = []
    kits = []
    for g in groups:
        y0, y1 = g[0][0] - 2, g[-1][0] + 10
        kit = [w["text"] for w in words if x_kit - 2 <= w["x0"] < x_comp - 2 and y0 <= w["top"] <= y1 and KIT.match(w["text"])]
        axw = sorted([w for w in words if w["x0"] < x_kit - 2 and y0 <= w["top"] <= y1], key=lambda w: (round(w["top"]), w["x0"]))
        axle = norm(" ".join(w["text"] for w in axw))
        if len(kit) != 1:
            continue
        kits.append((kit[0], describe(axle, [(n, q) for _, n, q in g])))
    return kits


def main(pdf: str, out: str, pno: int = 656) -> None:
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy-protected PDF: not read")
    a = pass_a(doc[pno - 1])
    with pdfplumber.open(pdf) as pl:
        b = pass_b(pl.pages[pno - 1])
    sb = set(b)
    agreed = [r for r in a if r in sb and " x -" not in r[1]]
    held = [{"number": k, "reason": "passes differ or a quantity is missing", "a": d} for k, d in a if (k, d) not in agreed]
    held += [{"number": k, "reason": "pass A differs", "b": d} for k, d in b if (k, d) not in set(a)]
    rows = [f"{pno}|{i + 1}|{k}|{d}|1" for i, (k, d) in enumerate(agreed)]
    json.dump({"doc": sha, "pages": doc.page_count, "agree": not held,
               "sections": {"1": "Trailer Wheel Bearing Kits (catalogue p623)"}, "rows": "\n".join(rows), "held": held},
              open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:4]))

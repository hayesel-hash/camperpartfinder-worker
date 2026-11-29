"""AL-KO Technology Paderborn ETI spare-parts sheets (former BPW Fahrzeugtechnik light-trailer range).

Layout (Excel export, one page): drawing on top, then two side-by-side tables
"Pos. | Bezeichnung | Material-Nr. (Sach-Nr. BPW-FZT)". Each row has the AL-KO material number on the
first line of the number cell and the old BPW-FZT Sach-Nr. in brackets on the line below; the
description cell may carry a second line such as "MONTAGETEILE POS. 5, 6, 7, 10".

Two independent passes:
  A  pymupdf words: anchor rows on the Pos. number under the "Pos." header of each half, collect the
     description words and the number-cell words between that row's top and the next row's top;
  B  pdfplumber extract_tables (ruled cells).
A row is returned only when both passes agree on pos, material number, Sach-Nr. and description.

Output JSON rows: page, pos, description, extra (second description line), material_number,
bpw_fzt_number, note flags (e.g. "ERSATZ DURCH POS.n" -> replaced_by_pos).

Usage: python3 -I alko_eti_parts_list.py <pdf> [--json]
"""
import json, re, sys

import pdfplumber
import pymupdf

MAT = re.compile(r"^\d{6,8}$")
SACH = re.compile(r"^\((\d{2}\.\d{4}\.\d{2}\.\d{2}|\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d)\)$")
REPL = re.compile(r"\(ERSATZ DURCH POS\.\s*(\d+)\)")


def _norm(s):
    return " ".join(s.split())


def pass_a(path):
    out = []
    doc = pymupdf.open(path)
    for pi, page in enumerate(doc):
        words = page.get_text("words")
        heads = [w for w in words if w[4] == "Pos."]
        for h in heads:
            x0h = h[0]
            # this half's columns: "Bezeichnung" and "Material-Nr." headers to the right of this Pos. header
            same = [w for w in words if abs(w[1] - h[1]) < 12 and w[0] > x0h]
            # "(Sach-Nr." starts the number column: the bracketed old number is wider than the material number
            mats = [w for w in same if w[4] == "(Sach-Nr."]
            bez = [w for w in same if w[4] == "Bezeichnung"]
            if not mats or not bez:
                continue
            mx = min(mats, key=lambda w: w[0] - x0h)[0] - 4
            bx = min(bez, key=lambda w: w[0] - x0h)[0]
            nxt = [w[0] for w in heads if w[0] > x0h + 20 and abs(w[1] - h[1]) < 12]
            right = min(nxt) - 2 if nxt else mx + 90
            anchors = sorted([w for w in words if re.fullmatch(r"\d{1,3}", w[4]) and x0h - 15 < w[0] and w[2] < bx - 2
                              and w[1] > h[3] + 8], key=lambda w: w[1])
            gaps = sorted(b[1] - a[1] for a, b in zip(anchors, anchors[1:]))
            step = gaps[len(gaps) // 2] if gaps else 26
            for i, a in enumerate(anchors):
                top = a[1] - 1
                bottom = min(anchors[i + 1][1] - 1, top + step + 2) if i + 1 < len(anchors) else top + step
                cell = [w for w in words if top <= w[1] < bottom and bx - 3 <= w[0] < right]
                desc_lines, nums = {}, []
                for w in sorted(cell, key=lambda w: (round(w[3]), w[0])):
                    if w[0] >= mx:
                        nums.append(w[4])
                    else:
                        desc_lines.setdefault(round(w[3]), []).append(w[4])
                lines = [" ".join(v) for k, v in sorted(desc_lines.items())]
                if len(nums) != 2 or not MAT.match(nums[0]) or not SACH.match(nums[1]):
                    continue
                out.append({"page": pi + 1, "pos": int(a[4]), "description": _norm(lines[0]) if lines else "",
                            "extra": _norm(" ".join(lines[1:])), "material_number": nums[0],
                            "bpw_fzt_number": SACH.match(nums[1]).group(1)})
    return out


def pass_b(path):
    out = []
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            for t in page.extract_tables():
                if not t or not t[0] or (t[0][0] or "").strip() != "Pos.":
                    continue
                for r in t[1:]:
                    if len(r) < 3 or not (r[0] or "").strip().isdigit():
                        continue
                    nums = (r[2] or "").split("\n")
                    if len(nums) != 2 or not MAT.match(nums[0].strip()) or not SACH.match(nums[1].strip()):
                        continue
                    dl = [x for x in (r[1] or "").split("\n")]
                    out.append({"page": pi + 1, "pos": int(r[0]), "description": _norm(dl[0]),
                                "extra": _norm(" ".join(dl[1:])), "material_number": nums[0].strip(),
                                "bpw_fzt_number": SACH.match(nums[1].strip()).group(1)})
    return out


def read(path):
    a, b = pass_a(path), pass_b(path)
    ka = {(r["page"], r["pos"]): r for r in a}
    kb = {(r["page"], r["pos"]): r for r in b}
    agreed, disagree = [], []
    for k in sorted(set(ka) | set(kb)):
        ra, rb = ka.get(k), kb.get(k)
        if ra and rb and all(ra[f] == rb[f] for f in ("material_number", "bpw_fzt_number", "description", "extra")):
            r = dict(ra)
            m = REPL.search(r["description"])
            if m:
                r["replaced_by_pos"] = int(m.group(1))
            agreed.append(r)
        else:
            disagree.append({"key": k, "a": ra, "b": rb})
    return agreed, disagree


if __name__ == "__main__":
    agreed, disagree = read(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps({"rows": agreed, "disagree": disagree}, ensure_ascii=False, indent=1))
    else:
        for r in agreed:
            print(r)
        print("agreed", len(agreed), "disagree", len(disagree))
        for d in disagree:
            print("DISAGREE", d)

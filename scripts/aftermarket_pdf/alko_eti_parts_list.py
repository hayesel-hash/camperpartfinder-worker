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

30 Nov 2026 extensions (ETIs 827002-827090): English sheets ("Item | Description | Material-No. (Part-No. BPW-FZT)");
Sach-Nr. printed without brackets on some sheets (827090) -> SACH_BARE, the printed form is kept in `sach_printed`;
item numbers with a letter ("55a"); pdfplumber returns both halves as ONE 6-column table whose header row is not the
first row -> pass B finds the header row and reads every Pos./Item column group. Number cells holding several
material numbers (variants such as 827032 item 84: three hub groups) or "-" instead of a material number are
reported in `held`, never split or guessed.

Usage: python3 -I alko_eti_parts_list.py <pdf> [--json]
"""
import json, re, sys

import pdfplumber
import pymupdf

MAT = re.compile(r"^\d{6,8}$")
SACH = re.compile(r"^\((\d{2}\.\d{4}\.\d{2}\.\d{2}|\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d)\)$")
SACH_BARE = re.compile(r"^(\d{2}\.\d{4}\.\d{2}\.\d{2}|\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d)$")
REPL = re.compile(r"\(ERSATZ DURCH POS\.\s*(\d+)\)")
POS_HEAD = ("Pos.", "Item")
DESC_HEAD = ("Bezeichnung", "Description")
NUM_HEAD = ("(Sach-Nr.", "(Part-No.")
POSNUM = re.compile(r"^\d{1,3}[a-z]?$")


def sach(tok):
    """BPW-FZT Sach-Nr. from a printed token, bracketed or bare; None if it is not one."""
    tok = tok.strip()
    m = SACH.match(tok) or SACH_BARE.match(tok)
    return m.group(1) if m else None


def _pos(tok):
    return int(tok) if tok.isdigit() else tok


def _norm(s):
    return " ".join(s.split())


def pass_a(path, held=None):
    out = []
    doc = pymupdf.open(path)
    for pi, page in enumerate(doc):
        words = page.get_text("words")
        heads = [w for w in words if w[4] in POS_HEAD]
        for h in heads:
            x0h = h[0]
            # this half's columns: "Bezeichnung" and "Material-Nr." headers to the right of this Pos. header
            same = [w for w in words if abs(w[1] - h[1]) < 12 and w[0] > x0h]
            # "(Sach-Nr." starts the number column: the bracketed old number is wider than the material number
            mats = [w for w in same if w[4] in NUM_HEAD]
            bez = [w for w in same if w[4] in DESC_HEAD]
            shift = 4
            if not mats:
                # sheets whose header is only "Material-Nr." (827030: unbracketed Sach-Nr. right-aligned under it)
                mats = [w for w in same if w[4] in ("Material-Nr.", "Material-No.")]
                shift = 6
            if not mats or not bez:
                continue
            mx = min(mats, key=lambda w: w[0] - x0h)[0] - shift
            bx = min(bez, key=lambda w: w[0] - x0h)[0]
            nxt = [w[0] for w in heads if w[0] > x0h + 20 and abs(w[1] - h[1]) < 12]
            right = min(nxt) - 2 if nxt else mx + 90
            anchors = sorted([w for w in words if POSNUM.match(w[4]) and x0h - 15 < w[0] and w[2] < bx - 2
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
                if len(nums) != 2 or not MAT.match(nums[0]) or not sach(nums[1]):
                    if held is not None and nums:
                        held.append({"page": pi + 1, "pos": _pos(a[4]), "cell": nums, "lines": lines,
                                     "reason": "number cell is not exactly one material number + one Sach-Nr."})
                    continue
                out.append({"page": pi + 1, "pos": _pos(a[4]), "description": _norm(lines[0]) if lines else "",
                            "extra": _norm(" ".join(lines[1:])), "material_number": nums[0],
                            "bpw_fzt_number": sach(nums[1]), "sach_printed": nums[1]})
    return out


def pass_b(path):
    out = []
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            for t in page.extract_tables():
                hdr = next((i for i, r in enumerate(t) if r and (r[0] or "").strip() in POS_HEAD), None)
                if hdr is None:
                    continue
                h = t[hdr]
                groups = [j for j, c in enumerate(h) if (c or "").strip() in POS_HEAD and j + 2 < len(h)
                          and (h[j + 1] or "").strip() in DESC_HEAD and (h[j + 2] or "").startswith("Material")]
                for r in t[hdr + 1:]:
                    for j in groups:
                        if len(r) <= j + 2 or not POSNUM.match((r[j] or "").strip()):
                            continue
                        nums = [x.strip() for x in (r[j + 2] or "").split("\n") if x.strip()]
                        if len(nums) != 2 or not MAT.match(nums[0]) or not sach(nums[1]):
                            continue
                        dl = [x for x in (r[j + 1] or "").split("\n")]
                        out.append({"page": pi + 1, "pos": _pos(r[j].strip()), "description": _norm(dl[0]),
                                    "extra": _norm(" ".join(dl[1:])), "material_number": nums[0],
                                    "bpw_fzt_number": sach(nums[1]), "sach_printed": nums[1]})
    return out


def read(path, held=None):
    a, b = pass_a(path, held), pass_b(path)
    ka = {(r["page"], r["pos"]): r for r in a}
    kb = {(r["page"], r["pos"]): r for r in b}
    agreed, disagree = [], []
    for k in sorted(set(ka) | set(kb), key=lambda k: (k[0], str(k[1]).zfill(6))):
        ra, rb = ka.get(k), kb.get(k)
        if ra and rb and all(ra[f] == rb[f] for f in ("material_number", "bpw_fzt_number", "sach_printed", "description", "extra")):
            r = dict(ra)
            m = REPL.search(r["description"])
            if m:
                r["replaced_by_pos"] = int(m.group(1))
            agreed.append(r)
        else:
            disagree.append({"key": k, "a": ra, "b": rb})
    return agreed, disagree


def _variant_cells_a(path):
    """Pass A for multi-number cells: every material number word with the Sach-Nr. directly below it and the
    description words on its own baseline. The base name is the left-aligned start of the cell's first line, up to
    the first gap > 9 pt (variant text is right-aligned beside each number: "Bremstrommel    98x4 M12x1,5 bis 1350kg");
    a later line that starts at the description column's left edge is a full name of its own."""
    out = {}
    doc = pymupdf.open(path)
    for pi, page in enumerate(doc):
        words = page.get_text("words")
        heads = [w for w in words if w[4] in POS_HEAD]
        for h in heads:
            x0h = h[0]
            same = [w for w in words if abs(w[1] - h[1]) < 12 and w[0] > x0h]
            mats = [w for w in same if w[4] in NUM_HEAD] or [w for w in same if w[4] in ("Material-Nr.", "Material-No.")]
            bez = [w for w in same if w[4] in DESC_HEAD]
            if not mats or not bez:
                continue
            shift = 4 if mats[0][4] in NUM_HEAD else 6
            mx = min(mats, key=lambda w: w[0] - x0h)[0] - shift
            bx = min(bez, key=lambda w: w[0] - x0h)[0]
            nxt = [w[0] for w in heads if w[0] > x0h + 20 and abs(w[1] - h[1]) < 12]
            right = min(nxt) - 2 if nxt else mx + 90
            anchors = sorted([w for w in words if POSNUM.match(w[4]) and x0h - 15 < w[0] and w[2] < bx - 2
                              and w[1] > h[3] + 2], key=lambda w: w[1])
            for i, a in enumerate(anchors):
                top = a[1] - 1
                if i + 1 >= len(anchors):
                    continue  # last row of a column: no safe bottom edge
                bottom = anchors[i + 1][1] - 1
                cell = [w for w in words if top <= w[1] < bottom and bx - 3 <= w[0] < right]
                nums = sorted([w for w in cell if w[0] >= mx], key=lambda w: w[1])
                mws = [w for w in nums if MAT.match(w[4])]
                if len(mws) < 2:
                    continue
                desc = [w for w in cell if w[0] < mx]
                first = sorted([w for w in desc if abs(w[3] - mws[0][3]) < 2], key=lambda w: w[0])
                if not first or abs(first[0][0] - bx) > 3:
                    continue
                base = [first[0]]
                for w in first[1:]:
                    if w[0] - base[-1][2] > 9:
                        break
                    base.append(w)
                base_txt = " ".join(w[4] for w in base)
                rows = []
                for m in mws:
                    below = [w for w in nums if 4 < w[1] - m[1] < 12 and not MAT.match(w[4])]
                    sn = sach(below[0][4]) if len(below) == 1 else None
                    line = sorted([w for w in desc if abs(w[3] - m[3]) < 2], key=lambda w: w[0])
                    if m is mws[0]:
                        var = [w for w in line if w not in base]
                        name = base_txt + (" " + " ".join(w[4] for w in var) if var else "")
                        full = " ".join(w[4] for w in line)
                    elif line and abs(line[0][0] - bx) <= 3:
                        name = full = " ".join(w[4] for w in line)
                    else:
                        full = " ".join(w[4] for w in line)
                        name = base_txt + (" " + full if full else "")
                    rows.append({"material_number": m[4], "bpw_fzt_number": sn,
                                 "sach_printed": below[0][4] if len(below) == 1 else None,
                                 "line": _norm(full), "description": _norm(name)})
                out[(pi + 1, _pos(a[4]))] = rows
    return out


def _variant_cells_b(path):
    out = {}
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            for t in page.extract_tables():
                hdr = next((i for i, r in enumerate(t) if r and (r[0] or "").strip() in POS_HEAD), None)
                if hdr is None:
                    continue
                h = t[hdr]
                groups = [j for j, c in enumerate(h) if (c or "").strip() in POS_HEAD and j + 2 < len(h)
                          and (h[j + 1] or "").strip() in DESC_HEAD and (h[j + 2] or "").startswith("Material")]
                for r in t[hdr + 1:]:
                    for j in groups:
                        if len(r) <= j + 2 or not POSNUM.match((r[j] or "").strip()):
                            continue
                        nums = [x.strip() for x in (r[j + 2] or "").split("\n") if x.strip()]
                        lines = [_norm(x) for x in (r[j + 1] or "").split("\n") if x.strip()]
                        out[(pi + 1, _pos(r[j].strip()))] = {"nums": nums, "lines": lines}
    return out


def read_variants(path):
    """Multi-number cells read by both passes. A cell is accepted only when pass B's number cell is exactly
    material, Sach-Nr., material, Sach-Nr. ... in pass A's order and pass B's description lines equal pass A's
    lines number by number. Returns (rows, held)."""
    a, b = _variant_cells_a(path), _variant_cells_b(path)
    rows, held = [], []
    for k, ra in a.items():
        rb = b.get(k)
        exp = []
        for r in ra:
            exp += [r["material_number"], r["sach_printed"]]
        ok = (rb is not None and all(r["bpw_fzt_number"] for r in ra) and rb["nums"] == exp
              and len(rb["lines"]) == len(ra) and all(rb["lines"][i] == ra[i]["line"] for i in range(len(ra))))
        if not ok:
            held.append({"key": k, "a": ra, "b": rb})
            continue
        for i, r in enumerate(ra):
            rows.append({"page": k[0], "pos": k[1], "variant_index": i + 1, "description": r["description"],
                         "printed_line": r["line"], "extra": "", "material_number": r["material_number"],
                         "bpw_fzt_number": r["bpw_fzt_number"], "sach_printed": r["sach_printed"]})
    return rows, held


if __name__ == "__main__":
    held = []
    if "--variants" in sys.argv:
        vr, vh = read_variants(sys.argv[1])
        print(json.dumps({"rows": vr, "held": vh}, ensure_ascii=False, indent=1))
        sys.exit(0)
    agreed, disagree = read(sys.argv[1], held)
    if "--json" in sys.argv:
        print(json.dumps({"rows": agreed, "disagree": disagree, "held": held}, ensure_ascii=False, indent=1))
    else:
        for r in agreed:
            print(r)
        print("agreed", len(agreed), "disagree", len(disagree))
        for d in disagree:
            print("DISAGREE", d)
        for h in held:
            print("HELD", h)

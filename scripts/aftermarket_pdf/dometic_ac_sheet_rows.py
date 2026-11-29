"""Two-pass reader for the rows dometic_parts_list.py / dometic_option_tables.py leave unread on Dometic (Duo-Therm,
LaGrange IN) roof A/C parts-list sheets such as 620315.421 (form 3106797.024):

- rows in an "Index | Description | Part No." table whose number is followed by "- See Note N"; the note text printed as
  "NOTE N:" + the next line is appended ("(NOTE 2: Used on 620315.421C Only)");
- rows whose index is a bare letter in a box ("B  Heater Asm (includes B1 - B5)  3105513.000");
- two-line rows (index + description on one baseline, the rest of the description and the number on the next);
- kit tables with two or more "Part No." columns (one per kit / option number printed above the first component row):
  every number is kept with the column's kit label, e.g. "Sensor [column 3106486.016]"; a number printed in every
  column gets no label;
- NOTE 1 lines "Models ending in .421C:" + "Use 3107746.012 Polar White Shroud".

Pass A: pymupdf words; pass B: pdfplumber words. Both build the same rows from their own word boxes (baselines,
header columns); only rows both passes give identically are kept, the rest are returned as held.

usage: python3 -I dometic_ac_sheet_rows.py <pdf> <out.json> "<section label>" [n_start] [skip_numbers_file]
"""
import hashlib, json, re, sys

PN = re.compile(r"^\d{5,7}\.\d{3}$")
IDX = re.compile(r"^([A-Z]\d{0,2}|\d{1,3})$")


def norm(s):
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("–", "-")
    return re.sub(r"\s+,", ",", " ".join(s.split())).replace("( ", "(")


def lines_of(words):
    """words: [(x0, top, x1, bottom, text)] -> [(y, [words sorted by x])], baselines merged within 2 pt"""
    ws = sorted(words, key=lambda w: (w[3], w[0]))
    out = []
    for w in ws:
        if out and abs(w[3] - out[-1][0]) <= 2:
            out[-1][1].append(w)
        else:
            out.append([w[3], [w]])
    return [(y, sorted(v)) for y, v in out]


def tables(L):
    """header lines: 'Description' + one or more 'Part' words -> {y, desc_x, cols: [(x_from, x_to)]}"""
    hs = []
    for y, ws in L:
        t = [w[4] for w in ws]
        if "Description" not in t:
            continue
        parts = [w for w in ws if w[4] == "Part"]
        if not parts:
            continue
        idx = [w for w in ws if w[4] in ("Index", "Index#", "IIndex")]
        dx = [w for w in ws if w[4] == "Description"][0][0]
        starts = [p[0] - 20 for p in parts]
        cols = [(s, (starts[k + 1] if k + 1 < len(starts) else s + 95)) for k, s in enumerate(starts)]
        hs.append({"y": y, "x0": (idx[0][0] - 12) if idx else dx - 60, "desc_x": dx, "cols": cols})
    return hs


def segs(ws):
    """split a baseline's words at gaps of more than 25 pt (boxes printed beside a table share its baselines)"""
    out = []
    for w in ws:
        if out and w[0] - out[-1][-1][2] <= 25:
            out[-1].append(w)
        else:
            out.append([w])
    return out


def notes(L):
    """'NOTE N:' segment -> text of the segment below it that starts at the same x"""
    out = {}
    for k, (y, ws) in enumerate(L):
        for sg in segs(ws):
            m = re.fullmatch(r"NOTE (\d+):", " ".join(w[4] for w in sg))
            if m:
                # the note text is the next segment below at the same x (another column's baseline may sit between)
                nx = [g for yy, v in L[k + 1:] if 0 < yy - y < 16 for g in segs(v) if abs(g[0][0] - sg[0][0]) < 30]
                if nx:
                    out[m.group(1)] = norm(" ".join(w[4] for w in nx[0]))
    return out


def page_rows(words):
    L = lines_of(words)
    hs = tables(L)
    nt = notes(L)
    rows = []
    for h in hs:
        x0, x1 = h["x0"], h["cols"][-1][1]
        below = [(y, [w for w in ws if x0 <= w[0] < x1]) for y, ws in L if y > h["y"] + 1]
        nxt = [g["y"] for g in hs if g["y"] > h["y"] and g["x0"] < x1 and g["cols"][-1][1] > x0]
        if nxt:
            below = [(y, ws) for y, ws in below if y < min(nxt) - 1]
        below = [(y, ws) for y, ws in below if ws]
        multi = len(h["cols"]) > 1
        labels = [[] for _ in h["cols"]]
        if multi:
            # kit numbers printed just above the header line (e.g. "3106486.008   3106486.016")
            for y, ws in L:
                if h["y"] - 15 < y < h["y"] - 1:
                    for c, (a, b) in enumerate(h["cols"]):
                        labels[c] += [w[4] for w in ws if a <= w[0] < b and PN.match(w[4])]
        started = False
        prev = None
        for y, ws in below:
            first = ws[0]
            idx = first[4] if first[0] < h["desc_x"] - 5 and IDX.match(first[4]) else None
            desc = [w for w in ws if w[0] < h["cols"][0][0] and not (idx and w is first)]
            nums = []
            full = [w for yy, v in L if yy == y for w in v]
            for c, (a, b) in enumerate(h["cols"]):
                # the number starts near the column's left edge (numbers of a box printed further right on the same
                # baseline are not this table's)
                pn = [w for w in ws if a <= w[0] < a + 40 and PN.match(w[4])]
                if pn:
                    # words printed right after the number with no gap ("- See Note 2", "SW") belong to it
                    tail, last = [], pn[0]
                    for w in full:
                        if w[0] > last[0] and w[0] - last[2] <= 12 and not PN.match(w[4]):
                            tail.append(w[4])
                            last = w
                        elif w[0] > last[2] + 12:
                            if w[0] > pn[0][0]:
                                break
                    nums.append((c, pn[0][4], tail))
            if multi and not started:
                # kit header rows above the first sub-indexed component row: column labels
                if idx and len(idx) >= 2 and idx[0].isalpha():
                    started = True
                else:
                    for c, n, tail in nums:
                        labels[c].append(" ".join([n] + [t for t in tail if not PN.match(t)]))
                    continue
            if not nums:
                prev = (y, idx, desc) if (idx and desc) else None
                continue
            text = " ".join(w[4] for w in desc)
            if not idx and prev and y - prev[0] < 14:
                idx, text = prev[1], " ".join(w[4] for w in prev[2]) + " " + text
            prev = None
            if not idx and not (multi and text):
                continue
            same = len({n for _, n, _ in nums}) == 1 and len(nums) == len(h["cols"])
            for c, n, tail in nums:
                d = norm(text)
                t = " ".join(tail)
                m = re.fullmatch(r"- See Note (\d+)", t)
                if m and m.group(1) in nt:
                    d += f" (NOTE {m.group(1)}: {nt[m.group(1)]})"
                elif t and not multi:
                    d += " " + t
                if multi and not same:
                    d += f" [column {', '.join(labels[c])}]"
                rows.append((idx or "", n, norm(d)))
                if same:
                    break
    # NOTE 1 lines: "Models ending in .421C:" then "Use <number> <description>" (a box beside the table: segments of a
    # baseline are split at gaps of more than 25 pt)
    for k, (y, ws) in enumerate(L):
        for sg in segs(ws):
            t = [w[4] for w in sg]
            if len(t) >= 3 and t[0] == "Use" and PN.match(t[1]):
                hd = [g for yy, v in L[:k] if 0 < y - yy < 16 for g in segs(v)
                      if g[0][4] == "Models" and abs(g[0][0] - sg[0][0]) < 30]
                if hd:
                    head = " ".join(w[4] for w in hd[-1])
                    rows.append(("NOTE 1", t[1], norm(" ".join(t[2:]) + f" (NOTE 1: {head.rstrip(':')})")))
    return rows


def read(pdf):
    import pymupdf, pdfplumber
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    kept, held = [], []
    for i, p in enumerate(d):
        a = page_rows([w[:5] for w in p.get_text("words")])
        b = page_rows([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[i].extract_words()])
        sa, sb = set(a), set(b)
        kept += [(i + 1,) + r for r in a if r in sb]
        held += [(i + 1, "A only") + r for r in a if r not in sb] + [(i + 1, "B only") + r for r in b if r not in sa]
    return d, kept, held


def main(pdf, outp, label, n_start="1", skip=None):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d, kept, held = read(pdf)
    skipset = set(open(skip).read().split()) if skip else set()
    seen, lines, n = set(), [], int(n_start)
    for pg, idx, num, desc in kept:
        if num in seen or num in skipset:
            continue
        seen.add(num)
        lines.append(f"{pg}|{n}|{num}|{desc.replace('|', '/')[:200]}|0")
        n += 1
    out = {"doc": sha, "pages": d.page_count, "agree": bool(lines), "rows_total": len(kept), "numbers": len(seen),
           "held_rows": [list(h) for h in held], "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "rows": len(kept), "new_rows": len(lines), "held": held[:12]},
                     ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:6])

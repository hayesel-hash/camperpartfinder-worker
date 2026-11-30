"""AL-KO ETI brake-cable matrix sheets (e.g. ETI 827029 "BRAKE CABLE ASSEMBLY FOR WHEEL BRAKE S1704-7 / S2005-7 / S2504-7").

Layout: one table, header row "A | B | ohne | mit Doppelmutter | mit Gabelkopf | mit Kugelscheibe"; each body row is a cable-length
pair (A, B) and each variant cell holds an AL-KO material number (7 digits, or "-") with a second dotted number below it
(05.089.33.74.0). The sheet prints no label for that second number, so it is NOT read as any maker's number (no brand inferred);
only the AL-KO material numbers are returned, as identity rows. Cells whose material number is "-" are skipped.

Pass A: pymupdf words; pass B: pdfplumber words. Columns come from the header words' x ranges, rows from the A / B length words.
A row is returned only if both passes give the same (A, B, column, number, lower number).

usage: python3 -I alko_cable_matrix.py <pdf> <out.json>
"""
import hashlib, json, re, sys

import pdfplumber
import pymupdf

MAT = re.compile(r"^\d{7}$")
LOWER = re.compile(r"^\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d$")
LEN = re.compile(r"^\d{3,4}$")
HEAD = ["ohne", "mit Doppelmutter", "mit Gabelkopf", "mit Kugelscheibe"]


def sp(s):
    return re.sub(r"\s+", " ", s).strip()


def header(words):
    """Return (header_bottom, A x-centre, B x-centre, [(label, x0, x1)]) from the header row."""
    a = [w for w in words if w[4] == "A"]
    b = [w for w in words if w[4] == "B"]
    for wa in a:
        row = [w for w in words if abs(w[1] - wa[1]) < 2]
        txt = " ".join(w[4] for w in sorted(row, key=lambda w: w[0]))
        if txt == "A B ohne mit Doppelmutter mit Gabelkopf mit Kugelscheibe":
            row = sorted(row, key=lambda w: w[0])
            wb = [w for w in row if w[4] == "B"][0]
            # variant labels: group words between A/B and the end
            groups, cur = [], []
            for w in row[2:]:
                if cur and w[4] == "mit":
                    groups.append(cur); cur = []
                cur.append(w)
            groups.append(cur)
            labels = [(sp(" ".join(x[4] for x in g)), g[0][0], g[-1][2]) for g in groups]
            assert [l[0] for l in labels] == HEAD, labels
            return wa[3], (wa[0] + wa[2]) / 2, (wb[0] + wb[2]) / 2, labels
    raise ValueError("header row not found")


def read(words):
    hb, ax, bx, labels = header(words)
    # column boundaries: midpoints between label centres
    cent = [(l[1] + l[2]) / 2 for l in labels]
    bounds = [(cent[i] + cent[i + 1]) / 2 for i in range(len(cent) - 1)]
    left = (bx + cent[0]) / 2

    def col(x):
        if x < left:
            return None
        for i, b in enumerate(bounds):
            if x < b:
                return i
        return len(cent) - 1

    body = [w for w in words if w[1] > hb and not w[4].startswith("provided")]
    stop = min([w[1] for w in body if w[4] in ("provided", "ETI-No.", "changed")] or [1e9])
    body = [w for w in body if w[1] < stop - 1]
    # row anchors: A-length words
    alen = sorted([w for w in body if LEN.match(w[4]) and abs((w[0] + w[2]) / 2 - ax) < 15], key=lambda w: w[1])
    blen = [w for w in body if LEN.match(w[4]) and abs((w[0] + w[2]) / 2 - bx) < 15]
    rows, held = [], []
    for i, wa in enumerate(alen):
        yc = (wa[1] + wa[3]) / 2
        top = (alen[i - 1][3] + wa[1]) / 2 if i else hb
        bot = (wa[3] + alen[i + 1][1]) / 2 if i + 1 < len(alen) else stop
        wb = [w for w in blen if abs((w[1] + w[3]) / 2 - yc) < 3]
        if len(wb) != 1:
            raise ValueError(f"B length not found for A {wa[4]}")
        band = [w for w in body if top <= (w[1] + w[3]) / 2 < bot and col((w[0] + w[2]) / 2) is not None]
        for c in range(len(cent)):
            cell = sorted([w for w in band if col((w[0] + w[2]) / 2) == c], key=lambda w: w[1])
            toks = [w[4] for w in cell]
            mats = [t for t in toks if MAT.match(t)]
            lows = [t for t in toks if LOWER.match(t)]
            other = [t for t in toks if not (MAT.match(t) or LOWER.match(t) or t == "-")]
            if other or len(mats) > 1 or len(lows) > 1:
                held.append({"a": wa[4], "b": wb[0][4], "variant": HEAD[c], "cell": toks, "reason": "unexpected cell content"})
                continue
            if not mats:
                continue  # "-" : no AL-KO material number in this cell
            rows.append((wa[4], wb[0][4], HEAD[c], mats[0], lows[0] if lows else ""))
    return rows, held


def title(words):
    top = sorted([w for w in words if w[1] < 62], key=lambda w: w[0])
    return sp(" ".join(w[4] for w in top))


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if doc.page_count != 1:
        raise SystemExit("expected a one-page ETI sheet")
    wa = [(w[0], w[1], w[2], w[3], w[4]) for w in doc[0].get_text("words")]
    with pdfplumber.open(pdf) as pl:
        wb = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[0].extract_words(x_tolerance=1.5)]
    ra, ha = read(wa)
    rb, hb = read(wb)
    sb, sa = set(rb), set(ra)
    agree = [r for r in ra if r in sb]
    held = ha + [{"row": r, "reason": "pass A only"} for r in ra if r not in sb] + \
        [{"row": r, "reason": "pass B only"} for r in rb if r not in sa]
    seen = {}
    for r in agree:
        seen.setdefault(r[3], []).append(r)
    dup = {n for n, v in seen.items() if len(v) > 1}
    held += [{"number": n, "reason": "material number printed in two cells"} for n in sorted(dup)]
    t = title(wa)
    eti = re.search(r"ETI- ?No\.\s*(\d{6})", " ".join(w[4] for w in wa))
    lines = []
    for k, (a, b, v, n, low) in enumerate([r for r in agree if r[3] not in dup], 1):
        lines.append(f"1|{k}|{n}|{t}, A {a} / B {b}, {v}|s1")
    res = {"file": pdf, "doc": sha, "pages": 1, "title": t, "eti": eti.group(1) if eti else None,
           "sections": {"s1": t}, "rows": "\n".join(lines), "n_rows": len(lines), "pass_a": len(ra), "pass_b": len(rb),
           "agree": len(agree) == len(ra) == len(rb) and not held, "agree_rows": len(agree), "held": held,
           "unlabelled_lower_numbers": [r[4] for r in agree if r[4]]}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "title": t, "a": len(ra), "b": len(rb), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

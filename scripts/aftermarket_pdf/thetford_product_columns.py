"""Two-pass reader for Thetford one-page product-column sheets (landscape, one card per column; e.g. "Twusch" porcelain
inserts 042026 and "Fresh-up sets" 122024): a card title on top of each column ("Twusch" / "C2/3/4", "Fresh-up set" /
"C400*"), then label rows on the left ("Compatible with", "Material", "Part number" / "Partnumber", "Recommended retail
price**", ...) with one grey cell per column.

Rules (the same in both passes; only the word source differs):
  - the part-number row = the left label "Part number" / "Partnumber" (label words left of the first card); every
    5-9 digit word whose vertical centre is within 14 pt of that label's centre and right of the label is a number;
  - a number's card title = the lines above the first label row whose centre is within 40 pt of the number's centre and
    which are no wider than the column pitch (median distance between neighbouring numbers; page headings such as "Discover
    our current product range ..." span several cards), stacked upwards from the lowest one while the gap is <= 16 pt;
    no such line -> held;
  - a variant label printed straight under the number in its cell ("Left" / "Right", within 14 pt below, horizontally
    overlapping the number) is appended in brackets;
  - the cells of the "Compatible with" and "Material" rows straight above the number's column (overlapping x) are added
    as "compatible with ..." / material, so the stored name reads e.g. "Twusch C2/3/4 (Porcelain; compatible with C2/3/4)";
  - a footnote marker "*" at the end of the title is replaced by the sheet's "* ..." footnote text, kept as a note
    ("[* For the C400 and C500 the end user has to convert ...]"); a marker whose footnote is missing holds the row.
Prices, weights and the flush-nozzle row are not read.  Fitment ("compatible with") is description text only, never a link.
Pass A: pymupdf words.  Pass B: pdfplumber extract_words.  Rows are kept only when both passes give the same (number, name).
usage: python3 -I thetford_product_columns.py <out.json> "<label>" <pdf>
"""
import hashlib
import json
import re
import sys

NUM = re.compile(r"^\d{5,9}$")
PN_LABELS = ("Part number", "Partnumber")


def clean(s):
    return " ".join(s.split())


def lines_of(words, tol=3.0):
    """words (x0, y0, x1, y1, text) -> [(yc, x0, x1, text)] grouped by vertical centre, gaps > 12 pt split a line"""
    ws = sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    rows = []
    for w in ws:
        yc = (w[1] + w[3]) / 2
        if rows and abs(rows[-1][0] - yc) <= tol:
            rows[-1][1].append(w)
        else:
            rows.append([yc, [w]])
    out = []
    for yc, r in rows:
        r.sort(key=lambda w: w[0])
        cur = [r[0]]
        for w in r[1:]:
            if w[0] - cur[-1][2] > 12:
                out.append((yc, cur[0][0], cur[-1][2], clean(" ".join(v[4] for v in cur))))
                cur = [w]
            else:
                cur.append(w)
        out.append((yc, cur[0][0], cur[-1][2], clean(" ".join(v[4] for v in cur))))
    return out


def read_words(words, page_w):
    ls = lines_of(words)
    pn = [l for l in ls if l[3] in PN_LABELS or l[3].startswith(PN_LABELS)]
    if len(pn) != 1:
        return [], [{"number": None, "reason": f"{len(pn)} part-number labels", "text": ""}]
    py, px0, px1, _ = pn[0]
    # the left label column: label lines ending left of the part-number label's right edge + 10
    labels = [l for l in ls if l[2] <= px1 + 10 and not NUM.match(l[3])]
    first_label_y = min(l[0] for l in labels)
    nums = [w for w in words if NUM.match(w[4]) and abs((w[1] + w[3]) / 2 - py) <= 14 and w[0] > px1]
    # card titles: lines above the first label row, right of the label column, no wider than the column pitch (median
    # distance between neighbouring numbers) so page headings spanning several cards are not titles
    cs = sorted((w[0] + w[2]) / 2 for w in nums)
    diffs = sorted(b - a for a, b in zip(cs, cs[1:]))
    pitch = diffs[len(diffs) // 2] if diffs else page_w
    heads = [l for l in ls if l[0] < first_label_y - 4 and l[1] > px1 and l[2] - l[1] <= pitch]
    foot = {}
    for l in ls:
        m = re.match(r"^(\*+)\s+(\S.*)$", l[3])
        if m and l[0] > py:
            foot.setdefault(m.group(1), l)
    # footnote text may wrap: join following lines at the same x until the next marker line
    foot_text = {}
    for mark, l in foot.items():
        txt = [re.sub(r"^\*+\s+", "", l[3])]
        for m2 in ls:
            if m2[0] > l[0] and m2[0] - l[0] < 40 and abs(m2[1] - l[1]) < 25 and not m2[3].startswith("*"):
                if m2[0] - l[0] <= 14 * len(txt):
                    txt.append(m2[3])
        foot_text[mark] = clean(" ".join(txt))

    def row_cell(label, x0, x1):
        ly = [l for l in labels if l[3].rstrip("*").strip() == label]
        if not ly:
            return None
        y = ly[0][0]
        c = [l for l in ls if abs(l[0] - y) <= 6 and l[1] < x1 and l[2] > x0 and l[1] > px1]
        return c[0][3] if len(c) == 1 else None

    out, held = [], []
    for w in sorted(nums, key=lambda w: w[0]):
        cx = (w[0] + w[2]) / 2
        col = sorted((l for l in heads if abs((l[1] + l[2]) / 2 - cx) <= 40), key=lambda l: -l[0])
        if not col:
            held.append({"number": w[4], "reason": "no card title over the number", "text": ""})
            continue
        stack = [col[0]]
        for l in col[1:]:
            if stack[-1][0] - l[0] > 16:
                break
            stack.append(l)
        title = clean(" ".join(l[3] for l in reversed(stack)))
        note = ""
        m = re.search(r"(\*+)$", title)
        if m:
            if m.group(1) not in foot_text:
                held.append({"number": w[4], "reason": "footnote marker without footnote", "text": title})
                continue
            title = title[: m.start()].rstrip()
            note = f" [{m.group(1)} {foot_text[m.group(1)]}]"
        var = [v for v in words if 0 < (v[1] + v[3]) / 2 - (w[1] + w[3]) / 2 <= 14 and v[0] < w[2] and v[2] > w[0]
               and not NUM.match(v[4])]
        variant = clean(" ".join(v[4] for v in sorted(var, key=lambda v: v[0])))
        extra = []
        mat = row_cell("Material", w[0] - 20, w[2] + 20)
        comp = row_cell("Compatible with", w[0] - 20, w[2] + 20)
        if mat:
            extra.append(mat)
        if comp:
            extra.append("compatible with " + comp)
        name = title + (f" - {variant}" if variant else "") + (f" ({'; '.join(extra)})" if extra else "") + note
        out.append((w[4], name))
    return out, held


def pass_a(path):
    import pymupdf
    pg = pymupdf.open(path)[0]
    return read_words([tuple(w[:5]) for w in pg.get_text("words")], pg.rect.width)


def pass_b(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        pg = pdf.pages[0]
        ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pg.extract_words(x_tolerance=1.5, y_tolerance=2)]
        return read_words(ws, pg.width)


def main(outp, label, pdf):
    import pymupdf
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, ha = pass_a(pdf)
    b, hb = pass_b(pdf)
    sb, sa = set(b), set(a)
    agree = [r for r in a if r in sb]
    lines, seen = [], set()
    for num, name in agree:
        if num in seen:
            continue
        seen.add(num)
        lines.append(f"1|{len(lines) + 1}|{num}|{name.replace('|', '/')[:200]}|1")
    held = ha + [{"number": r[0], "reason": "passes disagree (pass A only)", "text": r[1]} for r in a if r not in sb]
    held += [{"number": r[0], "reason": "passes disagree (pass B only)", "text": r[1]} for r in b if r not in sa]
    res = {"label": label, "doc": sha, "pages": doc.page_count, "rows": "\n".join(lines), "n_rows": len(lines),
           "pass_a": len(a), "pass_b": len(b), "agree": len(agree) == len(a) == len(b) and not held, "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "a": len(a), "b": len(b), "agree": len(agree), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

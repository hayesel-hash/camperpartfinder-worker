"""MPK (Metall- und Plastikverarbeitungs GmbH & Co. KG, Kierspe) rooflight fitting instructions: the one "Spare parts" table
"Nr. / No. | Spare parts | <one number column per frame colour (beige / white / grey)>" (e.g. Rooflight Model 28, 32, 40, issue
Nov. 2013; VisionStar M pro Model 4801P, issue April 2012).

Rows, the same rules in both passes:
  - a line with numbers in the colour columns is a number line; its description is the text left of the colour columns;
  - a line with an item code ("1c", "5") and no numbers opens a heading; following lines with no number and no item code
    extend the heading ("Locks: 1 set supplied in polybag" + "with hanger, single packed"); a later number line with no item
    code in the same item is named "<heading> - <its own text>" ("Replacement dome model 40 - 150 cm³ air-flow");
  - a line with no number and no item code right after a number line continues that line's description
    ("Splint-set in polybag (2 X hinge splints / 2 X clip splints)");
  - a number line with no item code and no open heading is a row of its own ("Outer frame model 403");
  - a number line whose text starts right of the description column (indented sub-row: "with free-air-flow 150 cm²" under
    "Replacement dome model48 without free-air-flow") is held: its base name is not printed separately;
  - "----------" cells are empty; a number printed in several colour columns of one line gets one row naming every colour.
  Name = description + " (frame colour <colours>)".
Pass A: pymupdf words grouped by baseline, numbers placed in the nearest colour header column.
Pass B: pdfplumber text lines (extract_text_lines) with their chars, cells cut at the midpoints between colour headers.
Only rows both passes give identically are returned.
usage: python3 -I mpk_spare_parts.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

NUM = re.compile(r"^\d{3,4}\.\d{1,2}[A-Z]{0,3}(?:-[A-Z0-9]{1,3})?$")
CODE = re.compile(r"^\d{1,2}[a-z]?$")
COLOURS = {"beige", "white", "grey", "gray", "black", "anthracite"}
EMPTY = re.compile(r"^-{3,}$")


def clean(s):
    return " ".join(s.split())


def build_rows(lines, desc_x0, col_of, page_no):
    """lines: [(y, [(x0, x1, text)])] below the header, inside the table's x range -> (rows, held)
    col_of(x0, x1) -> colour name or None (None = description area)"""
    rows, held = [], []
    heading, item_open, last = None, False, None
    for y, ws in lines:
        desc = [w for w in ws if col_of(w[0], w[1]) is None]
        cells = [(col_of(w[0], w[1]), w[2]) for w in ws if col_of(w[0], w[1]) is not None]
        nums = [(c, t) for c, t in cells if NUM.match(t)]
        junk = [t for c, t in cells if not NUM.match(t) and not EMPTY.match(t)]
        code = desc[0][2] if desc and CODE.match(desc[0][2]) and desc[0][0] < desc_x0 - 3 else None
        text_words = desc[1:] if code else desc
        text = clean(" ".join(w[2] for w in text_words))
        if not nums:
            if junk:
                held.append({"page": page_no, "reason": "text in a colour column", "text": text + " | " + " ".join(junk)})
                last = None
                continue
            if code:
                heading, item_open, last = text, True, None
            elif last is not None:
                last["desc"] = clean(last["desc"] + " " + text)
            elif heading is not None:
                heading = clean(heading + " " + text)
            continue
        if junk:
            held += [{"page": page_no, "number": t, "reason": "text in a colour column", "text": text} for _, t in nums]
            last = None
            continue
        if code:
            heading, item_open = None, True
        indented = bool(text_words) and text_words[0][0] > desc_x0 + 8
        if indented and heading is None:
            held += [{"page": page_no, "number": t, "reason": "indented sub-row without a printed base name", "text": text}
                     for _, t in nums]
            last = None
            continue
        name = f"{heading} - {text}" if (heading and not code) else text
        if not name:
            held += [{"page": page_no, "number": t, "reason": "no description", "text": ""} for _, t in nums]
            last = None
            continue
        by_num = {}
        for c, t in nums:
            by_num.setdefault(t, []).append(c)
        last = {"desc": name, "nums": by_num, "page": page_no}
        rows.append(last)
    out = []
    for r in rows:
        for num, cols in r["nums"].items():
            out.append((r["page"], num, f"{r['desc']} (frame colour {' / '.join(cols)})"))
    return out, held


def header_a(words):
    """-> (y_bottom, table_x0, desc_x0, {colour: x_centre}) from pymupdf words, or None"""
    for w in words:
        if w[4] in ("Nr.", "No."):
            row = [v for v in words if abs(v[1] - w[1]) < 3 and v[0] > w[0]]
            if not row or row[0][4] != "Spare" and sorted(row)[0][4] != "Spare":
                continue
            sp = min((v for v in row if v[4] == "Spare"), key=lambda v: v[0])
            cols = {v[4].lower(): (v[0] + v[2]) / 2 for v in words
                    if v[4].lower() in COLOURS and -3 < v[1] - w[1] < 20 and v[0] > sp[2]}
            if len(cols) >= 2:
                ybot = max(v[3] for v in words if v[4].lower() in cols and -3 < v[1] - w[1] < 20)
                return ybot, w[0] - 4, sp[0], cols
    return None


def pass_a(page, page_no):
    words = [tuple(w[:5]) for w in page.get_text("words")]
    h = header_a(words)
    if not h:
        return None
    ybot, tx0, dx0, cols = h
    xmax = max(cols.values()) + 60
    body = [w for w in words if w[1] > ybot + 1 and tx0 <= w[0] and w[2] <= xmax]

    def col_of(x0, x1):
        xc = (x0 + x1) / 2
        best = min(cols.items(), key=lambda kv: abs(kv[1] - xc))
        return best[0] if abs(best[1] - xc) <= 45 else None

    grouped = []
    for w in sorted(body, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if grouped and abs(grouped[-1][0] - yc) <= 2.5:
            grouped[-1][1].append((w[0], w[2], w[4]))
        else:
            grouped.append([yc, [(w[0], w[2], w[4])]])
    lines = [(y, sorted(ws)) for y, ws in grouped]
    # the table ends at the first line that is more than 45 pt below the previous one
    kept = []
    for y, ws in lines:
        if kept and y - kept[-1][0] > 45:
            break
        kept.append((y, ws))
    return build_rows(kept, dx0, col_of, page_no)


def pass_b(pl_page, page_no):
    tl = pl_page.dedupe_chars().extract_text_lines(return_chars=True)
    # header from the text lines: a line starting "Nr." / "No." followed by "Spare parts"
    hdr = next((l for l in tl if re.match(r"^(Nr\.|No\.)\s+Spare parts", l["text"].strip())), None)
    if not hdr:
        return None

    def words_of(line):
        out, cur, prev = [], [], None
        for ch in line["chars"]:
            # extract_text_lines returns an expanded ligature ("fl") twice at the same x
            if prev is not None and ch["text"] == prev["text"] and abs(ch["x0"] - prev["x0"]) < 0.01:
                continue
            prev = ch
            if ch["text"].isspace() or (cur and ch["x0"] - cur[-1]["x1"] > 1.2):
                if cur:
                    out.append((cur[0]["x0"], cur[-1]["x1"], "".join(c["text"] for c in cur)))
                cur = [] if ch["text"].isspace() else [ch]
            else:
                cur.append(ch)
        if cur:
            out.append((cur[0]["x0"], cur[-1]["x1"], "".join(c["text"] for c in cur)))
        return out

    hw = words_of(hdr)
    sp_x0 = next(w[0] for w in hw if w[2] == "Spare")
    cols = {}
    for l in tl:
        if -3 < l["top"] - hdr["top"] < 20:
            for w in words_of(l):
                if w[2].lower() in COLOURS and w[0] > sp_x0 + 20:
                    cols[w[2].lower()] = (w[0] + w[1]) / 2
    if len(cols) < 2:
        return None
    ybot = max(l["bottom"] for l in tl if -3 < l["top"] - hdr["top"] < 20
               and any(w[2].lower() in cols for w in words_of(l)))
    order = sorted(cols.items(), key=lambda kv: kv[1])
    cuts = [(order[i][1] + order[i + 1][1]) / 2 for i in range(len(order) - 1)]
    left_edge = order[0][1] - min(45, cuts[0] - order[0][1])
    right_edge = order[-1][1] + min(45, order[-1][1] - cuts[-1])
    tx0 = hw[0][0] - 4

    def col_of(x0, x1):
        xc = (x0 + x1) / 2
        if xc < left_edge or xc > right_edge:
            return None
        for i, c in enumerate(cuts):
            if xc < c:
                return order[i][0]
        return order[-1][0]

    lines = []
    for l in sorted(tl, key=lambda l: l["top"]):
        if l["top"] <= ybot:
            continue
        ws = [w for w in words_of(l) if w[0] >= tx0 and w[1] <= right_edge + 15]
        if ws:
            yc = (l["top"] + l["bottom"]) / 2
            if lines and abs(lines[-1][0] - yc) <= 2.5:
                lines[-1] = (lines[-1][0], sorted(lines[-1][1] + ws))
            else:
                lines.append((yc, sorted(ws)))
    kept = []
    for y, ws in lines:
        if kept and y - kept[-1][0] > 45:
            break
        kept.append((y, ws))
    return build_rows(kept, sp_x0, col_of, page_no)


def main(pdf, outp, label):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    a_rows, b_rows, held, pages_read = [], [], [], []
    with pdfplumber.open(pdf) as pl:
        for i, page in enumerate(doc):
            ra = pass_a(page, i + 1)
            rb = pass_b(pl.pages[i], i + 1)
            if ra is None and rb is None:
                continue
            pages_read.append(i + 1)
            a, ha = ra or ([], [])
            b, hb = rb or ([], [])
            a_rows += a; b_rows += b
            held += ha + [h for h in hb if h not in ha]
    sb, sa = set(b_rows), set(a_rows)
    agree = [r for r in a_rows if r in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass A only)", "text": r[2]} for r in a_rows if r not in sb]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "text": r[2]} for r in b_rows if r not in sa]
    seen = {}
    for p, n, d in agree:
        seen.setdefault(n, set()).add(d)
    conflict = {n for n, ds in seen.items() if len(ds) > 1}
    held += [{"number": n, "reason": "number printed with two names", "text": " | ".join(sorted(seen[n]))} for n in sorted(conflict)]
    lines, done, k = [], set(), {}
    for p, n, d in agree:
        if n in conflict or n in done:
            continue
        done.add(n)
        k[p] = k.get(p, 0) + 1
        lines.append(f"{p}|{k[p]}|{n}|{d.replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": bool(agree) and len(agree) == len(a_rows) == len(b_rows),
           "pages_read": pages_read, "pass_a": len(a_rows), "pass_b": len(b_rows), "rows_agree": len(agree),
           "sections": {"0": f"{label}: Spare parts"}, "rows": "\n".join(lines), "held": held}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({k2: out[k2] for k2 in ("pages_read", "pass_a", "pass_b", "rows_agree", "agree")} | {"rows": len(lines),
                                                                                                          "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:])

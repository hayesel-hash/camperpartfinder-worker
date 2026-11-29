"""Reader for Roadmaster tow-bar "<MODEL> COMPONENTS" pages (Falcon All Terrain 852481-31 p11, Sterling All Terrain
853326-35 p12; InDesign, text layer): two text columns under a "description | part number" header, entries
"<callout> <description> ........ <part number>" with dotted leaders, descriptions over several lines, callout-less
sub-entries under an item ("driver's side ..... 910021-12 / passenger side ..... 910021-22"), "Qty N......" prefixes
(Sterling 7a-7g), italic "Note: ..." lines, and NOT SHOWN bullets ("• safety cable: / pair ..... 674 / each ..... 910676")
plus an "AVAILABLE OPTIONAL EQUIPMENT" block.

Both passes group words into lines per column (x < page middle = left) by baseline and assemble entries the same way:
  pass A: pymupdf words;  pass B: pdfplumber words (x_tolerance 1.5).
Only rows both passes give identically are kept.  Rules:
  - a line starting with a callout (1-2 digits + optional letter) or a bullet opens an entry; an all-capitals line
    (NOT SHOWN, AVAILABLE OPTIONAL EQUIPMENT) closes the open entry and is not a row;
  - the number is the last word of a line when a dotted leader precedes it (leader dots may be glued to it);
  - lines of an entry before its first number line are its head; a later number line in the same entry is a sub-entry
    whose description is the head + its own text;
  - "Note:" lines are skipped; a line that starts left of the description column inside an entry (Falcon item 6,
    "ludes two lock": the printed text frame is clipped) ends the head: the row keeps the lines above it and is
    flagged `clipped`;
  - lines after a number line that carry other numbers but no leader (Sterling 9 "(replaces obsolete three-part bushing
    kit 200680-00 (qty 1) and 654303 (qty 2)", "(an upgrade for 910029)") are reported as `notes`, never loaded.
usage: python3 -I roadmaster_components.py <pdf> <page> <out.json> "<document label>" """
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(?:[A-Z]\d{4,}|\d{3,}(?:-\d{1,3})?[A-Z]?)$")
CALLOUT = re.compile(r"^(\d{1,2}[a-z]?)$")
LEADER = re.compile(r"\.{3,}")
QTY = re.compile(r"^Qty\s*\d+\*?\s*")


def clean(s):
    s = LEADER.sub(" ", s)
    return " ".join(s.split())


def lines_from(words, mid, top_by_col):
    """words: (x0, y0, x1, y1, text) -> {col: [(yc, x0, [words...])]} sorted top to bottom."""
    cols = {0: [], 1: []}
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        c = 0 if (w[0] + w[2]) / 2 < mid else 1
        yc = (w[1] + w[3]) / 2
        if yc <= top_by_col[c]:
            continue
        L = cols[c]
        if L and abs(L[-1][0] - yc) < 2.5:
            L[-1][2].append(w)
        else:
            L.append([yc, w[0], [w]])
    for c in cols:
        for L in cols[c]:
            L[2].sort(key=lambda w: w[0])
            L[1] = L[2][0][0]
    return cols


def header_tops(words, mid):
    """Table top per column: the "description" header word that has a "number" word on its baseline (body text also
    says "part number", so a lone "number" is not the header)."""
    tops = {}
    for c in (0, 1):
        side = lambda w: ((w[0] + w[2]) / 2 < mid) == (c == 0)
        hs = [d for d in words if d[4] == "description" and side(d)
              and any(n[4] == "number" and side(n) and abs(n[1] - d[1]) < 2 and n[0] > d[2] for n in words)]
        tops[c] = max(d[3] for d in hs) if hs else 1e9
    return tops


def assemble(cols):
    """Entries -> rows.  An entry = opener line (callout / bullet / first line under a heading) + following lines."""
    entries, notes = [], []
    for c in (0, 1):
        desc_x = None
        for yc, x0, ws in cols[c]:
            t = [w[4] for w in ws]
            if CALLOUT.match(t[0]) and len(t) > 1:
                desc_x = ws[1][0]
                break
        cur, section = None, None
        for yc, x0, ws in cols[c]:
            toks = [w[4] for w in ws]
            text = " ".join(toks)
            if re.fullmatch(r"[A-Z][A-Z ]{3,}", text):
                cur, section = None, text
                continue
            if toks[0] == "Note:" or text.startswith("* "):
                continue
            opener = None
            if CALLOUT.match(toks[0]) and len(toks) > 1 and desc_x is not None and \
                    (ws[0][0] < desc_x - 3 or ws[1][0] - ws[0][2] >= 6):
                opener, toks, ws = toks[0], toks[1:], ws[1:]
            elif toks[0] in ("\u2022",):
                opener, toks, ws = "\u2022", toks[1:], ws[1:]
            elif cur is None and section:
                opener = "-"
            if opener:
                cur = {"callout": opener, "section": section, "head": [], "subs": [], "clip": False}
                entries.append(cur)
            if cur is None or not toks:
                continue
            tail = toks[-1]
            m = re.match(r"^(.*?)(\.{3,})([^.]+)$", tail)  # leader dots glued to the number (and to the word before)
            last = m.group(3) if m else tail
            lead_part = " ".join(toks[:-1]) + " " + (m.group(1) + " " + m.group(2) if m else "")
            if not opener and desc_x is not None and ws[0][0] < desc_x - 8 and not cur["subs"]:
                cur["clip"] = True  # text frame clipped: the printed line starts in the callout column
            if NUM.match(last) and LEADER.search(lead_part):
                own = QTY.sub("", clean(lead_part)).rstrip(".:").strip()
                cur["subs"].append((own, last, bool(re.match(r"^\.{3,}", toks[0]))))
                continue
            if cur["subs"]:
                if any(NUM.match(x.strip("()")) for x in toks):
                    notes.append({"after_callout": cur["callout"], "text": text})
                continue
            if not cur["clip"]:
                cur["head"].append(clean(" ".join(toks)))
    rows, clipped = [], []
    for e in entries:
        head = clean(" ".join(e["head"]))
        for own, num, leader_first in e["subs"]:
            if e["clip"]:
                desc = head  # the clipped line and everything after it in the head are left out
            elif len(e["subs"]) > 1 or (leader_first and head and own):
                desc = head.rstrip(":") + " - " + own if head else own
            else:
                desc = clean(head + " " + own)
            desc = desc.strip(" \u2014-;,")
            rows.append({"callout": e["callout"], "section": e["section"], "number": num, "description": desc, "clipped": e["clip"]})
            if e["clip"]:
                clipped.append(num)
    return rows, notes, clipped


def pass_a(page):
    W = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
    return W


def pass_b(pdf, pno):
    with pdfplumber.open(pdf) as d:
        p = d.pages[pno]
        return [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5, y_tolerance=2)]


def read(pdf, pno):
    doc = pymupdf.open(pdf)
    page = doc[pno]
    mid = page.rect.width / 2
    out = {}
    for tag, W in (("A", pass_a(page)), ("B", pass_b(pdf, pno))):
        cols = lines_from(W, mid, header_tops(W, mid))
        out[tag] = assemble(cols)
    return out, doc


def main(pdf, page_no, outp, label):
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    pno = int(page_no) - 1
    r, doc = read(pdf, pno)
    (ra, na, ca), (rb, nb, cb) = r["A"], r["B"]
    key = lambda x: (x["number"], x["description"], x["callout"])
    sa, sb = {key(x) for x in ra}, {key(x) for x in rb}
    agreed = [x for x in ra if key(x) in sb]
    seen, lines, dup = set(), [], []
    for x in agreed:
        if x["number"] in seen:
            dup.append(x["number"]); continue
        seen.add(x["number"])
        if CALLOUT.match(x["callout"]):
            where = f"item {x['callout']}"
        else:
            where = (x["section"] or "").lower().replace("not shown", "not shown in drawing")
        txt = x["description"] + f" ({label}, {where})"
        lines.append(f"{pno + 1}|{len(lines) + 1}|{x['number']}|{txt.replace('|', '/')}|0")
    text_nums = set(re.findall(r"(?<![\w-])([A-Z]?\d[\dA-Z-]{3,})(?![\w-])", doc[pno].get_text()))
    unread = sorted(t for t in text_nums if NUM.match(t) and len(re.sub(r"\D", "", t)) >= 4 and t not in seen)
    res = {"doc": sha, "pages": doc.page_count, "agree": bool(lines) and sa == sb, "only_a": sorted(sa - sb), "only_b": sorted(sb - sa),
           "notes": na, "clipped": ca, "unread_numbers": unread, "repeats": dup,
           "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("agree", "only_a", "only_b", "notes", "clipped", "unread_numbers", "repeats")}, ensure_ascii=False))
    print(res["rows"])


if __name__ == "__main__":
    main(*sys.argv[1:5])

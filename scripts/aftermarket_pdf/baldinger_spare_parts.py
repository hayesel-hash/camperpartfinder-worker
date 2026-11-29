"""Reader for the Baldinger (Baldinger AG, Switzerland) "Ersatzteilkatalog inkl. Explosionszeichnungen" (valid from
1.4.2026, Word for Microsoft 365, 71 pp): ruled tables "Pos | Bezeichnung | Trucknr" under exploded views of Baldinger's
own axles and lowering chassis (Ultra Light 1.13, 10'' / 13'' rigid and lowering axles BT16250, axle units), and
"Bild | Artikelbeschreibung | Art.Nr." tables in the accessory chapters (Elektromaterial, Aufbauzubehör, Sörensen, ...).

Only the axle / chassis chapters are read by default (pages before the TOC entry "Elektromaterial"): the accessory
chapters give Baldinger order numbers for other makers' products (Vignal lamps, Sörensen lifts, compressors), which
are seller numbers, not parts. Inside the axle chapters, a row whose description names another maker (AL-KO / ALKO,
Knott, BPW, Maxxis, Trailermaxx, Vignal, ...) is held: the number is Baldinger's order number for that maker's product.

  pass A: pymupdf Page.find_tables() cell text;
  pass B: pdfplumber Page.extract_tables() cell text (its own chars and ruling detection).
Rows are kept only when both passes give the same (page, Pos, number, description). A number cell holding several
numbers ("2672 / 5181", "2683 / 2680 / 2675") is held: which number belongs to which line of the description is a
layout question. The section is the TOC chapter the page falls in (TOC on page 1, "title ..... N").
Notes printed in a description ("Wird ersetzt durch 8104", "Bei Wechsel Achsweise ersetzen") stay in the description;
the old -> new pair itself belongs in the legacy-map lane, not here.

usage: python3 -I baldinger_spare_parts.py <pdf> <out.json> [first_page last_page]"""
import collections, hashlib, json, re, sys
import pdfplumber
import pymupdf

NUM = re.compile(r"^\d{3,5}$")
OTHER_MAKER = re.compile(r"\b(AL-?KO|ALKO|KNOTT|BPW|Maxxis|TRAILERMAXX|Trailermaxx|Vignal|S[öo]rensen|Asp[öo]ck|Hella|Jokon|"
                         r"Schlegl|Nieper|WAP|Peitz|Winterhoff|Michelin|Continental)\b", re.I)
TOC = re.compile(r"^(.+?)\s*\.{3,}\s*(\d{1,3})\s*$")


def clean(s):
    return " ".join((s or "").replace("­", "").split())


def toc_sections(doc):
    out = []
    for line in doc[0].get_text().splitlines():
        m = TOC.match(line.strip())
        if m:
            out.append((int(m.group(2)), clean(m.group(1))))
    return sorted(out)


def section_of(toc, page_no):
    cur = None
    for start, title in toc:
        if start <= page_no:
            cur = title
    return cur


def footnote_marks(page):
    """(word, digits) for every superscript footnote reference printed right after a word ("Bremssattel" + "9")."""
    out = set()
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = l["spans"]
            for i, s in enumerate(sp):
                if i and (s["flags"] & 1) and s["text"].strip().isdigit():
                    prev = sp[i - 1]["text"].split()
                    if prev:
                        out.add((prev[-1], s["text"].strip()))
    return out


def strip_marks(desc, marks):
    for w, d in marks:
        desc = re.sub(r"(?<!\S)%s%s(?=\s|$)" % (re.escape(w), d), w, desc)
    return desc


def norm_rows(table_rows):
    """table rows (lists of cell strings or None) -> (pos, number_cell, description) for rows with a number cell."""
    out = []
    for r in table_rows:
        cells = [(c or "") for c in r]
        if len(cells) < 3:
            continue
        pos = clean(cells[0]); numcell = cells[-1].strip()
        desc = clean(" ".join(c for c in cells[1:-1] if clean(c)))
        if pos.lower() in ("pos", "bild") or desc.lower().startswith(("bezeichnung", "artikelbeschreibung")):
            continue
        if not numcell:
            continue
        out.append((pos, numcell, desc))
    return out


def read(pdf, first=None, last=None):
    doc = pymupdf.open(pdf)
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    toc = toc_sections(doc)
    if last is None:
        stop = [s for s, t in toc if t.lower().startswith("elektromaterial")]
        last = (stop[0] - 1) if stop else doc.page_count
    first = first or 2
    pl = pdfplumber.open(pdf)
    rows, held, unread, diffs = [], [], [], []
    sections, skey = {}, {}
    for pno in range(first, last + 1):
        a = []
        for t in doc[pno - 1].find_tables().tables:
            a += norm_rows(t.extract())
        b = []
        for t in pl.pages[pno - 1].extract_tables():
            b += norm_rows(t)
        ca, cb = collections.Counter(a), collections.Counter(b)
        for k in (ca - cb):
            diffs.append({"page": pno, "pass": "A only", "row": k})
        for k in (cb - ca):
            diffs.append({"page": pno, "pass": "B only", "row": k})
        both = ca & cb
        sec = section_of(toc, pno) or "Ersatzteilkatalog"
        marks = footnote_marks(doc[pno - 1])
        for (pos, numcell, desc) in a:
            if both[(pos, numcell, desc)] <= 0:
                continue
            both[(pos, numcell, desc)] -= 1
            nums = [x for x in re.split(r"[\s/]+", numcell) if x]
            if len(nums) != 1:
                held.append({"page": pno, "pos": pos, "numbers": nums, "description": desc,
                             "why": "several numbers in one cell"})
                continue
            n = nums[0]
            if not NUM.match(n):
                unread.append({"page": pno, "pos": pos, "as_printed": numcell, "description": desc})
                continue
            if not desc:
                held.append({"page": pno, "pos": pos, "numbers": [n], "description": desc, "why": "no description"})
                continue
            m = OTHER_MAKER.search(desc)
            if m:
                held.append({"page": pno, "pos": pos, "numbers": [n], "description": desc,
                             "why": "description names another maker (%s): Baldinger order number for that product" % m.group(1)})
                continue
            desc = strip_marks(desc, marks)
            if sec not in skey:
                skey[sec] = str(len(skey)); sections[skey[sec]] = sec
            label = desc + (" (Pos %s)" % pos if pos and pos != "-" else "")
            rows.append((pno, n, label.replace("|", "/"), skey[sec]))
    seen = collections.Counter(n for _, n, _, _ in rows)
    lines = []
    for i, (pno, n, label, k) in enumerate(rows, 1):
        lines.append("%d|%d|%s|%s|%s" % (pno, i, n, label, k))
    return {"doc": sha, "pages": doc.page_count, "first": first, "last": last, "agree": True, "all_rows_agree": not diffs,
            "numbers": len(rows), "distinct_numbers": len(seen), "repeats": sum(v - 1 for v in seen.values()),
            "held": held, "unread": unread, "diffs": diffs, "sections": sections, "rows": "\n".join(lines)}


if __name__ == "__main__":
    a = sys.argv
    out = read(a[1], int(a[3]) if len(a) > 3 else None, int(a[4]) if len(a) > 4 else None)
    json.dump(out, open(a[2], "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if not isinstance(v, (list, str)) else len(v)) for k, v in out.items() if k != "sections"}))

"""Two-pass reader for the older Eberspächer 4-language "Ersatzteilliste / Parts list / Reservdelar / Pièces de rechange"
(Airtronic / Airtronic M, Hydronic, D1LC / D3LC ... ; many are Butler Technik copies with "www.butlertechnik.com" stamped
on every page).

Table pages (header row "Bild-Nr. | Stückzahl pro Gerät | Stückzahl pro VE | Benennung | Bestell-Nr. | Geräte / Heater"):
  Bild-Nr. (item; "4*" = footnoted item) | qty per heater | qty per pack | designation block in four languages stacked
  DE / EN / SV / FR (the German line may wrap) | optional variant cell (12 V / 24 V / 12 Volt) | order number(s), one
  per line, printed with spaces | one dot column per heater (applicability is NOT stored).
  An item may carry several order numbers (one per heater family / voltage); each number sits on its own baseline next
  to whichever language line happens to be there, so numbers and designation lines are read as two separate columns.

English-only prints (no "Benennung" anywhere: "Item No. | Number of units per device | Designation | Order no. | For
device") take the whole designation block. Newer prints already use the dotted form (25.2652.99.5000) and are kept as printed.

Numbers: Larry's 27 Nov decision, Eberspächer's own dotted form: 12 digits "25 2069 99 06 00" -> 25.2069.99.0600,
8 digits "103 10 348" -> 103.10.348. The printed form is kept in the row text ("(printed 25 2069 99 06 00)").

English designation = the 2nd of the four language lines after joining wrapped lines (a line that starts lower-case,
with a thread / size / DIN spec, or follows a line ending in "," "-" "/" continues the line above). A line starting "(" continues
the line above. "Pipe / Rör / Collier" on one line under the German line = EN / SV / FR. An item whose block does not come out as exactly four lines,
or whose English line has German / Swedish letters, is reported as `unresolved` and not loaded.
A voltage at the end of the German line ("Verbrennungsluftgebläse 12 V") is the variant when the item has one number.

Pass A: pymupdf characters (rawdict) joined into phrases by gap. Pass B: pdfplumber words joined into phrases by gap. Both feed the same
item builder; only rows both passes produce identically are kept, and a number on any row the passes read differently is
not loaded at all (listed in `diffs`; e.g. a long German line running into the variant cell: "drehbar Ø 60"). A number printed under two different names is not
loaded (`conflicts`).
usage: python3 -I eberspaecher_ersatzteilliste.py <pdf> <out.json> "<section label>"
"""
import hashlib, json, re, sys
import pdfplumber, pymupdf

NUMRE = r"\d{2} \d{4} \d{2} \d{2} \d{2}|\d{3} \d{2} \d{3}|\d{2}\.\d{4}\.\d{2}\.\d{4}|\d{3}\.\d{2}\.\d{3}"
NUM_END = re.compile(r"^(.*?)\s*(" + NUMRE + r")$")
REF = re.compile(r"^(?:\d{1,3}[a-z]?\*{0,3}|–)$")
VOLT_END = re.compile(r"\s+(\d{1,2}\s?V(?:olt)?)$")
CONT = re.compile(r"^(?:[a-zäöüåéè(]|[A-Z] ?\d|Ø|DIN\b|\d)")
CONT_WORDS = {"mit", "und", "für", "ohne", "inkl.", "bzw.", "oder", "zur", "zum", "zu", "von", "aus"}
HEATERS = re.compile(r"^\d{2} \d{4}(?:\s*/\s*\d{2} \d{4})+$")
FOREIGN = re.compile(r"[äöüßåÄÖÜÅ]")
LIG = {"ﬁ": "fi", "ﬂ": "fl"}


def sp(s):
    s = s.replace("­", "")
    for k, v in LIG.items():
        s = re.sub(k + r" ?(?=[a-zäöüå])", v, s).replace(k, v)
    return " ".join(s.split())


def short_var(v):
    return sp(re.sub(r"(\d)\s?Volt\b", r"\1 V", v))


def dotted(printed):
    if "." in printed:              # already printed in the dotted form (newer lists)
        return printed
    p = printed.split()
    if len(p) == 5:
        return f"{p[0]}.{p[1]}.{p[2]}.{p[3]}{p[4]}"
    return ".".join(p)


def page_columns(lines):
    """lines: [(y, [(x0, text)])] -> header geometry or None.

    Keyed on the English header line ("Fig. No. | ... | Designation | Order No. | For heater / Aggregat / Appareil"):
    some prints lose the capitals B / N in pdfplumber ("ild-r.", "enennung"), the English header survives in both passes."""
    for y, ph in lines:
        dxs = [x for x, t in ph if t.startswith("Designation")]
        if not dxs:
            continue
        dx = dxs[0]
        if not any(t.startswith("Order") for x, t in ph if x > dx):
            continue
        last_x, last_t = ph[-1]
        if last_x < dx + 150 or last_t.startswith("Order"):
            return None
        return {"bx": ph[0][0], "dx": dx, "gx": last_x, "hy": y}
    return None


def build_items(lines, cols, page_h):
    items, cur, last_y = [], None, None
    for y, ph in lines:
        if y <= cols["hy"] + 1 or y > page_h - 30:
            continue
        ph = [(x, t) for x, t in ph if x < cols["gx"] - 3 and t not in ("•", "")]
        if not ph:
            continue
        refc = [t for x, t in ph if x < cols["bx"] + 20]
        rest = [(x, t) for x, t in ph if x >= cols["dx"] - 3]
        if refc:
            r = sp(" ".join(refc))
            if REF.match(r):
                cur = {"ref": r, "y": y, "lines": [], "nums": []}
                items.append(cur)
            else:                       # footnote / figure heading in the item column ends the item
                cur = None
                last_y = y
                continue
        elif cur is not None and last_y is not None and y - last_y > 15 and rest:
            cur = {"ref": "", "y": y, "lines": [], "nums": []}
            items.append(cur)
        last_y = y
        if cur is None or not rest:
            continue
        var = None
        for x, t in rest:
            t = sp(t)
            m = NUM_END.match(t)
            if x < cols["dx"] + 40 and HEATERS.match(t):   # "25 1861 / 25 1862 / ..." heater list beside a number
                var = "for heaters " + re.sub(r"\s*/\s*", " / ", t)
            elif x < cols["dx"] + 40:          # designation column (a number may follow in the same phrase)
                if m:
                    if m.group(1).strip():
                        cur["lines"].append((y, m.group(1).strip()))
                    cur["nums"].append({"y": y, "printed": m.group(2), "var": var}); var = None
                else:
                    cur["lines"].append((y, t))
            elif m:                           # variant cell (12 V, 0,6 m, Ø 60 ...) then the number
                pre = m.group(1).strip()
                cur["nums"].append({"y": y, "printed": m.group(2), "var": pre or var}); var = None
            else:
                var = t if var is None else var + " " + t
        if var is not None:                   # a variant cell with no number on its baseline
            cur.setdefault("stray", []).append(var)
    return items


def resolve(item, en_only=False):
    raw = [t for _, t in sorted(item["lines"])]
    if en_only:                     # English-only print: the whole block is the designation
        en = sp(" ".join(raw))
        return ({"de": en, "en": en}, [en]) if en and not FOREIGN.search(en) else (None, raw)
    merged = []
    for t in raw:
        prev_last = merged[-1].split()[-1] if merged else ""
        if merged and (CONT.match(t) or merged[-1].endswith((",", "-", "/")) or prev_last in CONT_WORDS):
            merged[-1] = sp(merged[-1] + " " + t)
        else:
            merged.append(t)
    if len(merged) == 2 and merged[1].count(" / ") == 2:     # compact "Pipe / Rör / Collier" (EN / SV / FR on one line)
        en = merged[1].split(" / ")[0]
    elif len(merged) == 4:
        en = merged[1]
    else:
        return None, merged
    if FOREIGN.search(en):
        return None, merged
    return {"de": merged[0], "en": en}, merged


def rows_for(page_no, lines, page_h, en_only=False):
    cols = page_columns(lines)
    if cols is None:
        return None, [], []
    out, unresolved = [], []
    for it in build_items(lines, cols, page_h):
        if not it["nums"]:
            if it["lines"]:
                unresolved.append({"page": page_no, "ref": it["ref"], "why": "no number", "lines": [t for _, t in it["lines"]]})
            continue
        if it.get("stray"):
            unresolved.append({"page": page_no, "ref": it["ref"], "why": "variant cell without a number",
                               "stray": it["stray"], "numbers": [n["printed"] for n in it["nums"]]})
            continue
        lang, merged = resolve(it, en_only)
        if lang is None:
            unresolved.append({"page": page_no, "ref": it["ref"], "why": "language lines", "lines": merged,
                               "numbers": [n["printed"] for n in it["nums"]]})
            continue
        dv = VOLT_END.search(lang["de"])
        for n in it["nums"]:
            var = n["var"]
            if var is None and dv and len(it["nums"]) == 1:
                var = dv.group(1)
            en = re.sub(r"\s*\*$", "", lang["en"]).strip()
            out.append({"ref": it["ref"], "en": en, "var": short_var(var) if var else "", "printed": n["printed"]})
    return cols, out, unresolved


def lines_a(page):
    """pymupdf characters (rawdict) joined into phrases: a gap of more than 6.5 pt between two non-blank characters of a span
    starts a new phrase. Some prints put a whole table row in one span ("1 1 1 Mantel 25 1922 01 01 01 • •", InDesign 1.5)
    or separate cells by tabs inside a span; character positions split both correctly."""
    spans = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                cur, prev = None, None
                for ch in s["chars"]:
                    c = ch["c"]
                    if not c.strip():
                        if cur is not None:
                            cur[2] += " "
                        continue
                    x0, x1 = ch["bbox"][0], ch["bbox"][2]
                    if cur is None or (prev is not None and x0 - prev > 6.5):
                        if cur is not None:
                            spans.append(tuple(cur))
                        cur = [s["bbox"][3], x0, ""]
                    cur[2] += c
                    prev = x1
                if cur is not None:
                    spans.append(tuple(cur))
    return group(spans)


def group(spans):
    spans.sort(key=lambda s: (s[0], s[1]))
    lines = []
    for y, x, t in spans:
        if lines and abs(lines[-1][0] - y) < 2.0:
            lines[-1][1].append((x, t))
        else:
            lines.append([y, [(x, t)]])
    out = []
    for y, ph in lines:
        ph.sort()
        merged = []
        for x, t in ph:
            t2 = sp(t)
            if not t2:
                continue
            merged.append((x, t2))
        out.append((y, merged))
    return out


def lines_b(ppage, crop_dy=0.0, crop_dx=0.0):
    ws = ppage.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
    spans = []
    rows = {}
    for w in ws:
        if w["x0"] < 0 or w["x1"] > float(ppage.width):   # objects drawn off the page (C016 p5 has a shifted copy)
            continue
        rows.setdefault(round(w["bottom"]), []).append(w)
    keys = sorted(rows)
    merged_rows = []
    for k in keys:
        if merged_rows and k - merged_rows[-1][0] < 2:
            merged_rows[-1][1].extend(rows[k])
        else:
            merged_rows.append([k, list(rows[k])])
    for k, row in merged_rows:
        row.sort(key=lambda w: w["x0"])
        cur = None
        for w in row:
            if cur and w["x0"] - cur["x1"] <= 6.5 and w["text"] != "•" and cur["text"] != "•":
                cur["text"] += " " + w["text"]; cur["x1"] = w["x1"]
            else:
                if cur:
                    spans.append((k, cur["x0"], cur["text"]))
                cur = {"x0": w["x0"], "x1": w["x1"], "text": w["text"]}
        if cur:
            spans.append((k, cur["x0"], cur["text"]))
    return group(spans)


def ocr_page_text(page, dpi=400):
    """tesseract text of the page image (400 dpi, German + English models) - for --pass-b=ocr-confirm"""
    import os, subprocess, tempfile
    f = os.path.join(tempfile.mkdtemp(), "p.png")
    page.get_pixmap(dpi=dpi).save(f)
    return subprocess.run(["tesseract", f, "-", "--psm", "6", "-l", "deu+eng"], capture_output=True, text=True).stdout


def ocr_confirmed(r, ocr):
    """a pass-A row counts as read from the page image when the image text holds its order number (digits and dots only,
    spaces ignored: tesseract drops the digit-group spaces) and its English designation (letters only, case ignored)"""
    digits = re.sub(r"[^0-9.]", "", ocr)
    letters = re.sub(r"[^a-z]", "", ocr.casefold())
    num = re.sub(r"[^0-9.]", "", r["printed"])
    en = re.sub(r"[^a-z]", "", r["en"].casefold())
    var = re.sub(r"[^0-9]", "", r["var"])
    return num in digits and en in letters and (not var or var in re.sub(r"[^0-9]", "", ocr))


def name(r):
    # the variant is not repeated when the English designation already ends with it ("Water pump, 12 V" + "12 V", C032)
    dup = r["var"] and r["en"].replace(" ", "").endswith(r["var"].replace(" ", ""))
    d = r["en"] + (", " + r["var"] if r["var"] and not dup else "")
    return f"{d} (printed {r['printed']})"


def main(pdf, outp, section):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, problems, table_pages, unread = [], [], [], [], []
    en_only = not any("Benennung" in pg.get_text() for pg in d)
    key = lambda r: (r["ref"], r["printed"], r["en"].casefold().replace(" ", ""), r["var"].replace(" ", ""))
    for i in range(d.page_count):
        pa, pb = d[i], pl.pages[i]
        ca, a, pa_prob = rows_for(i + 1, lines_a(pa), pa.rect.height, en_only)
        if PASS_B == "ocr-confirm":
            # pdfplumber loses letters on some prints (C015 / C023 / C034): pass B = the pass-A rows whose number and
            # English designation are both found in tesseract text of the 400 dpi page image; the rest are not loaded
            cb, b, pb_prob = ca, [], []
            if ca is not None and a:
                ocr = ocr_page_text(pa)
                b = [r for r in a if ocr_confirmed(r, ocr)]
        else:
            cb, b, pb_prob = rows_for(i + 1, lines_b(pb), float(pb.height), en_only)
        if ca is None and cb is None:
            continue
        table_pages.append(i + 1)
        ka, kb = [key(r) for r in a], [key(r) for r in b]
        if sorted(ka) != sorted(kb):
            diffs.append({"page": i + 1, "only_a": [r for r in a if key(r) not in kb], "only_b": [r for r in b if key(r) not in ka]})
        keep += [(i + 1, r) for r in a if key(r) in kb]
        problems += pa_prob
        seen = {r["printed"] for r in a} | {r["printed"] for r in b}
        seen |= {n for p in pa_prob for n in p.get("numbers", [])}
        txt = " ".join(pa.get_text().replace("\t", " ").split())
        for m in re.finditer(r"(?<![\d.])(" + NUMRE + r")(?![\d.])", txt):
            if m.group(1) not in seen:
                unread.append({"page": i + 1, "printed": m.group(1)})
    # a number on a row the passes read differently is not loaded at all (reported in diffs)
    dropped = {r["printed"] for df in diffs for r in df["only_a"] + df["only_b"]}
    keep = [(p, r) for p, r in keep if r["printed"] not in dropped]
    names = {}
    for p, r in keep:
        names.setdefault(dotted(r["printed"]), set()).add(name(r).split(" (printed")[0].casefold())
    conflict = {n for n, v in names.items() if len(v) > 1}
    lines, seen, per_page = [], set(), {}
    for p, r in keep:
        num = dotted(r["printed"])
        if num in conflict or num in seen:
            continue
        seen.add(num)
        per_page[p] = per_page.get(p, 0) + 1
        lines.append(f"{p}|{per_page[p]}|{num}|{name(r).replace('|', '/')}|0")
    out = {"doc": sha, "pages": d.page_count, "table_pages": table_pages, "agree": bool(lines), "diffs": diffs,
           "rows_total": len(keep), "numbers": len(seen), "sections": {"0": section}, "rows": "\n".join(lines),
           "conflicts": [{"number": n, "names": sorted(names[n])} for n in sorted(conflict)], "problems": problems,
           "unread": unread}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "table_pages": table_pages, "agree": out["agree"], "rows": len(keep),
                      "numbers": len(seen), "diffs": diffs[:2], "conflicts": out["conflicts"][:5],
                      "problems": len(problems), "unread": unread[:12]}, ensure_ascii=False)[:6000])


PASS_B = "pdfplumber"
if __name__ == "__main__":
    # optional 4th argument "--pass-b=ocr-confirm": second check from the page image instead of pdfplumber (see main)
    if len(sys.argv) > 4 and sys.argv[4] == "--pass-b=ocr-confirm":
        PASS_B = "ocr-confirm"
    main(sys.argv[1], sys.argv[2], sys.argv[3])

"""Two-pass reader for the Dometic B2B / Dealer Catalogue 2026 (EMEA) "Product | Ref. No." tables.

Each product page ends with a small table: a bold header row "Product" / "Ref. No." (or "PRODUCT" / "REF. NO."),
then one row per item: product name (+ wrapped description lines) in the left column and Dometic's 10-digit
item number (96xxxxxxxx / 91xxxxxxxx / 95xxxxxxxx) in the right column, vertically centred on its cell. Bold lines
inside a table ("/ Optional extras", "/ Accessories") are sub-headings, never descriptions.

Pass A: pymupdf text lines in CONTENT-STREAM order: product-column lines accumulate until the number line of the
same table closes the row. Pass B: pdfplumber word boxes by GEOMETRY: each product-column line goes to the number
whose vertical centre is nearest (at most 18 pt away, never across a bold sub-heading, rejected when two numbers
are within 3 pt of each other's distance). Only rows on which both passes give the same number and description
are loaded; every other 10-digit Dometic-style number on the page is reported as unread. A number printed with
two different descriptions is not loaded.
usage: python3 -I dometic_b2b_ref_tables.py <pdf> <out.json> "<section prefix>" [comma-separated numbers to leave out,
       e.g. numbers printed with different descriptions in another split of the same catalogue]"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM = re.compile(r"^9[0-9]{9}$")
ANY = re.compile(r"(?<![0-9])9[0-9]{9}(?![0-9])")


def is_bold(font):
    return any(k in font for k in ("SemiBold", "Bold", "Semibold", "Medium"))


def norm(s):
    s = re.sub("[\x00-\x08\x0b-\x1f\u2022\u25cf\uf0b7]", " ", s)
    return " ".join(s.replace("\u00a0", " ").replace("\t", " ").split())


MINSIZE = 5.5   # footnote superscripts (MB Atego 1, 3) are ~4 pt; table text is 7 pt
DIMS = re.compile(r"^[0-9 .,]+$")  # dimension callouts of drawings that overlap the product column


def headers(lines):
    """lines: [(x0, y0, x1, y1, text, bold)] -> [(y, x_prod, x_ref)] header rows."""
    hs = []
    for a in lines:
        if a[4].casefold() != "product" or not a[5]:
            continue
        for b in lines:
            if b[4].casefold().rstrip(".") in ("ref. no", "ref no") and b[5] and abs(b[1] - a[1]) < 2 and b[0] > a[0] + 40:
                hs.append((a[1], a[0], b[0]))
    return hs


def table_of(hs, x0, y0):
    """the header whose column band holds x0 and sits nearest above y0; -> (index, column) or None"""
    best = None
    for k, (hy, xp, xr) in enumerate(hs):
        if y0 <= hy + 2:
            continue
        if xp - 3 <= x0 < xr - 3:
            col = "p"
        elif xr - 3 <= x0 <= xr + 70:
            col = "r"
        else:
            continue
        if best is None or hy > hs[best[0]][0]:
            best = (k, col)
    return best


def pass_a(page):
    L = []
    for b in page.get_text("dict")["blocks"]:  # content order (no sort)
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > 0.01:
                continue  # rotated edge text ("Contents, specifications ... subject to change")
            sp = [s for s in l["spans"] if s["size"] >= MINSIZE]
            t = norm("".join(s["text"] for s in sp))
            if not t or (DIMS.match(t) and not NUM.match(t)):
                continue
            sps = [s for s in sp if s["text"].strip()]
            # sub-heading: an all-bold line, or a line opening with a bold "/ ..." span ("/ Accessories (required) Vehicle-...")
            bold = all(is_bold(s["font"]) for s in sps) or (is_bold(sps[0]["font"]) and t.startswith("/"))
            x0, y0, x1, y1 = l["bbox"]
            L.append((x0, y0, x1, y1, t, bold))
    hs = headers(L)
    acc, sub, rows, unread = {}, {}, [], []
    for x0, y0, x1, y1, t, bold in L:
        tb = table_of(hs, x0, y0)
        if tb is None:
            continue
        k, col = tb
        if abs(y0 - hs[k][0]) < 2:
            continue  # the header row itself
        c = 0.5 * (y0 + y1)
        if col == "p":
            if bold:
                sub[k] = t; acc[k] = []
            elif sub.get(k, "").count("(") > sub.get(k, "").count(")"):
                sub[k] += " " + t  # wrapped sub-heading ("... (covering frames, seals," / "connection cable, ...)")
            else:
                acc.setdefault(k, []).append((c, t))
        else:
            # lines far from the number (page notes printed earlier in the content stream) are not in its cell
            near = [x for yc, x in acc.get(k, []) if abs(yc - c) <= 25]
            if NUM.match(t) and near:
                rows.append((t, norm(" ".join(near)), sub.get(k, "")))
            else:
                unread.append(t)
            acc[k] = []
    return rows, unread, len(hs)


def pass_b(pp):
    pp = pp.filter(lambda o: o.get("object_type") != "char" or (o.get("size", 0) >= MINSIZE and o.get("upright", True)))
    W = pp.extract_words(extra_attrs=["fontname"], x_tolerance=1.5, keep_blank_chars=False)
    # words -> lines (same top within 1.5 pt and same column decided later)
    W = sorted(W, key=lambda w: (round(w["top"], 0), w["x0"]))
    lines = []
    for w in W:
        for ln in lines:
            if abs(ln["top"] - w["top"]) < 1.5 and w["x0"] - ln["x1"] < 12 and w["x0"] >= ln["x0"]:
                ln["words"].append(w); ln["x1"] = w["x1"]; ln["bottom"] = max(ln["bottom"], w["bottom"]); break
        else:
            lines.append({"top": w["top"], "bottom": w["bottom"], "x0": w["x0"], "x1": w["x1"], "words": [w]})
    L = []
    for ln in lines:
        t = norm(" ".join(w["text"] for w in ln["words"]))
        if not t or (DIMS.match(t) and not NUM.match(t)):
            continue
        bold = all(is_bold(w["fontname"]) for w in ln["words"]) or (is_bold(ln["words"][0]["fontname"]) and t.startswith("/"))
        L.append((ln["x0"], ln["top"], ln["x1"], ln["bottom"], t, bold))
    hs = headers(L)
    per = {}
    for ln in L:
        tb = table_of(hs, ln[0], ln[1])
        if tb is None or abs(ln[1] - hs[tb[0]][0]) < 2:
            continue
        per.setdefault(tb[0], {"p": [], "r": []})[tb[1]].append(ln)
    rows, unread = [], []
    for k, cols in per.items():
        nums = [(0.5 * (l[1] + l[3]), l[4]) for l in cols["r"] if NUM.match(l[4])]
        unread += [l[4] for l in cols["r"] if not NUM.match(l[4])]
        # wrapped sub-heading lines: regular lines right after a sub-heading whose bracket is still open
        plines, open_sub = [], None
        for l in sorted(cols["p"], key=lambda l: l[1]):
            if l[5]:
                open_sub = l if l[4].count("(") > l[4].count(")") else None
                plines.append(l)
            elif open_sub is not None:
                t = open_sub[4] + " " + l[4]
                plines[plines.index(open_sub)] = open_sub = (open_sub[0], open_sub[1], open_sub[2], l[3], t, True)
                if t.count("(") <= t.count(")"):
                    open_sub = None
            else:
                plines.append(l)
        cols["p"] = plines
        bolds = sorted(0.5 * (l[1] + l[3]) for l in cols["p"] if l[5])
        desc = {i: [] for i in range(len(nums))}
        subs = {}
        for l in cols["p"]:
            c = 0.5 * (l[1] + l[3])
            if l[5]:
                continue
            ds = sorted((abs(c - yc), i) for i, (yc, _) in enumerate(nums))
            if not ds or ds[0][0] > 18 or (len(ds) > 1 and ds[1][0] - ds[0][0] < 3):
                continue
            i = ds[0][1]; yc = nums[i][0]
            if any(min(c, yc) < b < max(c, yc) for b in bolds):
                continue
            desc[i].append((l[1], l[4]))
        for i, (yc, n) in enumerate(nums):
            above = [b for b in bolds if b < yc]
            sub = ""
            if above:
                bl = [l for l in cols["p"] if l[5] and abs(0.5 * (l[1] + l[3]) - above[-1]) < 0.01]
                sub = bl[0][4] if bl else ""
            if desc[i]:
                rows.append((n, norm(" ".join(t for _, t in sorted(desc[i]))), sub))
    return rows, unread, len(hs)


def page_heading(page):
    best = (0, "")
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > 0.01:
                continue
            for sp in l["spans"]:
                t = norm(sp["text"])
                if len(t) >= 4 and sp["size"] > best[0] + 0.5 and not t.upper().startswith("DOMETIC.COM"):
                    best = (sp["size"], norm("".join(x["text"] for x in l["spans"])))
    return best[1]


def printed_page(page):
    for l in page.get_text().splitlines():
        m = re.match(r"^\s*(?:DOMETIC\.COM\s*[—\-]\s*(\d{1,3})|(\d{1,3})\s*[—\-]\s*DOMETIC\.COM)\s*$", l)
        if m:
            return m.group(1) or m.group(2)
    return None


def main(pdf, outp, prefix):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    keep, diffs, unread_all = [], [], []
    key = lambda r: (r[0], "".join(r[1].split()).casefold())
    for i, p in enumerate(d):
        ra, ua, ha = pass_a(p)
        rb, ub, hb = pass_b(pl.pages[i])
        ka, kb = {key(r) for r in ra}, {key(r) for r in rb}
        if ka != kb or ha != hb:
            diffs.append({"page": i + 1, "headers": [ha, hb], "only_a": [r for r in ra if key(r) not in kb],
                          "only_b": [r for r in rb if key(r) not in ka]})
        pp = printed_page(p); hd = page_heading(p)
        got = set()
        for r in ra:
            if key(r) in kb:
                keep.append((i + 1, pp, r, hd)); got.add(r[0])
        for n in sorted(set(ANY.findall(p.get_text())) - got):
            unread_all.append({"page": i + 1, "number": n})
    names = {}
    for _, _, r, _ in keep:
        names.setdefault(r[0], set()).add("".join(r[1].split()).casefold())
    conflict = {n for n, v in names.items() if len(v) > 1}
    # one printed name for two different numbers on one page ("Extension cable 5 m" in two product columns): the column
    # context that tells them apart is not in the row, so neither is loaded
    byname = {}
    for pg, _, r, _ in keep:
        byname.setdefault((pg, "".join(r[1].split()).casefold()), set()).add(r[0])
    same_name = {n for v in byname.values() if len(v) > 1 for n in v}
    exclude = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
    conflict |= same_name | exclude
    labels, lines, seen, per_page = [], [], set(), {}
    for pg, pp, r, hd in keep:
        if r[0] in conflict or r[0] in seen:
            continue
        seen.add(r[0])
        lab = f"{prefix}, printed p {pp}" if pp else f"{prefix}, pdf p {pg}"
        if hd:
            lab += f", {hd}"
        if r[2]:
            lab += f": {r[2].lstrip('/ ').strip()}"
        if lab not in labels:
            labels.append(lab)
        per_page[pg] = per_page.get(pg, 0) + 1
        lines.append(f"{pg}|{per_page[pg]}|{r[0]}|{r[1].replace('|', '/')}|{labels.index(lab)}")
    unread_left = [u for u in unread_all if u["number"] not in seen]
    out = {"doc": sha, "pages": d.page_count, "agree": bool(lines), "page_diffs": diffs, "rows_total": len(keep),
           "numbers": len(seen), "sections": {str(k): v for k, v in enumerate(labels)}, "rows": "\n".join(lines),
           "conflicts": [{"number": n, "descs": sorted(names.get(n, []))} for n in sorted(conflict)],
           "same_name": sorted(same_name), "unread": unread_left}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "rows": len(keep), "numbers": len(seen), "pages_with_diffs": len(diffs),
                      "conflicts": len(conflict), "same_name": len(same_name), "unread": len(unread_left)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

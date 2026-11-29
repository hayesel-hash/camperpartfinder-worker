"""Two-pass reader for the Lippert 2023 retail catalogue ("2023 CATALOG", 432-LIPPERT / LIPPERT.COM footer; ChatGPT split
"Lippert_OEM_catalogue - pp NNN-MMM"). Product pages carry shaded tables whose header row starts with a part-number
column ("Part #", "Item # | Part #", colour columns "White # | Black #", pack columns "Part # | 10-Pack #") followed by a
Description column or by attribute columns (Axle Capacity, Size, Includes ...).

Pass A: pymupdf find_tables() cell text. Pass B: pdfplumber words inside each pass-A cell box (a second text
extraction over the same table geometry, as in wfco_crossref_sheet.py). A row is kept only when both passes give the
same text (spaces ignored) for the number cell and for every cell used in the description.

Description = the Description cell, or, when the table has none, the product heading (DINOT-Black >= 17 pt lines
nearest above the table that overlap it horizontally); the other cells are kept as "Header: value" attributes; a colour /
pack column label is appended ("(black)", "(10-pack)"). Columns of other numbering systems are never part columns:
"Industry #", "Industry Standard", "Bearing Kit #", "Stabilization Bar #" stay attributes. A number printed with two
different descriptions is not loaded ("conflicts"). Tables with no header row of this kind (continuation tables,
vehicle fit charts "Make / Model | Years | Part#") are not read.

Lippert Europe "2026 CATALOG" (OEM caravan components, Michael's batch 5; `--eu2026`): same table design, but product
headings are DINOT-Bold 26 pt (the DINOT-Black 35 pt lines are section banners such as "ACCESSORIES" and are not
headings) with a DINOT-Bold 15 pt subtitle directly below ("Camera system kits", "Accessory  I  R-Bike"; the "I" bar is
printed as a letter and becomes ", "); the base description is "<heading> - <subtitle>". A number printed with a
trailing "*" ("2023039866*", PIUMA clamps) is read without the star and gets the page's "* ..." footnote appended; with no
footnote on the page it stays unread. Header cells that are only an icon or "*" (weight columns) are not attributes.
In this mode pass A is pymupdf words inside the find_tables cell boxes (find_tables' own cell text splits digits across
neighbouring cells in this file) and pass B pdfplumber words inside the same boxes; a table with no heading above it that
repeats an earlier table's header row on the same page (water tanks p234, table legs p197) takes that table's heading.
Two header rows (a group cell spanning columns, e.g. "Wall Aperture" over "H | W | Radius") give joined labels
("Wall Aperture H"); data rows start below the second header row. Tables pymupdf find_tables does not detect (SPOT
step stool, R-BAR, panel connectors, Butterfly TV mounts, tank gaskets ...) are not read: a position-only reader tried on
29 Nov put attribute values under the wrong icon headers ("Foot: Simple 720 mm; H: 380 mm") with both passes agreeing, so
it was dropped.

usage: python3 -I lippert_catalogue_tables.py <pdf> <out.json> [--eu2026]"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM = re.compile(r"^\d{6,10}$")
PARTCOL = re.compile(r"^(?:(.+?) )?#$")
# other numbering systems or referenced accessories, never the row's own part; "t", "rt", "# industry": header cells cut
# off by the table finder (the number column is clipped too, so those tables are not read)
NOT_PART = {"industry", "bearing kit", "stabilization bar", "industry standard", "switch kit", "cartridge replacement",
            "oem", "t", "rt", "# industry", "item", "seal", "sleeve"}
# premium axle catalogue 2025: "Suggested Nut #", "Suggested Idler Hub #", "Race Industry #" name another part
NOT_PART_WORDS = ("suggested", "industry", "replacement", "stabilization", "oem")
# pack counts: "Clamshell Quantity" belongs to the clamshell number only, not to the 10-pack number on the same row
SKIP_ATTR = {"item #", "item", "qty", "quantity", "clamshell quantity"}
MARKS = re.compile(r"[®™]")


def norm(s):
    return " ".join(MARKS.sub(" ", s or "").split())


EU2026 = False


def is_heading_span(s):
    if EU2026:
        return s["size"] >= 20 and "DINOT-Bold" in s["font"]
    return s["size"] >= 17 and "Black" in s["font"]


def subtitles(page):
    """EU 2026: DINOT-Bold 15 pt lines (x0, y0, text)"""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if 14 <= s["size"] < 17 and "DINOT-Bold" in s["font"] and s["text"].strip()]
            if sp:
                t = norm(" ".join(s["text"] for s in sp))
                out.append((min(s["bbox"][0] for s in sp), min(s["bbox"][1] for s in sp), re.sub(r"\s+I\s+", ", ", " " + t + " ").strip()))
    return out


def headings(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if is_heading_span(s) and s["text"].strip()]
            if sp:
                x0 = min(s["bbox"][0] for s in sp); y0 = min(s["bbox"][1] for s in sp)
                x1 = max(s["bbox"][2] for s in sp); y1 = max(s["bbox"][3] for s in sp)
                out.append([x0, y0, x1, y1, norm(" ".join(s["text"] for s in sp))])
    # pieces of one printed line ("GOODYEAR" + "TIRE &") share a top edge
    lines = []
    for h in sorted(out, key=lambda h: (round(h[1]), h[0])):
        if lines and abs(lines[-1][1] - h[1]) < 2 and 0 <= h[0] - lines[-1][2] < 25:
            lines[-1][2] = h[2]; lines[-1][3] = max(lines[-1][3], h[3]); lines[-1][4] += " " + h[4]
        else:
            lines.append(list(h))
    # consecutive lines of one heading are ~17 pt apart and start at the same x
    groups = []
    for h in sorted(lines, key=lambda h: (h[1], h[0])):
        for g in groups:
            if abs(g[0] - h[0]) < 30 and 8 <= h[1] - g[5] <= 24:
                g[3] = h[3]; g[2] = max(g[2], h[2]); g[4] += " " + h[4]; g[5] = h[1]; break
        else:
            groups.append(list(h) + [h[1]])
    if EU2026:
        subs = subtitles(page)
        for g in groups:
            c = [t for t in subs if abs(t[0] - g[0]) < 12 and -8 <= t[1] - g[3] <= 10]
            if c:
                st = min(c, key=lambda t: t[1])
                g[4] += " - " + st[2]
                g[3] = max(g[3], st[1] + 15)
    return [g[:5] for g in groups]


def footnote(page, mark="*"):
    """EU 2026: the text of the page's one footnote line starting with the mark, or None"""
    lines = [norm(l) for l in page.get_text().splitlines() if l.strip().startswith(mark) and len(l.strip()) > 3]
    lines = [l.lstrip(mark).strip() for l in lines]
    return lines[0] if len(set(lines)) == 1 else None


def heading_for(groups, bbox):
    c = [g for g in groups if g[3] <= bbox[1] + 2 and g[0] < bbox[2] and g[2] > bbox[0] - 5 and g[0] >= bbox[0] - 40]
    if not c:
        return ""
    return max(c, key=lambda g: g[3])[4]


def cell_words(words, bbox):
    x0, y0, x1, y1 = bbox
    ws = [w for w in words if (w["x0"] + w["x1"]) / 2 >= x0 and (w["x0"] + w["x1"]) / 2 <= x1
          and (w["top"] + w["bottom"]) / 2 >= y0 and (w["top"] + w["bottom"]) / 2 <= y1]
    ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
    return norm(" ".join(w["text"] for w in ws))


def part_label(h):
    """None when header h is not a column of the row's own part numbers; else the variant label ("" for Part #)."""
    m = PARTCOL.match(h)
    if m:
        lab = (m.group(1) or "").strip()
    elif re.match(r"(?i)^part ?(?:no\.?|number)$", h):
        lab = ""
    else:
        return None
    if lab.lower() in NOT_PART or any(w in lab.lower() for w in NOT_PART_WORDS):
        return None
    return "" if lab.lower() in ("part", "", "kit") else lab.lower()


def groups_of(hdr):
    """split side-by-side tables merged into one: a new group starts where the first header repeats"""
    first = hdr[0]
    idx = [k for k, h in enumerate(hdr) if h == first] if first else [0]
    if not idx or idx[0] != 0:
        idx = [0] + idx
    bounds = idx + [len(hdr)]
    return [list(range(bounds[i], bounds[i + 1])) for i in range(len(bounds) - 1)]


def join_header_rows(top, present, sub):
    """top: first header row texts; present: False where the first row's cell is covered by a spanning cell to its left;
    sub: second header row texts. A spanning group label is carried over the columns it covers."""
    group, merged = "", []
    for k, here in enumerate(present):
        if here:
            group = top[k]
        lab = top[k] if here else group
        merged.append(norm(f"{lab} {sub[k]}") if sub[k] else (top[k] if here else ""))
    return merged


def read_page(page, plpage):
    words = plpage.extract_words(keep_blank_chars=False, use_text_flow=False)
    if EU2026:
        # pass A = pymupdf words inside the same cell boxes (find_tables' own cell text splits digits across cells:
        # "152,8 mm 1" | "02,8 mm" for "152,8 mm" | "102,8 mm")
        mwords = [{"x0": w[0], "top": w[1], "x1": w[2], "bottom": w[3], "text": w[4]} for w in page.get_text("words")]
    hg = headings(page)
    rows, diffs, unread = [], [], []
    prev_heading = {}
    for t in page.find_tables().tables:
        data = t.extract()
        if not data or len(data) < 2:
            continue
        if EU2026:
            data = [[cell_words(mwords, c) if c else "" for c in r.cells] for r in t.rows]
        hdr = [norm(c) for c in data[0]]
        first = 1
        if EU2026 and len(data) > 2 and not any(NUM.match((c or "").replace(" ", "").rstrip("*")) for c in data[1]) \
                and any(norm(c) for c in data[1]) and any(c is None for c in t.rows[0].cells):
            # two header rows: a group label spanning several columns ("Wall Aperture" over "H | W | Radius")
            hdr, first = join_header_rows(hdr, [c is not None for c in t.rows[0].cells], [norm(c) for c in data[1]]), 2
        heading = heading_for(hg, t.bbox)
        if EU2026:
            # a table continued below / beside its first part repeats the header row but not the heading
            if not heading:
                heading = prev_heading.get(tuple(hdr), "")
            elif heading:
                prev_heading[tuple(hdr)] = heading
        for grp in groups_of(hdr):
            pcols = [(k, part_label(hdr[k])) for k in grp if part_label(hdr[k]) is not None]
            if not pcols:
                continue
            dcol = [k for k in grp if hdr[k].lower() == "description"]
            acols = [k for k in grp if k not in [p for p, _ in pcols] and k not in dcol and hdr[k] and hdr[k].lower() not in SKIP_ATTR
                     and (not EU2026 or hdr[k].strip("* "))]
            for ri, r in enumerate(t.rows[first:], first):
                cells = r.cells
                if len(cells) != len(hdr):
                    continue
                a = [norm(c) for c in data[ri]]
                b = [cell_words(words, c) if c else "" for c in cells]
                base_a = a[dcol[0]] if dcol else heading
                base_b = b[dcol[0]] if dcol else heading
                attrs_a = "; ".join(f"{hdr[k]}: {a[k]}" for k in acols if a[k] and a[k] not in ("--", "-"))
                attrs_b = "; ".join(f"{hdr[k]}: {b[k]}" for k in acols if b[k] and b[k] not in ("--", "-"))
                for k, lab in pcols:
                    na, nb = a[k], b[k]
                    if not na and not nb:
                        continue
                    star = ""
                    if EU2026 and na.endswith("*") and nb.endswith("*"):
                        fn = footnote(page)
                        if fn:
                            na, nb, star = na.rstrip("*"), nb.rstrip("*"), f" (* {fn})"
                    if not NUM.match(na.replace(" ", "")):
                        if re.search(r"\d{5,}", na):
                            unread.append({"cell": na, "header": hdr[k]})
                        continue
                    da = base_a + (f" ({attrs_a})" if attrs_a else "") + (f" ({lab})" if lab else "") + star
                    db = base_b + (f" ({attrs_b})" if attrs_b else "") + (f" ({lab})" if lab else "") + star
                    if na.replace(" ", "") == nb.replace(" ", "") and da.replace(" ", "") == db.replace(" ", "") and base_a:
                        rows.append((na.replace(" ", ""), da, heading))
                    else:
                        diffs.append({"a": [na, da], "b": [nb, db]})
    return rows, diffs, unread


def main(pdf, outp):
    raw = open(pdf, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf); pl = pdfplumber.open(pdf)
    allrows, diffs, unread, secs = [], [], [], {}
    for i, p in enumerate(d):
        r, df, un = read_page(p, pl.pages[i])
        for num, desc, head in r:
            key = secs.setdefault(head or f"page {i + 1}", str(len(secs)))
            allrows.append((i + 1, num, desc, key))
        diffs += [dict(x, page=i + 1) for x in df]
        unread += [dict(x, page=i + 1) for x in un]
    descs = {}
    for pg, num, desc, key in allrows:
        descs.setdefault(num, set()).add(desc)
    conflicts = {k: sorted(v) for k, v in descs.items() if len(v) > 1}
    seen, lines = set(), []
    for pg, num, desc, key in allrows:
        if num in seen or num in conflicts:
            continue
        seen.add(num); lines.append(f"{pg}|{len(lines) + 1}|{num}|{desc.replace('|', '/')}|{key}")
    out = {"doc": sha, "pages": d.page_count, "agree": bool(lines), "all_rows_agree": not diffs, "diffs": diffs,
           "unread": unread, "rows_total": len(allrows), "numbers": len(seen), "conflicts": conflicts,
           "sections": {v: k for k, v in secs.items()}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "rows": len(allrows), "numbers": len(seen), "conflicts": len(conflicts),
                      "diffs": len(diffs), "unread": len(unread)}))


if __name__ == "__main__":
    EU2026 = "--eu2026" in sys.argv[3:]
    main(*sys.argv[1:3])

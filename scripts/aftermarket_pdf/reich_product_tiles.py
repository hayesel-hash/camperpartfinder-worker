"""Reich Water Solutions "Produktübersicht" / "Product Overview" (InDesign, Torus fonts; DE 2026 edition 48 pp,
EN 2023 edition 25 pp): product tiles in columns.

Tile = (optional) category line (Torus-SemiBold ~7 pt, "Einhebelmischer" / "Single-lever mixer") + name lines
(Torus-SemiBold ~10.5 pt, coloured, e.g. "LINNEA K", "TWISTER S / POLISH CHROME") + lines in the same column
(left edges within 3 pt): Torus-Light ~7 pt number lines "<Reich no.> [finish]" ("568-703000 matt schwarz",
"570-702500T chrom", "807500 chrom", "540-180000") and descriptor lines without a number ("mit 100 mm Verlängerung",
"with ceramic cartridge"). White text (the hero heading in the circle) and the page header are not tiles.

Name = category + name lines + descriptors + ", " + finish. Descriptor lines are shared by all numbers of the tile when
they all stand above the first number; when every number has its own descriptor line(s) directly above it
("Ausgangsdruck 0,7 bar / 723100 / Ausgangsdruck 1,4 bar / 723200") each number gets its own; any other mix is held.
Held as well: order templates ending in "XX" (533-0667KXX), two numbers on one line ("510-1200 / 510-1201"),
a number followed by a lone capital letter ("232-3301 K": the drop allows no spaces), numbers in lines
that are not in a tile, numbers whose two passes differ, and a number printed under two different names.
Section = the page header after "WATER SOLUTIONS |" (carried to the facing right-hand page).

Pass A = pymupdf dict spans (font name, size, colour) merged into lines; pass B = pdfplumber chars (fontname, size,
non-stroking colour) grouped into lines independently. Only rows both passes give identically are kept.

usage: python3 -I reich_product_tiles.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

NUM = re.compile(r"^(\d{3}-\d{2,}[0-9A-Z]*|\d{6})(?=\s|$)\s*(.*)$")
ANYNUM = re.compile(r"(?<![\d-])(\d{3}-\d{2,}[0-9A-Z]*|\d{6})(?![\d])")


def sp(s):
    return " ".join(s.replace("\ufb01", "fi").replace("\ufb02", "fl").split())


def kind(font, size, white):
    if white:
        return None
    if "SemiBold" in font and 9.4 <= size <= 11.6:
        return "name"
    if 6.6 <= size <= 7.6 and "SemiBold" in font:
        return "small_sb"
    if 6.6 <= size <= 7.6 and "Light" in font:
        return "light"
    return None


def tiles(lines, page_no):
    """lines: dicts x0, top, bottom, text, kind. Returns rows, holds, assigned number set."""
    cols = []
    for l in sorted([l for l in lines if l["kind"]], key=lambda l: (l["x0"], l["top"])):
        for c in cols:
            if abs(c[0] - l["x0"]) <= 3:
                c[1].append(l)
                break
        else:
            cols.append([l["x0"], [l]])
    rows, holds, seen = [], [], set()
    for _, cl in cols:
        cl.sort(key=lambda l: l["top"])
        groups, cur = [], []
        for l in cl:
            if cur and l["top"] - cur[-1]["bottom"] > 12:
                groups.append(cur); cur = []
            cur.append(l)
        if cur:
            groups.append(cur)
        for g in groups:
            # split a group into tiles: a tile starts at a category line followed by a name line, or at a name line
            starts = []
            for i, l in enumerate(g):
                if l["kind"] == "name" and (i == 0 or g[i - 1]["kind"] != "name"):
                    s = i - 1 if i > 0 and g[i - 1]["kind"] == "small_sb" and not NUM.match(g[i - 1]["text"]) else i
                    starts.append(s)
            if not starts:
                for l in g:
                    m = NUM.match(l["text"]) if l["kind"] == "light" else None
                    if m:
                        holds.append({"page": page_no, "number": m.group(1), "why": "number line not under a tile name",
                                      "text": l["text"]})
                        seen.add(m.group(1))
                continue
            if starts[0] > 0:
                for l in g[:starts[0]]:
                    m = NUM.match(l["text"]) if l["kind"] == "light" else None
                    if m:
                        holds.append({"page": page_no, "number": m.group(1), "why": "number line above a tile name",
                                      "text": l["text"]})
                        seen.add(m.group(1))
            for k, s in enumerate(starts):
                e = starts[k + 1] if k + 1 < len(starts) else len(g)
                t = g[s:e]
                cat = t[0]["text"] if t[0]["kind"] == "small_sb" else ""
                j = 1 if cat else 0
                name = []
                while j < len(t) and t[j]["kind"] == "name":
                    name.append(t[j]["text"]); j += 1
                body = t[j:]
                items = []  # (number, finish, own descriptors)
                pending, shared, mixed = [], [], False
                for l in body:
                    m = NUM.match(l["text"]) if l["kind"] == "light" else None
                    if m:
                        items.append([m.group(1), m.group(2), pending]); pending = []
                    elif l["kind"] == "name":
                        mixed = True
                    else:
                        pending.append(l["text"])
                trailing = pending
                base = sp(re.sub(r"- (?=\S)", "-", " ".join([cat] + name)))  # "MONO-MIX-" / "STYLE 2005"
                if not items:
                    continue
                own = [it[2] for it in items]
                if all(not o for o in own[1:]):
                    shared = own[0]
                    per = [[] for _ in items]
                elif all(o for o in own):
                    per = own
                else:
                    mixed = True
                for i, it in enumerate(items):
                    seen.add(it[0])
                    if mixed:
                        holds.append({"page": page_no, "number": it[0], "why": "descriptor lines between numbers",
                                      "tile": base})
                        continue
                    fin = it[1]
                    if ANYNUM.search(fin):
                        holds.append({"page": page_no, "number": it[0], "why": "two numbers on one line",
                                      "text": it[0] + " " + fin})
                        continue
                    if it[0].endswith("XX"):
                        holds.append({"page": page_no, "number": it[0], "why": "order template (XX = option code)",
                                      "tile": base})
                        continue
                    if re.fullmatch(r"[A-Z](\s*/.*)?", fin):
                        holds.append({"page": page_no, "number": it[0], "why": "letter suffix printed apart",
                                      "text": it[0] + " " + fin})
                        continue
                    desc = sp(" ".join([base] + shared + per[i]))
                    if fin:
                        desc += ", " + sp(fin)
                    rows.append({"page": page_no, "number": it[0], "name": desc})
                if trailing:
                    holds.append({"page": page_no, "number": None, "why": "text below the last number (not used)",
                                  "tile": base, "text": " / ".join(trailing)})
    return rows, holds, seen


def header(lines):
    for l in lines:
        if l["top"] < 30 and "|" in l["text"] and "SOLUTIONS" in l["text"]:
            return sp(l["text"].split("|", 1)[1])
    return None


def lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            f = spans[0]
            out.append({"x0": l["bbox"][0], "top": l["bbox"][1], "bottom": l["bbox"][3],
                        "text": sp("".join(s["text"] for s in l["spans"])),
                        "kind": kind(f["font"], f["size"], f["color"] == 0xFFFFFF), "raw": True})
    return out


def white_b(c):
    v = c.get("non_stroking_color")
    if v is None:
        return False
    v = tuple(v) if isinstance(v, (list, tuple)) else (v,)
    return v in ((1,), (1, 1, 1), (0, 0, 0, 0), (1.0,), (1.0, 1.0, 1.0), (0.0, 0.0, 0.0, 0.0))


def lines_b(page):
    chars = [c for c in page.chars if c["text"].strip() or c["text"] == " "]
    chars.sort(key=lambda c: (round(c["top"]), c["x0"]))
    rows = []
    for c in chars:
        for r in rows:
            if abs(r["top"] - c["top"]) <= 1.5 and r["font"] == c["fontname"] and abs(r["size"] - c["size"]) < 0.3 \
                    and -1 <= c["x0"] - r["x1"] <= 6:
                r["text"] += (" " if c["x0"] - r["x1"] > 1.2 and not r["text"].endswith(" ") else "") + c["text"]
                r["x1"] = c["x1"]; r["bottom"] = max(r["bottom"], c["bottom"])
                break
        else:
            rows.append({"x0": c["x0"], "x1": c["x1"], "top": c["top"], "bottom": c["bottom"], "text": c["text"],
                         "font": c["fontname"], "size": c["size"], "white": white_b(c)})
    out = []
    for r in rows:
        if not r["text"].strip():
            continue
        out.append({"x0": r["x0"], "top": r["top"], "bottom": r["bottom"], "text": sp(r["text"]),
                    "kind": kind(r["font"], r["size"], r["white"])})
    # pdfplumber gives one row per font run: rejoin runs on the same baseline that touch (e.g. "TWISTER " + "E")
    out.sort(key=lambda l: (round(l["top"]), l["x0"]))
    return out


def all_numbers(page_text):
    return set(m.group(1) for m in ANYNUM.finditer(page_text))


def main(pdf, out):
    import pdfplumber
    import pymupdf
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    res_rows, holds, diffs, sections, unread = [], [], [], {}, []
    sec = None
    with pdfplumber.open(pdf) as pl:
        for i, p in enumerate(doc):
            la = lines_a(p)
            h = header(la)
            if h:
                sec = h
            ra, ha, sa = tiles(la, i + 1)
            rb, hb, sb = tiles(lines_b(pl.pages[i]), i + 1)
            A = {}
            for r in ra:
                A.setdefault(r["number"], set()).add(r["name"])
            B = {}
            for r in rb:
                B.setdefault(r["number"], set()).add(r["name"])
            for k in sorted(set(A) | set(B)):
                if A.get(k) == B.get(k) and len(A[k]) == 1:
                    res_rows.append({"page": i + 1, "number": k, "name": next(iter(A[k])), "section": sec})
                else:
                    diffs.append({"page": i + 1, "number": k, "a": sorted(A.get(k, [])), "b": sorted(B.get(k, []))})
            holds += ha + [x for x in hb if x not in ha]
            # every number-shaped token on the page (Light text) must be a row or a hold
            light_text = " ".join(l["text"] for l in la if l["kind"] == "light")
            for n in sorted(all_numbers(light_text) - sa - sb):
                unread.append({"page": i + 1, "number": n})
    names = {}
    for r in res_rows:
        names.setdefault(r["number"], set()).add(r["name"])
    two = {n: sorted(v) for n, v in names.items() if len(v) > 1}
    rows = [r for r in res_rows if r["number"] not in two]
    sec_ids, out_rows, cnt, done = {}, [], {}, set()
    for r in rows:
        if r["number"] in done:
            continue
        done.add(r["number"])
        s = r["section"] or ""
        if s not in sec_ids:
            sec_ids[s] = str(len(sec_ids))
        cnt[r["page"]] = cnt.get(r["page"], 0) + 1
        also = sorted({x["page"] for x in rows if x["number"] == r["number"]} - {r["page"]})
        d = r["name"] + (f" (also printed on pdf page {', '.join(map(str, also))})" if also else "")
        out_rows.append(f"{r['page']}|{cnt[r['page']]}|{r['number']}|{d}|{sec_ids[s]}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs,
           "sections": {v: k for k, v in sec_ids.items()}, "holds": holds, "held_two_names": two, "unread": unread,
           "rows": "\n".join(out_rows)}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "rows": len(out_rows), "diffs": len(diffs), "holds": len(holds),
                      "two_names": len(two), "unread": len(unread)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

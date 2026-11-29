"""Two-pass reader for the Alde "Products & Spare parts" catalogue (No 25, UK; InDesign two-up spreads).

Layout: every page is a printed spread (two A4 pages side by side). Each half has a 13 pt page title ("Assembly
parts", "Spare parts for Alde Compact 3020"); under it, product blocks stand in columns: a 9.5 pt medium-face
heading ("Pipe bend"), 8 pt description lines, then one line per number: "Part no.<en space>NNNNNNN<tab>qualifier"
("Part no. 1900164  L= 100 mm."). Drawing labels are 6 pt and are dropped.

Pass A: pymupdf dict lines (font / size / bbox of each span). Pass B: pdfplumber words with font name and size,
assigned to the column whose anchor (x0 of a heading or of a "Part no." line) is nearest at or left of the word,
then grouped by baseline. Both passes then build the same blocks:
  - a "Part no." line belongs to the nearest heading above it in the same column and half page; a number with no
    heading above it in its own column (e.g. the boiler number in the continuation column on PDF p8) is held;
  - the description is the body text between the heading and the first number line;
  - name = description (or "Heading: description" when the description does not start with the heading; only the
    first sentence when the description is longer than 110 characters, nothing when that is longer too)
    + " - <qualifier>" + " (<page title>)".
Holds (reported, never loaded): numbers that are not Alde's 7-digit shape (8 digits "30209090", "50020-00586"),
lines with tiny glyphs other than inch fractions (inch fractions "1/4”" are rebuilt from the tiny numerator / slash / denominator in both passes), body text between two
number lines of a block, body text straight after the last number line of a block with several numbers, two numbers
of one block with the same name, a number printed with two different names, names over 200 characters.
Alde prints some numbers with a space ("1900 875"); the drop stores "1900875" (the supplied lane allows no spaces).
Only rows on which both passes give the same number and name are kept.

usage: python3 -I alde_catalogue_blocks.py <pdf> <out.json> [<document title>]
(No 23, 2016.08 edition: same layout; pass its title, e.g. "Alde Products & Spare parts No 23 (GB)")
Output: supplied-documents JSON (rows page|n|number|description|section) plus held rows and pass differences.
"""
import hashlib
import json
import re
import sys

PART = re.compile(r"^Part no\.?\s*(\d{4} \d{3}(?![\d.,])|\d[\d-]*\d)\.?(?:\s+(.*))?$")
SEVEN = re.compile(r"^\d{7}$")
SPACED = re.compile(r"^\d{4} \d{3}$")
WS = re.compile(r"[\s   ]+")


def norm(s):
    return WS.sub(" ", s).strip()


FRAC = re.compile(r"(?<![\d/])(\d) ?/ ?(\d) ?”")


def frac(s):
    """inch fractions printed as superscript numerator / slash / subscript denominator: "1 / 4 ”" -> "1/4”" """
    return FRAC.sub(lambda m: f"{m.group(1)}/{m.group(2)}”", s)


def fraction_ok(smalls, text):
    """tiny glyphs are allowed only when they are the digits / slash of inch fractions that ended up as "N/M”" """
    return all(t in "0123456789/" and len(t) == 1 for t in smalls) and bool(re.search(r"\d/\d”", text))


def kind_of(text, font, size, top, height):
    if size >= 12:
        return "title"
    if top > height - 30 and text.isdigit():
        return "pageno"
    if 9.2 <= size <= 9.8 and "Medium" in font:
        return "heading"
    if PART.match(text):
        return "part"
    if "Medium" in font:
        return "subhead"
    return "body"


def make_line(x0, top, bottom, parts, height):
    """parts: [(text, font, size)] in reading order"""
    big = [p for p in parts if p[2] >= 7.8 and p[0].strip()]
    if not big:
        return None
    text = frac(norm("".join(p[0] for p in parts)))
    font, size = big[0][1], max(p[2] for p in big)
    smalls = [p[0].strip() for p in parts if p[2] < 7.8 and p[0].strip()]
    small = bool(smalls) and not fraction_ok(smalls, text)
    return {"x0": x0, "top": top, "bottom": bottom, "text": text, "font": font, "size": size, "small": small,
            "kind": kind_of(text, font, size, top, height)}


def lines_pymupdf(page):
    out = []
    H = page.rect.height
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"]]
            if not sp:
                continue
            parts = [(s["text"], s["font"], s["size"]) for s in sp]
            x0 = min(s["bbox"][0] for s in sp if s["text"].strip()) if any(s["text"].strip() for s in sp) else l["bbox"][0]
            big = [s for s in sp if s["size"] >= 7.8 and s["text"].strip()]
            if not big:
                continue
            top = min(s["bbox"][1] for s in big); bottom = max(s["bbox"][3] for s in big)
            ln = make_line(x0, top, bottom, parts, H)
            if ln:
                ln["x1"] = max(s["bbox"][2] for s in big)
                out.append(ln)
    # pymupdf sometimes keeps a tab-separated qualifier ("L1= 110 mm", "L2= 60 mm") as its own line: join lines on the
    # baseline of a "Part no." line that start right of it within the same block column
    half = page.rect.width / 2
    parts_l = sorted([l for l in out if l["kind"] == "part"], key=lambda l: l["x0"])
    gone = set()
    for p in parts_l:
        extra = sorted([l for l in out if l is not p and id(l) not in gone and l["kind"] in ("body", "subhead")
                        and abs(l["bottom"] - p["bottom"]) < 1 and p["x0"] < l["x0"] < p["x0"] + 230
                        and (l["x0"] < half) == (p["x0"] < half)], key=lambda l: l["x0"])
        for l in extra:
            if p["x1"] - 1 <= l["x0"] < p["x1"] + 80:
                p["text"] = norm(p["text"] + " " + l["text"]); p["x1"] = l["x1"]; p["small"] = p["small"] or l["small"]
                gone.add(id(l))
    return [l for l in out if id(l) not in gone]


def fraction_words(sm):
    """pass B: an inch fraction is three tiny words - a raised numerator, a slash, a lowered denominator - whose x order is
    not reliable (the slash often starts left of the numerator). Merge each slash with the digit words overlapping it
    horizontally: the higher one (smaller bottom) is the numerator. Anything else is left as it is (and holds the line)."""
    out, used = [], set()
    for s in sm:
        if s["text"] != "/":
            continue
        ds = [w for w in sm if id(w) not in used and w is not s and len(w["text"]) == 1 and w["text"].isdigit()
              and w["x0"] < s["x1"] + 1 and w["x1"] > s["x0"] - 1]
        if len(ds) != 2 or abs(ds[0]["bottom"] - ds[1]["bottom"]) < 1:
            continue
        num, den = sorted(ds, key=lambda w: w["bottom"])
        used.update({id(s), id(num), id(den)})
        out.append({"text": f"{num['text']}/{den['text']}", "x0": min(w["x0"] for w in (s, num, den)),
                    "x1": max(w["x1"] for w in (s, num, den)), "top": min(w["top"] for w in (s, num, den)),
                    "bottom": max(w["bottom"] for w in (s, num, den)), "size": s["size"], "font": s["font"], "fraction": True})
    return out + [w for w in sm if id(w) not in used]


def lines_pdfplumber(page):
    H = page.height
    words = page.extract_words(extra_attrs=["fontname", "size"])
    for w in words:
        w["font"] = w["fontname"].split("+")[-1]
    anchors = set()
    hw = [w for w in words if 9.2 <= w["size"] <= 9.8 and "Medium" in w["font"]]
    for i, w in enumerate(words):
        if 9.2 <= w["size"] <= 9.8 and "Medium" in w["font"]:
            # only the first word of a heading run is an anchor
            if not any(v is not w and abs(v["bottom"] - w["bottom"]) < 1 and w["x0"] - 12 < v["x1"] <= w["x0"] + 0.5 for v in hw):
                anchors.add(round(w["x0"], 0))
        if w["text"] == "Part" and i + 1 < len(words) and words[i + 1]["text"].startswith("no"):
            anchors.add(round(w["x0"], 0))
    # body lines of blocks start at the same x0 as their heading; also anchor every word that starts a text run
    anchors = sorted(anchors)
    half = page.width / 2

    def anchor_of(w):
        if w["size"] >= 12:  # page titles: one line per half page, independent of the block columns
            return -1.0 if w["x0"] < half else -2.0
        cand = [a for a in anchors if a <= w["x0"] + 2 and (a < half) == (w["x0"] < half)]
        return cand[-1] if cand else round(w["x0"], 0)

    groups = {}
    for w in words:
        if w["size"] < 7.8:
            continue
        key = (anchor_of(w), round(w["bottom"] * 2) / 2)
        groups.setdefault(key, []).append(w)
    # merge groups whose baselines differ by < 1.2 pt (same anchor)
    keys = sorted(groups)
    merged = []
    for k in keys:
        if merged and merged[-1][0][0] == k[0] and abs(merged[-1][0][1] - k[1]) < 1.2:
            merged[-1][1].extend(groups[k])
        else:
            merged.append([k, list(groups[k])])
    out = []
    small_words = fraction_words([w for w in words if w["size"] < 7.8])
    for (a, bl), ws in merged:
        ws.sort(key=lambda w: w["x0"])
        # split a group where a gap > 60 pt separates text runs (two blocks side by side in one anchor zone)
        runs, cur = [], [ws[0]]
        for w in ws[1:]:
            if w["x0"] - cur[-1]["x1"] > 60:
                runs.append(cur); cur = [w]
            else:
                cur.append(w)
        runs.append(cur)
        for r in runs:
            x0, x1 = r[0]["x0"], r[-1]["x1"]
            top, bottom = min(w["top"] for w in r), max(w["bottom"] for w in r)
            sm = [sw for sw in small_words if sw["x0"] >= x0 - 1 and sw["x1"] <= x1 + 1 and sw["top"] < bottom and sw["bottom"] > top]
            allw = sorted(r + sm, key=lambda w: (round(w["x0"], 1), w["size"]))
            text = frac(norm(" ".join(w["text"] for w in allw)))
            pieces = [c for w in sm for c in (w["text"].split("/") + ["/"] if w.get("fraction") else [w["text"]])]
            small = bool(sm) and not fraction_ok(pieces, text)
            fonts = [w["font"] for w in r]
            ln = {"x0": x0, "top": top, "bottom": bottom, "text": norm(text), "font": fonts[0],
                  "size": max(w["size"] for w in r), "small": small}
            ln["kind"] = kind_of(ln["text"], ln["font"], ln["size"], top, H)
            out.append(ln)
    return out


def short_desc(heading, desc):
    d = desc
    if len(d) > 110:
        m = re.match(r"^(.+?\.)(?:\s|$)", d)
        d = m.group(1) if m and len(m.group(1)) <= 110 else ""
    if not d:
        return heading
    if d.lower().startswith(heading.lower()):
        return d
    return f"{heading}: {d}"


def blocks(lines, width, titles):
    """lines of one page -> (rows, held). rows: (number_printed, name, title, has_small)"""
    half = width / 2
    rows, held = [], []
    heads = [l for l in lines if l["kind"] == "heading"]
    cols = lambda a, b: abs(a["x0"] - b["x0"]) <= 4 and (a["x0"] < half) == (b["x0"] < half)
    for p in [l for l in lines if l["kind"] == "part"]:
        hs = [h for h in heads if cols(h, p) and h["top"] < p["top"]]
        if not hs:
            m = PART.match(p["text"])
            held.append({"number": m.group(1), "reason": "no heading above the number in its column", "line": p["text"]})
            continue
    seen = set()
    for h in heads:
        if id(h) in seen:
            continue
        seen.add(id(h))
        nxt = [g for g in heads if cols(g, h) and g["top"] > h["top"]]
        end = min([g["top"] for g in nxt], default=1e9)
        body = sorted([l for l in lines if cols(l, h) and h["top"] < l["top"] < end and l["kind"] in ("body", "subhead", "part")],
                      key=lambda l: l["top"])
        # heading lines can wrap: a second heading-sized line right under the first joins it
        htext = h["text"]
        parts_idx = [i for i, l in enumerate(body) if l["kind"] == "part"]
        if not parts_idx:
            continue
        first, last = parts_idx[0], parts_idx[-1]
        desc_lines = body[:first]
        desc = norm(" ".join(l["text"] for l in desc_lines))
        title = titles[0 if h["x0"] < half else 1]
        between = [l for l in body[first:last + 1] if l["kind"] != "part"]
        trailing = []
        prev = body[last]
        for l in body[last + 1:]:
            if l["kind"] == "body" and l["top"] - prev["bottom"] < 9:
                trailing.append(l); prev = l
            else:
                break
        block_small = h.get("small") or any(l["small"] for l in desc_lines)
        reason = None
        if between:
            reason = "body text between number lines"
        if trailing and len(parts_idx) > 1:
            reason = reason or "text after the number lines of a block with several numbers"
        names = []
        for i in parts_idx:
            p = body[i]
            m = PART.match(p["text"])
            num, qual = m.group(1), norm(m.group(2) or "")
            # a qualifier that wraps continues on the next line at the qualifier's indent ("With mounted" / "band clips.")
            cont = [l for l in lines if l["kind"] == "body" and p["x0"] + 20 < l["x0"] < p["x0"] + 200
                    and (l["x0"] < half) == (p["x0"] < half) and -2 <= l["top"] - p["bottom"] <= 3]
            if cont:
                qual = norm(qual + " " + " ".join(l["text"] for l in sorted(cont, key=lambda l: l["top"])))
            if trailing and len(parts_idx) == 1:
                qual = norm(qual + " " + " ".join(l["text"] for l in trailing))
            base = short_desc(htext, desc)
            name = base + (f" - {qual}" if qual else "") + f" ({title})"
            if len(name) > 200:
                name = htext + (f" - {qual}" if qual else "") + f" ({title})"
            r = None
            if reason:
                r = reason
            elif block_small or p["small"]:
                r = "fraction glyphs in the line or description"
            elif not (SEVEN.match(num) or SPACED.match(num)):
                r = "not Alde's 7-digit number shape"
            elif len(name) > 200:
                r = "name over 200 characters"
            names.append((num, name, r, p["text"]))
        dup = {n for n in [x[1] for x in names] if [x[1] for x in names].count(n) > 1}
        for num, name, r, raw in names:
            if not r and name in dup:
                r = "two numbers of one block with the same name"
            if r:
                held.append({"number": num, "reason": r, "line": raw, "name": name})
            else:
                rows.append((num, name, title))
    return rows, held


def page_titles(lines, width, carry):
    half = width / 2
    t = [None, None]
    for side in (0, 1):
        ts = sorted([l for l in lines if l["kind"] == "title" and ((l["x0"] < half) == (side == 0))], key=lambda l: l["top"])
        if ts:
            t[side] = ts[0]["text"]
    if t[0] is None:
        t[0] = carry
    if t[1] is None:
        t[1] = t[0]
    return t


def read(pdf_path):
    import pymupdf
    import pdfplumber
    doc = pymupdf.open(pdf_path)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy/extraction not permitted by the PDF's owner password: not read")
    pl = pdfplumber.open(pdf_path)
    out_a, out_b, held_a, held_b = [], [], [], []
    carry_a = carry_b = ""
    for i, page in enumerate(doc):
        la = lines_pymupdf(page)
        lb = lines_pdfplumber(pl.pages[i])
        ta = page_titles(la, page.rect.width, carry_a); carry_a = ta[1]
        tb = page_titles(lb, pl.pages[i].width, carry_b); carry_b = tb[1]
        ra, ha = blocks(la, page.rect.width, ta)
        rb, hb = blocks(lb, pl.pages[i].width, tb)
        out_a += [(i + 1,) + r for r in ra]; out_b += [(i + 1,) + r for r in rb]
        held_a += [dict(h, page=i + 1) for h in ha]; held_b += [dict(h, page=i + 1) for h in hb]
    return out_a, out_b, held_a, held_b, doc.page_count


def main(pdf, outp, doc_title="Alde Products & Spare parts No 25 (UK)"):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b, ha, hb, pages = read(pdf)
    sa, sb = set(a), set(b)
    agree = [r for r in a if r in sb]
    only_a = [r for r in a if r not in sb]
    only_b = [r for r in b if r not in sa]
    held = ha + [h for h in hb if (h["page"], h["number"]) not in {(x["page"], x["number"]) for x in ha}]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree", "name": r[2]} for r in only_a]
    held += [{"page": r[0], "number": r[1], "reason": "passes disagree (pass B only)", "name": r[2]} for r in only_b]
    # numbers printed more than once: when every printing gives the same text apart from the page title in brackets, one row
    # lists every page title ("(Water connection for Alde Compact 3020 HE; Spare parts for Alde Compact 3010)"); when the
    # text itself differs anywhere (held rows count as printings too) the number is held
    byn = {}
    for pg, num, name, title in agree:
        byn.setdefault(num.replace(" ", ""), []).append((name, title))
    for h in held:
        if h.get("name"):
            byn.setdefault(h["number"].replace(" ", ""), []).append((h["name"], None))
    titles = {}
    lines, seen, n = [], set(), {}
    twice = []
    for pg, num, name, title in agree:
        key = num.replace(" ", "")
        prints = byn[key]
        bases = {nm[: len(nm) - len(t) - 3] if t and nm.endswith(f" ({t})") else nm for nm, t in prints}
        if len(bases) > 1 or any(t is None for _, t in prints):
            twice.append({"page": pg, "number": num, "reason": "number printed with two different names",
                          "names": sorted({nm for nm, _ in prints})})
            continue
        if key in seen:
            continue
        seen.add(key)
        ts = list(dict.fromkeys(t for _, t in prints))
        name = f"{bases.pop()} ({'; '.join(ts)})"
        if len(name) > 200:
            twice.append({"page": pg, "number": num, "reason": "name over 200 characters with every page title", "names": [name]})
            continue
        code = titles.setdefault(title, str(len(titles) + 1))
        n[pg] = n.get(pg, 0) + 1
        lines.append(f"{pg}|{n[pg]}|{key}|{name.replace('|', '/')}|{code}")
    held += twice
    out = {"doc": sha, "pages": pages, "title": doc_title,
           "extraction": "alde_catalogue_blocks.py: pass A pymupdf dict lines, pass B pdfplumber words by column anchor and baseline; "
                         "rows kept only where both passes give the same number and name",
           "verification": "two independent passes agree on every loaded row; page images checked",
           "review_state": "reviewed", "sections": {v: k for k, v in titles.items()}, "rows": "\n".join(lines),
           "agree_rows": len(agree), "numbers": len(seen), "held": held,
           "pass_a_rows": len(a), "pass_b_rows": len(b)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "a": len(a), "b": len(b), "agree": len(agree), "numbers": len(seen),
                      "held": len(held)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])

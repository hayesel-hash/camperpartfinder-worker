"""AL-KO CATALOGcreator exports (TCPDF 6.6.5, "CATALOGcreator - ExportDynamic", dated 12.12.2024: overrun devices
V 161S / V 251S / V 251G ETI 807073 / 807080 / 807081, V PROFI 3500 ETI 811915).

Layout: cover page, table of contents, then per assembly a drawing page and one or more table pages titled
"<assembly> (<ETI or ETK group>)  Page n / m  12.12.2024" (the title is drawn twice) with the table
    Item no. | Article no. | Description | Quantity | Unit | Remark
Article numbers are AL-KO part numbers (6-10 digits: 706004, 21726605, 2172660003) or catalogue group references
(ETK0115-1, 807073-1, ETK0005 "Only complete overrun device available") - group references are never parts and are
counted, not returned. Remark cells are kept verbatim; "Old material number: 02.5022.17.13" remarks are same-maker
legacy leads (returned separately, never loaded as parts by this reader).

Pass A: pymupdf text lines (item, article, description..., quantity, unit, remark...).
Pass B: pdfplumber words placed in the header columns by x; a line with a word in the article column starts a row,
lines without one continue the description / remark of the row above.
Only rows both passes give identically (item, article, description, remark) are returned.
usage: python3 -I alko_catalogcreator.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

PART = re.compile(r"^\d{6,10}$")
GROUP = re.compile(r"^(?:ETK\d{4}(?:-\d{1,2})?|\d{6}-\d{1,2})$")
ITEM = re.compile(r"^\d{1,4}[A-Z]?$")  # 16A / 17B / 1A variant items
QTY = re.compile(r"^\d+(?:[.,]\d+)?$")
UNITS = {"PC", "PCS", "M", "SET", "KG", "L", "PAA", "PR"}
PAGE = re.compile(r"^Page \d+ / \d+$")
DATE = re.compile(r"^\d{2}\.\d{2}\.\d{4}$")
OLD = re.compile(r"Old material number:\s*([0-9A-Z][0-9A-Z./-]*[0-9A-Z])")


def clean(s):
    return " ".join(s.split())


def pass_a(page):
    lines = [clean(l) for l in page.get_text("text").split("\n") if clean(l)]
    if "Item no." not in lines:
        return None, []
    title = lines[0]
    h = lines.index("Item no.")
    head = lines[h:h + 6]
    has_remark = "Remark" in head
    i = h + (6 if has_remark else 5)
    rows = []
    while i < len(lines):
        if ITEM.match(lines[i]) and i + 1 < len(lines) and (PART.match(lines[i + 1]) or GROUP.match(lines[i + 1])):
            item, art = lines[i], lines[i + 1]
            j = i + 2
            desc = []
            while j < len(lines) and not (QTY.match(lines[j]) and j + 1 < len(lines) and lines[j + 1].upper() in UNITS):
                desc.append(lines[j]); j += 1
            if j + 1 >= len(lines):
                break
            j += 2
            rem = []
            while j < len(lines) and not (ITEM.match(lines[j]) and j + 1 < len(lines)
                                           and (PART.match(lines[j + 1]) or GROUP.match(lines[j + 1]))):
                if lines[j].startswith("Powered by TCPDF"):
                    break
                rem.append(lines[j]); j += 1
            rows.append((item, art, clean(" ".join(desc)), clean(" ".join(rem))))
            i = j
            continue
        i += 1
    return title, rows


def _doubled(t):
    return len(t) >= 6 and len(t) % 2 == 0 and t[::2] == t[1::2]


def pass_b(page):
    words = page.extract_words(x_tolerance=1.5, keep_blank_chars=False)
    hdr = {}
    for w in words:
        if w["text"] in ("Item", "Article", "Description", "Quantity", "Unit", "Remark") and w["text"] not in hdr:
            hdr[w["text"]] = w
    if not all(k in hdr for k in ("Item", "Article", "Description", "Quantity", "Unit")):
        return []
    x_art, x_desc, x_qty = hdr["Article"]["x0"], hdr["Description"]["x0"], hdr["Quantity"]["x0"]
    x_unit = hdr["Unit"]["x0"]
    x_rem = hdr["Remark"]["x0"] if "Remark" in hdr else 10 ** 6
    top = max(hdr[k]["bottom"] for k in hdr)
    # the page title and date are drawn twice; pdfplumber merges them into doubled words ("1122..1122..22002244")
    body = [w for w in words if w["top"] > top + 1 and not w["text"].startswith("Powered") and not _doubled(w["text"])]
    lines = {}
    for w in body:
        key = round(w["bottom"])
        k = next((kk for kk in lines if abs(kk - key) <= 2), key)
        lines.setdefault(k, []).append(w)
    rows = []
    cur = None
    for k in sorted(lines):
        ws = sorted(lines[k], key=lambda w: w["x0"])
        if any(w["text"] == "Powered" for w in ws):
            continue
        item = [w["text"] for w in ws if w["x1"] <= x_art - 1]
        art = [w["text"] for w in ws if x_art - 1 <= w["x0"] < x_desc - 1]
        desc = [w["text"] for w in ws if x_desc - 1 <= w["x0"] < x_qty - 1]
        rem = [w["text"] for w in ws if w["x0"] >= x_rem - 1]
        if art:
            if cur:
                rows.append(cur)
            cur = {"item": " ".join(item), "art": " ".join(art), "desc": desc, "rem": rem}
        elif cur is not None:
            cur["desc"] += desc
            cur["rem"] += rem
    if cur:
        rows.append(cur)
    return [(r["item"], r["art"], clean(" ".join(r["desc"])), clean(" ".join(r["rem"]))) for r in rows]


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, rows_out, diffs, groups, legacy, held = {}, [], [], [], [], []
    n_all = 0
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            title, a = pass_a(doc[pno])
            b = pass_b(pl.pages[pno])
            if not a and not b:
                continue
            title = title or "untitled sheet"
            sec = next((k for k, v in sections.items() if v == f"{label}: {title}"), None)
            if sec is None:
                sec = str(len(sections)); sections[sec] = f"{label}: {title}"
            sa, sb = set(a), set(b)
            if sa != sb:
                diffs.append({"page": pno + 1, "only_a": sorted(sa - sb), "only_b": sorted(sb - sa)})
            n_all += len(sa | sb)
            k = 0
            for item, art, desc, rem in a:
                if (item, art, desc, rem) not in sb:
                    continue
                if GROUP.match(art):
                    groups.append({"page": pno + 1, "item": item, "ref": art, "desc": desc, "remark": rem})
                    continue
                if not PART.match(art) or not desc:
                    held.append({"page": pno + 1, "item": item, "art": art, "desc": desc, "why": "not a part number"})
                    continue
                m = OLD.search(rem)
                if m:
                    legacy.append({"page": pno + 1, "item": item, "new": art, "old": m.group(1), "desc": desc,
                                   "section": title, "remark": rem})
                k += 1
                tail = f" [Remark: {rem}]" if rem else ""
                rows_out.append(f"{pno + 1}|{k}|{art}|{desc} ({title} item {item}){tail}|{sec}")
    # one number printed with two different descriptions in this document -> hold every row of it
    by_num = {}
    for r in rows_out:
        p = r.split("|")
        by_num.setdefault(p[2], set()).add(re.sub(r" \(.*$", "", p[3]).lower())
    two = {n for n, d in by_num.items() if len(d) > 1}
    keep = [r for r in rows_out if r.split("|")[2] not in two]
    for r in rows_out:
        if r.split("|")[2] in two:
            held.append({"row": r, "why": "number printed with two descriptions in this document"})
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "all_rows_agree": not diffs, "diffs": diffs,
           "numbers": len({r.split('|')[2] for r in keep}), "rows_read": n_all, "sections": sections,
           "rows": "\n".join(keep), "groups": groups, "legacy_leads": legacy, "held": held}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("doc", "all_rows_agree", "numbers", "rows_read")}
                     | {"rows": len(keep), "groups": len(groups), "legacy": len(legacy), "held": len(held),
                        "diffs": diffs[:3]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

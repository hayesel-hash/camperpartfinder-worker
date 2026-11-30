"""COMET-Pumpen Systemtechnik (Pfaffschwende) catalogues 2019 / 2024: article numbers "NNNN.NN.NN" printed in bold.

Two layouts are read, both anchored on a bold article number:
  * tile: the number is followed directly below (same left edge, line gap <= 0.6 x font size) by one or more bold title
    lines ("3001.05.00" / "Pumpengruppe / pump assembly" / "Bi-COMET"); the title is the description.
  * model matrix: no bold title below the number (spec rows follow). The description is the page heading (bold lines in the
    top-left block, e.g. "Tauchpumpen Immersion pumps") + the bold model head printed above the number in the same column
    ("LUX") + the bold row label printed left of the number on the same baseline ("mit Entlüftung with air lock release").
    A matrix number with no model head above is held.
Numbers not printed in bold (index / performance tables) are skipped and counted. A number printed with two different texts
in one document is held.

Pass A: pymupdf dict spans (font name contains "Bold"); pass B: pdfplumber words with fontname, lines rebuilt by baseline.
Only rows where both passes give the same page, number and description are returned.

usage: python3 -I comet_article_tiles.py <pdf> <out.json>
"""
import hashlib, json, re, sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(S?\d{4}\.\d{2}\.\d{2})(\*?)$")


def sp(s):
    return re.sub(r"\s+", " ", s).strip()


def lines_a(page):
    """pymupdf dict lines, split into runs of equal boldness / size (like pass B's word grouping)."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            run = None
            for s in l["spans"]:
                if not s["text"].strip():
                    continue
                bold = "Bold" in s["font"]
                if run and run["bold"] == bold and abs(run["size"] - s["size"]) < 0.6 and \
                        s["bbox"][0] - run["x1"] < max(3, 0.5 * s["size"]):
                    run["x1"] = s["bbox"][2]; run["text"] += " " + s["text"]; run["bottom"] = max(run["bottom"], s["bbox"][3])
                    continue
                if run:
                    out.append(run)
                run = {"x0": s["bbox"][0], "x1": s["bbox"][2], "top": s["bbox"][1], "bottom": s["bbox"][3],
                       "size": s["size"], "bold": bold, "text": s["text"]}
            if run:
                out.append(run)
    for r in out:
        r["text"] = sp(r["text"])
    return out


def lines_b(page):
    ws = page.extract_words(x_tolerance=1.5, keep_blank_chars=False, extra_attrs=["fontname", "size"])
    ws.sort(key=lambda w: (round(w["top"]), w["x0"]))
    out = []
    for w in ws:
        for l in out:
            if abs(l["top"] - w["top"]) < 1.5 and 0 <= w["x0"] - l["x1"] < max(3, 0.5 * w["size"]) and \
                    ("Bold" in w["fontname"]) == l["bold_all"] and abs(l["size"] - w["size"]) < 0.6:
                l["x1"] = w["x1"]; l["words"].append(w["text"]); l["bottom"] = max(l["bottom"], w["bottom"])
                break
        else:
            out.append({"x0": w["x0"], "x1": w["x1"], "top": w["top"], "bottom": w["bottom"], "size": w["size"],
                        "bold_all": "Bold" in w["fontname"], "words": [w["text"]]})
    return [{"x0": l["x0"], "x1": l["x1"], "top": l["top"], "bottom": l["bottom"], "size": l["size"], "bold": l["bold_all"],
             "text": sp(" ".join(l["words"]))} for l in out]


def join_lines(texts):
    """Join wrapped lines; a line ending in a hyphen joins the next line without a space when that starts lower-case."""
    out = ""
    for t in texts:
        if out.endswith("-") and t[:1].islower():
            out = out + t  # line-end hyphen kept as printed ("Rück-schlagventil", "non-return-valve")
        else:
            out = (out + " " + t).strip()
    return out


def heading(lines):
    """Page heading: the largest bold text (>= 11.5 pt) in the top 150 pt, numbers and the COMET slogan excluded."""
    cand = [l for l in lines if l["bold"] and l["size"] >= 11.5 and l["top"] < 150
            and not NUM.match(l["text"].split(" ")[0]) and "made by COMET" not in l["text"]]
    if not cand:
        return ""
    big = max(round(l["size"]) for l in cand)
    top = sorted([l for l in cand if round(l["size"]) == big], key=lambda l: (l["top"], l["x0"]))
    gaps = [b["top"] - a["top"] for a, b in zip(top, top[1:])]
    if len(gaps) >= 2 and max(gaps) > 1.15 * min(gaps) + 1:
        return None  # two heading blocks on the page (e.g. "Faserfeinfilter ..." and "Schlauchstutzen ..."): ambiguous
    return join_lines([l["text"] for l in top])


def label_of(cands):
    """Row label from bold lines left of the number: one text per label column (German, English), joined with ' / '."""
    cols = []
    for c in sorted(cands, key=lambda c: c["x0"]):
        for col in cols:
            if abs(col[0]["x0"] - c["x0"]) < 3:
                col.append(c); break
        else:
            cols.append([c])
    return " / ".join(join_lines([c["text"] for c in sorted(col, key=lambda c: c["top"])]) for col in cols)


def read_page(lines, pno):
    rows, skipped, held = [], 0, []
    head = None
    for l in lines:
        first = l["text"].split(" ")[0]
        m = NUM.match(first)
        if not m or l["text"] != first:
            # also catch a bold number that shares its line with other text
            if m:
                held.append({"page": pno, "number": m.group(1), "reason": "number shares its line with other text",
                             "text": l["text"]})
            continue
        num = m.group(1)
        if not l["bold"]:
            skipped += 1
            continue
        # tile title: bold lines directly below, same left edge
        title, y, x0 = [], l["bottom"], l["x0"]
        while True:
            nxt = [c for c in lines if abs(c["x0"] - x0) < 3 and -3 <= c["top"] - y < 0.6 * l["size"] + 2 and c["top"] > l["top"] + 2]
            nxt = sorted(nxt, key=lambda c: c["top"])
            if not nxt or not nxt[0]["bold"] or NUM.match(nxt[0]["text"].split(" ")[0]):
                break
            title.append(nxt[0]["text"]); y = nxt[0]["bottom"]
            if len(title) > 4:
                break
        if head is None:
            head = heading(lines)
            if head is None:
                head = False
        if head is False:
            held.append({"page": pno, "number": num, "reason": "page heading has two blocks (ambiguous section)"})
            continue
        if title:
            t = join_lines(title)
            rows.append((pno, num, sp(f"{head} - {t}" if head else t), "tile"))
            continue
        # model matrix
        # model head: nearest bold line above the TOPMOST bold number of this column
        # model head: the nearest bold line above the number must also be the nearest bold line above the TOPMOST bold
        # number of the column (a slogan between two numbers, or a grid of tiles with titles over the images, fails this)
        colnums = [c for c in lines if c["bold"] and abs(c["x0"] - x0) < 3 and NUM.match(c["text"].split(" ")[0])]
        topnum = min(colnums, key=lambda c: c["top"])

        def head_above(y):
            ab = [c for c in lines if c["bold"] and abs(c["x0"] - x0) < 3 and c["top"] < y - 1 and
                  not NUM.match(c["text"].split(" ")[0])]
            return max(ab, key=lambda c: c["top"]) if ab else None
        h1, h2 = head_above(l["top"]), head_above(topnum["top"])
        if h1 is not h2 and (h1 is None or h2 is None or h1["text"] != h2["text"] or abs(h1["top"] - h2["top"]) > 1):
            held.append({"page": pno, "number": num, "reason": "model head ambiguous (text between the column head and the number)",
                         "heads": [h["text"] if h else None for h in (h1, h2)]})
            continue
        model = h1["text"] if h1 else None
        # structural check: a model matrix has >= 2 model heads on one baseline, each directly over a bold number column,
        # and the page heading block at the left margin (pumps catalogue pp 2-10 style)
        if h1 is not None:
            peers = [c for c in lines if c["bold"] and abs(c["top"] - h1["top"]) < 1.5 and c is not h1 and
                     any(abs(n["x0"] - c["x0"]) < 3 and NUM.match(n["text"].split(" ")[0]) and n["bold"] for n in lines)]
            hx = [c for c in lines if c["bold"] and c["size"] >= 11.5 and c["top"] < 150 and c["x0"] < 100]
            if not peers or not hx:
                held.append({"page": pno, "number": num, "reason": "not a model matrix (no peer model heads / heading block)",
                             "head": h1["text"]})
                continue
        left = [c for c in lines if c["bold"] and c["x1"] < x0 - 4 and c["x0"] < 230 and
                not NUM.match(c["text"].split(" ")[0]) and
                (abs(c["top"] - l["top"]) < 2 or (c["top"] < l["top"] and l["top"] - c["bottom"] < 14))]
        # a label block must start on the number's baseline (otherwise it belongs to the row above)
        label = label_of(left) if any(abs(c["top"] - l["top"]) < 2 for c in left) else ""
        if not model or not head:
            held.append({"page": pno, "number": num, "reason": "matrix number without model head or page heading"})
            continue
        if label:
            # a variant-row cell must look like its row: the first line under the number starts like the first line under
            # the other numbers of that row (spec values); a cell with its own text ("Inlinepumpe VIP-INLINE mit Halter")
            # is a different product and is held
            def first_below(n):
                b = [c for c in lines if abs(c["x0"] - n["x0"]) < 3 and n["top"] + 2 < c["top"] < n["bottom"] + 0.6 * n["size"] + 4]
                return min(b, key=lambda c: c["top"])["text"].split(" ")[0] if b else None
            peers_row = [c for c in lines if c is not l and c["bold"] and abs(c["top"] - l["top"]) < 1.5 and
                         NUM.match(c["text"].split(" ")[0])]
            mine = first_below(l)
            if peers_row and mine is not None and mine not in {first_below(c) for c in peers_row}:
                held.append({"page": pno, "number": num, "reason": "cell under the number has its own text (not the row's spec)"})
                continue
        desc = f"{head} {model}" + (f", {label}" if label else "")
        rows.append((pno, num, sp(desc), "matrix"))
    return rows, skipped, held


def read(pages):
    rows, skipped, held = [], 0, []
    for pno, lines in pages:
        r, s, h = read_page(lines, pno)
        rows += r; skipped += s; held += h
    return rows, skipped, held


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    pa = [(i + 1, lines_a(p)) for i, p in enumerate(doc)]
    with pdfplumber.open(pdf) as pl:
        pb = [(i + 1, lines_b(p)) for i, p in enumerate(pl.pages)]
    ra, sa, ha = read(pa)
    rb, sb, hb = read(pb)
    setb = {r[:3] for r in rb}
    seta = {r[:3] for r in ra}
    agree = [r for r in ra if r[:3] in setb]
    held = ha + [{"page": p, "number": n, "reason": "pass A only", "text": d} for p, n, d, _ in ra if (p, n, d) not in setb]
    held += [{"page": p, "number": n, "reason": "pass B only", "text": d} for p, n, d, _ in rb if (p, n, d) not in seta]
    texts = {}
    for p, n, d, k in agree:
        texts.setdefault(n, set()).add(d)
    conflict = {n for n, v in texts.items() if len(v) > 1}
    held += [{"number": n, "reason": "number printed with two texts in the document", "texts": sorted(texts[n])}
             for n in sorted(conflict)]
    lines, done, k = [], set(), 0
    sections = {}
    for p, n, d, kind in agree:
        if n in conflict or n in done:
            continue
        done.add(n); k += 1
        d = d.replace("|", "/")
        if len(d) > 200:
            d = d[:200].rsplit(" ", 1)[0]
        lines.append(f"{p}|{k}|{n}|{d}|{kind}")
    sections = {"tile": "product tile (article number + bold title)", "matrix": "model matrix (page heading + model head + row label)"}
    res = {"file": pdf, "doc": sha, "pages": doc.page_count, "sections": sections, "rows": "\n".join(lines),
           "n_rows": len(lines), "pass_a": len(ra), "pass_b": len(rb), "agree": len(agree), "skipped_not_bold": sa,
           "held": held}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "a": len(ra), "b": len(rb), "agree": len(agree), "rows": len(lines),
                      "held": len(held), "skipped": sa}))


if __name__ == "__main__":
    main(*sys.argv[1:])

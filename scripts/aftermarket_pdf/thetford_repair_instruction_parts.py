"""Two-pass reader for Thetford "Repair instruction" sheets / slides (fridge sheets: "Description: Fin clip" + "Part Number:
623059"; toilet slides: "Description: SC200CW Pump retainer" + "Part number: 23845"). The number in the sheet footer (634522,
633925 ...) is the repair instruction's own document number, never a part, and is not read.

A row = the "Part number:" value and the nearest "Description:" line above it on the same page. Held, never loaded:
- several numbers in one cell ("623615/623616", "2384978/5180116") - which number is which variant is not printed;
- numbers with a colour / variant suffix ("23722-74", "23790-57/58/80/84") or 8 digits on 6-digit fridge sheets ("62304212") -
  Thetford colour-suffix format question for Larry (as for the 2007 / 2012 compendia);
- text after the number in the cell ("631752 SR HEATER 12V 190W") when the sheets give it more than one description;
- a number printed with different descriptions on different pages;
- other numbers in the cell after the part number ("93073 & 24073"), or a description with an unclosed bracket (it runs on).
Pass A: pymupdf page text; pass B: pdfplumber extract_text. Only rows both passes give identically are kept.
usage: python3 -I thetford_repair_instruction_parts.py <pdf> <out.json> "<section label>" [n_start]
"""
import hashlib, json, re, sys

DESC = re.compile(r"^\s*Description\s*:\s*(.+?)\s*$", re.I)
PART = re.compile(r"^\s*Part\s+number\s*:\s*(.+?)\s*$", re.I)
SINGLE = re.compile(r"^\d{5,6}$")


def page_rows(text):
    """A description may wrap ("... (produced after 15 June 2000) Lip" / "seal"): up to two lines between the Description
    line and the Part number line are its continuation; more than two -> the description is not taken (None)."""
    rows, desc, cont = [], None, []
    for line in text.splitlines():
        m = DESC.match(line)
        if m:
            desc, cont = " ".join(m.group(1).split()), []
            continue
        m = PART.match(line)
        if m:
            d = desc if len(cont) <= 2 else None
            if d and cont:
                d = " ".join([d] + cont)
            rows.append((d, " ".join(m.group(1).split())))
            desc, cont = None, []
            continue
        if desc is not None and line.strip():
            cont.append(" ".join(line.split()))
    return rows


def classify(rows_by_page):
    """[(page, desc, cell)] -> kept {number: (page, desc)}, held [..]"""
    kept, held, names = {}, [], {}
    for pg, desc, cell in rows_by_page:
        first = cell.split()[0] if cell else ""
        extra = cell[len(first):].strip()
        if not desc:
            held.append({"page": pg, "cell": cell, "why": "no Description line above"}); continue
        if "/" in first:
            held.append({"page": pg, "cell": cell, "desc": desc, "why": "several numbers in one cell"}); continue
        if not SINGLE.match(first):
            held.append({"page": pg, "cell": cell, "desc": desc, "why": "colour / variant suffix or 8-digit form (format question)"})
            continue
        if re.search(r"\d", extra):
            held.append({"page": pg, "cell": cell, "desc": desc, "why": "other numbers in the cell after the part number"}); continue
        if desc.count("(") != desc.count(")"):
            held.append({"page": pg, "cell": cell, "desc": desc, "why": "description continues past its line (unbalanced bracket)"})
            continue
        name = desc if not extra else f"{desc} ({extra})"
        names.setdefault(first, set()).add(name)
        kept.setdefault(first, (pg, name))
    for n, v in names.items():
        if len(v) > 1:
            held.append({"number": n, "names": sorted(v), "why": "printed with different descriptions"})
            kept.pop(n, None)
    return kept, held


def main(pdf, outp, label, n_start="1"):
    import pymupdf, pdfplumber
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    d, pl = pymupdf.open(pdf), pdfplumber.open(pdf)
    ra = [(i + 1,) + r for i, p in enumerate(d) for r in page_rows(p.get_text())]
    rb = [(i + 1,) + r for i, p in enumerate(pl.pages) for r in page_rows(p.extract_text() or "")]
    ka, ha = classify(ra)
    kb, hb = classify(rb)
    both = {n: v for n, v in ka.items() if kb.get(n) == v}
    lines, n = [], int(n_start)
    for num, (pg, name) in sorted(both.items(), key=lambda x: (x[1][0], x[0])):
        lines.append(f"{pg}|{n}|{num}|{name.replace('|', '/')[:200]}|0")
        n += 1
    out = {"doc": sha, "pages": d.page_count, "agree": bool(lines) and ka == kb, "rows_total": len(both), "numbers": len(lines),
           "held_rows": ha, "pass_diff": {"a_only": sorted(set(ka) - set(both)), "b_only": sorted(set(kb) - set(both))},
           "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "rows": lines, "held": ha, "diff": out["pass_diff"]},
                     ensure_ascii=False)[:3500])


if __name__ == "__main__":
    main(*sys.argv[1:5])

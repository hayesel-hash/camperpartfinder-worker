"""Two-pass reader for the Atwood "SERVICE TANK KIT PART NUMBERS / REPLACEMENT PART REFERENCE" dot matrix (2007 RV Appliance
Service and Parts Manual, printed p40 = split pp 001-093 page 51): one rotated 5-digit kit number per column, water-heater
model rows grouped under upper-case headings (GAS, GAS PILOT-RELIGHT, ... HEAT EXCHANGE) printed further left, a "●" in the
row of every model the kit is listed for.

Each kit number becomes one row: "Service tank kit [<heading>: <models>; ...]" - the models are the printed applicability of
the kit (kept in the name, as for the other Atwood matrices), never a replacement claim. A kit column with no dot is kept
with the bare name; "●" bullets left of the first kit column (notes under the matrix) are not dots; a dot that is not under a
column (more than 8 pt from every column centre) or not on a model row is
reported and the page is not loaded.

Pass A: pymupdf words (rotated headers come out as one word per column; dots are "●" words).
Pass B: pdfplumber chars (rotated header chars grouped by x and read bottom to top; dots are "●" chars; model words from
extract_words).
usage: python3 -I atwood_service_tank_kits.py <pdf> <page (1-based)> <out.json> [n_start] [skip_numbers_file]
"""
import hashlib, json, re, sys

KIT = re.compile(r"^\d{5}$")


def build(headers, dots, words):
    """headers: [(x_centre, number)], dots: [(x_centre, y)], words: [(x0, y, text)] (y = baseline / bottom)"""
    lines = []
    for x0, y, t in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if lines and abs(lines[-1][0] - y) <= 2:
            lines[-1][1].append((x0, t))
        else:
            lines.append([y, [(x0, t)]])
    inmat = [y for x, y in dots if x >= min(h[0] for h in headers) - 15]
    top = min(inmat) - 20 if inmat else 0
    rows, section = [], None
    for y, ws in lines:
        if y < top:
            continue
        ws = [w for w in sorted(ws) if w[0] < min(h[0] for h in headers) - 15]
        if not ws:
            continue
        text = " ".join(t for _, t in ws)
        if ws[0][0] < 85:
            section = text
        else:
            rows.append((y, section, text))
    kits = {n: [] for _, n in headers}
    problems = []
    # "●" list bullets of the notes under the matrix sit left of the first kit column: not matrix dots
    dots = [(x, y) for x, y in dots if x >= min(h[0] for h in headers) - 15]
    for x, y in dots:
        col = min(headers, key=lambda h: abs(h[0] - x))
        row = [r for r in rows if abs(r[0] - y) <= 3]
        if abs(col[0] - x) > 8 or len(row) != 1:
            problems.append({"dot": [round(x, 1), round(y, 1)], "why": "not under one column / on one model row"})
            continue
        kits[col[1]].append((row[0][1], row[0][2]))
    out = []
    for _, n in headers:
        groups = []
        for sec, models in kits[n]:
            if groups and groups[-1][0] == sec:
                groups[-1][1].append(models)
            else:
                groups.append([sec, [models]])
        app = "; ".join(f"{s}: {', '.join(m)}" for s, m in groups)
        out.append((n, "Service tank kit" + (f" [{app}]" if app else "")))
    return out, problems


def pass_a(page):
    ws = page.get_text("words")
    headers = [((w[0] + w[2]) / 2, w[4]) for w in ws if KIT.match(w[4]) and (w[3] - w[1]) > (w[2] - w[0]) * 2]
    dots = [((w[0] + w[2]) / 2, w[3]) for w in ws if w[4] == "●"]
    words = [(w[0], w[3], w[4]) for w in ws if w[4] != "●" and not (KIT.match(w[4]) and (w[3] - w[1]) > (w[2] - w[0]) * 2)]
    return build(sorted(headers), dots, words)


def pass_b(ppage):
    cols = {}
    for c in ppage.chars:
        if not c["upright"] and c["text"].isdigit():
            cols.setdefault(round(c["x0"]), []).append(c)
    headers = []
    for x, cs in sorted(cols.items()):
        n = "".join(c["text"] for c in sorted(cs, key=lambda c: -c["top"]))
        if KIT.match(n):
            headers.append(((min(c["x0"] for c in cs) + max(c["x1"] for c in cs)) / 2, n))
    dots = [((c["x0"] + c["x1"]) / 2, c["bottom"]) for c in ppage.chars if c["text"] == "●"]
    words = [(w["x0"], w["bottom"], w["text"]) for w in ppage.extract_words() if w["upright"] and w["text"] != "●"]
    return build(headers, dots, words)


def main(pdf, page, outp, n_start="1", skip=None):
    import pymupdf, pdfplumber
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    i = int(page) - 1
    doc = pymupdf.open(pdf)
    a, pa = pass_a(doc[i])
    b, pb = pass_b(pdfplumber.open(pdf).pages[i])
    agree = a == b and not pa and not pb
    skipset = set(open(skip).read().split()) if skip else set()
    lines, n = [], int(n_start)
    if agree:
        for num, desc in a:
            if num in skipset:
                continue
            lines.append(f"{page}|{n}|{num}|{desc.replace('|', '/')[:200]}|0")
            n += 1
    out = {"doc": sha, "pages": doc.page_count, "agree": agree, "rows_total": len(a), "numbers": len(lines),
           "held_rows": {"a_only": [r for r in a if r not in b], "b_only": [r for r in b if r not in a],
                         "problems_a": pa, "problems_b": pb},
           "sections": {"0": "Atwood Service Tank Kit Part Numbers, Replacement Part Reference (February 2007)"},
           "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "agree": agree, "kits": len(a), "rows": len(lines), "held": out["held_rows"]},
                     ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:6])

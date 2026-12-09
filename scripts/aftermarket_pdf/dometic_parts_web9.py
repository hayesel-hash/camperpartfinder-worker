"""Two-pass reader for Dometic Parts Web exports that print 9-digit part numbers (Part no | Pos | Qty | Part name | Specification;
the export prints "Part no" LEFT of "Pos"), e.g. RMS8400 / RMS8401 refrigerators (2018), CTS4110 cassette toilet. Pass A: pymupdf
words; pass B: pdfplumber words. Column edges come from the header words of each page; a row starts at a word in the Part-no column
(9 digits or "pnc n0 reqd") and runs to the next one. Output rows are NOT a drop: Larry's 8 Dec 2026 rule loads a 9-digit row only
as evidence for the single 10-digit Dometic part that starts with those digits AND names the same object (checked by hand); every
other row is held, and no 9-digit part is created.
usage: python3 -I dometic_parts_web9.py <pdf> <out.json>"""
import hashlib, json, re, sys
import pymupdf, pdfplumber

NUM9 = re.compile(r"^\d{9}$")


def rows_from(words, page_no):
    """words: (x0, top, x1, bottom, text)"""
    hdr = {w[4]: w for w in words if w[4] in ("Pos", "Qty", "Specification") and 110 < w[1] < 135}
    parts = [w for w in words if w[4] == "Part" and 110 < w[1] < 135]
    if "Pos" not in hdr or len(parts) < 2:
        return []
    x_no = min(p[0] for p in parts) - 3
    x_pos, x_qty = hdr["Pos"][0] - 3, hdr["Qty"][0] - 3
    x_name = max(p[0] for p in parts) - 3
    x_spec = hdr["Specification"][0] - 3
    body = [w for w in words if 135 < w[1] < 790]
    anchors = sorted([w for w in body if x_no <= w[0] < x_pos and (NUM9.match(w[4]) or w[4] == "pnc")], key=lambda w: w[1])
    out = []
    for i, a in enumerate(anchors):
        top = a[1] - 2
        bot = anchors[i + 1][1] - 2 if i + 1 < len(anchors) else 790
        inrow = sorted([w for w in body if top <= w[1] < bot], key=lambda w: (round(w[1]), w[0]))
        pos = " ".join(w[4] for w in inrow if x_pos <= w[0] < x_qty and abs(w[1] - a[1]) < 3)
        qty = " ".join(w[4] for w in inrow if x_qty <= w[0] < x_name and abs(w[1] - a[1]) < 3)
        name = " ".join(w[4] for w in inrow if x_name <= w[0] < x_spec)
        spec = " ".join(w[4] for w in inrow if w[0] >= x_spec)
        num = a[4] if a[4] != "pnc" else "pnc n0 reqd"
        out.append({"page": page_no, "pos": pos, "number": num, "name": " ".join(name.split()), "spec": " ".join(spec.split()), "qty": qty})
    return out


def pass_a(path):
    d = pymupdf.open(path)
    rows, sections = [], {}
    for i, p in enumerate(d):
        ws = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        sec = " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]) if 75 < w[1] < 90 and w[0] > 150)
        if sec:
            sections[i + 1] = sec
        rows += rows_from(ws, i + 1)
    return rows, sections


def pass_b(path):
    rows = []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(keep_blank_chars=False, x_tolerance=1.5)]
            rows += rows_from(ws, i + 1)
    return rows


def main(path, outp):
    a, sections = pass_a(path)
    b = pass_b(path)
    key = lambda r: (r["page"], r["pos"], r["number"], r["name"], r["spec"])
    sb = {key(r) for r in b}
    sa = {key(r) for r in a}
    agree = [r for r in a if key(r) in sb]
    res = {"doc": hashlib.sha256(open(path, "rb").read()).hexdigest(), "sections": sections, "a": len(a), "b": len(b),
           "agree": agree, "only_a": [r for r in a if key(r) not in sb], "only_b": [r for r in b if key(r) not in sa]}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"doc": res["doc"][:16], "a": len(a), "b": len(b), "agree": len(agree), "only_a": len(res["only_a"]),
                      "only_b": len(res["only_b"])}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

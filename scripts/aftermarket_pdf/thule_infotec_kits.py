"""Two-pass reader for Thule "InfoTec" accessory brochure pages (e.g. "Awning Tent Accessories / Installation Kits" 2020-05,
catalogue pp 105-114): product blocks with a grey article-number box beside the product name, plus two matrix layouts.

Rows read (a row = one 6-digit Thule article number):
  1. box line: the number is the first word of a baseline and the next word on that baseline is "Thule" -> name = the rest of
     the baseline ("Thule Mosquito - Side").
  2. colour matrix: a baseline holding >= 3 numbers and a row label at its left (LENGTH column, e.g. "3.00 m") -> name =
     "<page heading> - <row label> - <column header>", the column header being the upper-case word over the number's column
     on the table's header baseline (WHITE / ANODISED / ANTHRACITE); weights are not kept.
  3. label-row matrix: a baseline holding >= 3 numbers and nothing else, under a baseline of labels -> name =
     "<page heading> - <table title> <label over the number>" ("Thule Windslip - awning tent length 3.00 m").
The page heading is the nearest line of large type (word height > 16 pt) above the table.  Anything else holding a number
is not loaded: the QuickFit overview grid (fitment, "307205 | 307206"), "3012XX" placeholders, the curtain set table
("301563 Set 1 4 2 0 Thule Residence G3 ..."), numbers named only in running text ("Thule LED Strip Sideways - 301660").
Pass A: pymupdf words; pass B: pdfplumber words.  Rows are kept only when both passes give the same (number, name).
usage: python3 -I thule_infotec_kits.py <pdf> <out.json>
"""
import hashlib, json, re, sys

NUM = re.compile(r"^\d{6}$")


def clean(s):
    return " ".join(s.split())


def baselines(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(yc, sorted(ws, key=lambda w: w[0])) for yc, ws in out]


def heading_above(words, y):
    big = [w for w in words if (w[3] - w[1]) > 16 and w[3] < y]
    if not big:
        return ""
    bl = baselines(big)
    return clean(" ".join(w[4] for w in bl[-1][1]))


def overlaps(a, b, pad=4):
    return a[0] - pad < b[2] and b[0] - pad < a[2]


def read_page(words):
    rows, held = [], []
    bls = baselines(words)
    for i, (yc, ws) in enumerate(bls):
        nums = [w for w in ws if NUM.match(w[4])]
        if not nums:
            continue
        if len(nums) == 1 and ws[0] is nums[0] and len(ws) > 1 and ws[1][4] == "Thule":
            rows.append((nums[0][4], clean(" ".join(w[4] for w in ws[1:]))))
            continue
        if len(nums) >= 3:
            other = [w for w in ws if not NUM.match(w[4])]
            head = heading_above(words, yc)
            if other and all(w[2] < nums[0][0] for w in other):
                label = clean(" ".join(w[4] for w in other if w[0] < nums[0][0] - 60 or True))
                # row label = the first cell (LENGTH column): words left of the first weight value
                label = clean(" ".join(w[4] for w in other[:2]))
                for n in nums:
                    col = [w for _, ws2 in bls if _ < yc for w in ws2
                           if overlaps(n, w) and re.fullmatch(r"[A-Z]{3,}", w[4]) and yc - _ < 120]
                    if len(col) != 1:
                        held.append((n[4], "no single column header over the number", label))
                        continue
                    rows.append((n[4], clean(f"{head} - {label} - {col[0][4]}")))
                continue
            if not other and i > 0:
                ylab, labs = bls[i - 1]
                title = bls[i - 2][1] if i > 1 else []
                ttl = clean(" ".join(w[4] for w in title)) if all(not NUM.match(w[4]) for w in title) else ""
                for n in nums:
                    lab = [w for w in labs if overlaps(n, w, pad=2)]
                    if not lab or any(NUM.match(w[4]) for w in lab):
                        held.append((n[4], "no label over the number", ""))
                        continue
                    rows.append((n[4], clean(f"{head} - {ttl.lower()} {' '.join(w[4] for w in lab)}")))
                continue
        for n in nums:
            held.append((n[4], "number outside a box line or matrix", clean(" ".join(w[4] for w in ws))))
    return rows, held


def pass_a(path):
    import pymupdf
    return [read_page([(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]) for p in pymupdf.open(path)]


def pass_b(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return [read_page([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words()]) for p in pdf.pages]


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    rows, held, n = [], [], 0
    for pi, ((ra, ha), (rb, hb)) in enumerate(zip(a, b)):
        sb, sa = set(rb), set(ra)
        for r in ra:
            if r in sb:
                n += 1
                rows.append(f"{pi + 1}|{n}|{r[0]}|{r[1]}|1")
            else:
                held.append({"page": pi + 1, "number": r[0], "reason": "pass B differs", "a": r[1]})
        for r in rb:
            if r not in sa:
                held.append({"page": pi + 1, "number": r[0], "reason": "pass A differs", "b": r[1]})
        for h in ha:
            held.append({"page": pi + 1, "number": h[0], "reason": h[1], "text": h[2]})
    json.dump({"doc": sha, "pages": len(a), "agree": not any(h["reason"].startswith("pass") for h in held),
               "rows": "\n".join(rows), "held": held}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

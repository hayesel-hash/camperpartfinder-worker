"""Reader for the "Gas Struts & Accessories" table of the AP Products Hardware Catalog 2019 (printed page 24).

AP Products (Elkhart, sells through wholesale distributors; its catalogue lists its own "Part#" numbers) prints two
tables side by side with the header
    Suspa No. | Part# | P1 Force | Stroke Length | Extended Length | Refer to Fit Chart | Stud Dia.
and a "Fit Chart" legend (1 MH - Motor Homes ... 9 Goshen Coach).  The page names Suspa only in the column header;
each row pairs a Suspa number (C-16-NNNNN[A]) with AP's own number (010-NNN).  The pair is staged as AP Products'
cross-reference (relation 'replaces': the publisher's part stated against the Suspa number); force / stroke / length /
stud diameter and the fit-chart codes (decoded) are qualifiers - the applications are fitment, never interchangeability.
A pair printed twice (C-16-21871 / 010-602) is staged once; a pair printed twice with different values is held.

Two passes that must agree: A = pymupdf words, B = pdfplumber words; rows are rebuilt from the y position of the
Suspa number in each half-page (column split at the page centre).

usage: python3 -I ap_products_suspa_struts.py <pdf> <pdf_page_1based> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

SUSPA = re.compile(r"^C-16-\d{5}[A-Z]?$")
APNO = re.compile(r"^010-\d{3}$")
FIT = {"1": "MH - Motor Homes", "2": "TT - Travel Trailer", "3": "TC - Tent Camper", "4": "ST - Snowmobile Trailer",
       "5": "TL - Truck Lids", "6": "Truck Cap Door / Windows", "7": "Cargo Trailer", "8": "Catering Truck",
       "9": "Goshen Coach"}


def rows_from(words, mid):
    """words: (x0, top, x1, text).  Returns list of dicts, one per Suspa number."""
    out = []
    for half in (0, 1):
        ws = [w for w in words if (w[0] >= mid) == bool(half)]
        anchors = [w for w in ws if SUSPA.match(w[3])]
        for a in anchors:
            line = sorted([w for w in ws if abs(w[1] - a[1]) < 4], key=lambda w: w[0])
            toks = [w[3] for w in line]
            i = toks.index(a[3])
            rest = toks[i + 1:]
            out.append({"suspa": a[3], "tokens": rest, "half": half, "y": round(a[1])})
    return out


def parse(r):
    t = r["tokens"]
    if not t or not APNO.match(t[0]):
        return None, "no AP Part# beside the Suspa number"
    ap = t[0]
    s = " ".join(t[1:])
    m = re.match(r"^(\d+) lbs\.\s+(\d+\.\d+)”\s+(\d+\.\d+)”\s+(.*?)\s*(\d+mm)$", s)
    if not m:
        return None, "row values not in the expected shape: " + s
    fit = m.group(4).strip()
    q = {"p1_force": m.group(1) + " lbs.", "stroke_length": m.group(2) + "”", "extended_length": m.group(3) + "”",
         "stud_diameter": m.group(5), "fit_chart": fit}
    codes = fit.split("-") if re.fullmatch(r"\d(?:-\d)*", fit) else []
    if codes:
        q["applications"] = [FIT[c] for c in codes]
    elif fit not in ("-", "w/clip"):
        return None, "unrecognised fit-chart cell: " + fit
    if fit == "w/clip":
        q["note"] = "w/clip"
    return {"suspa": r["suspa"], "ap": ap, "q": q, "y": r["y"], "half": r["half"]}, None


def pass_a(pdf, pno):
    page = pymupdf.open(pdf)[pno]
    words = [(w[0], w[1], w[2], w[4]) for w in page.get_text("words")]
    return rows_from(words, page.rect.width / 2)


def pass_b(pdf, pno):
    with pdfplumber.open(pdf) as d:
        page = d.pages[pno]
        cx, cy = float(page.cropbox[0]), float(page.cropbox[1])
        words = [(w["x0"] - cx, w["top"] - cy, w["x1"] - cx, w["text"]) for w in page.extract_words(x_tolerance=1.5)]
        return rows_from(words, float(page.width) / 2)


def main(pdf, pno1, out):
    pno = int(pno1) - 1
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    res = {}
    for name, fn in (("a", pass_a), ("b", pass_b)):
        parsed, bad = [], []
        for r in fn(pdf, pno):
            p, why = parse(r)
            (parsed.append(p) if p else bad.append({"suspa": r["suspa"], "why": why}))
        res[name] = (parsed, bad)
    key = lambda p: json.dumps([p["suspa"], p["ap"], p["q"]], sort_keys=True, ensure_ascii=False)
    ka = sorted(key(p) for p in res["a"][0])
    kb = sorted(key(p) for p in res["b"][0])
    agree = ka == kb and not res["a"][1] and not res["b"][1]
    staged, held, seen = [], [], {}
    for p in res["a"][0]:
        k = (p["suspa"], p["ap"])
        if k in seen:
            if key(seen[k]) != key(p):
                held.append({**p, "hold": "pair printed twice with different values"})
            continue
        seen[k] = p
    by_suspa, by_ap = {}, {}
    for p in seen.values():
        by_suspa.setdefault(p["suspa"], []).append(p)
        by_ap.setdefault(p["ap"], []).append(p)
    for p in seen.values():
        if len(by_suspa[p["suspa"]]) > 1 or len(by_ap[p["ap"]]) > 1:
            held.append({**p, "hold": "number paired with two different numbers on the page"})
        else:
            staged.append(p)
    json.dump({"sha256": sha, "pdf_page": pno + 1, "agree": agree, "staged": staged, "held": held,
               "bad_a": res["a"][1], "bad_b": res["b"][1]}, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"sha256": sha, "rows_a": len(res["a"][0]), "rows_b": len(res["b"][0]), "agree": agree,
                      "staged": len(staged), "held": len(held), "bad_a": len(res["a"][1]), "bad_b": len(res["b"][1])}))


if __name__ == "__main__":
    main(*sys.argv[1:4])

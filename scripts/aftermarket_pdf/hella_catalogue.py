"""HELLA caravan / motorhome catalogue (2019 "Product overview caravans and motorhomes"): product titles for the
number rows read by `number_desc_lines.py`.

Layout: a product block starts with its title in the Medium weight (e.g. "Bi-LED low and high beam headlamp L 5570,
2nd generation"), then Light-weight text, spec rows (Medium label + Light value on the same line: "Rated voltage",
"ECE test mark" ...), then number rows (Medium number + Light variant text). "Spare parts" / "Spare parts/accessories"
is a Medium sub-heading inside a block.

Title of a row = the nearest Medium-weight line above the number, in the number's column (left edge within 3 pt),
that is not a number and has no other text on its line (so spec labels are skipped). When that line is a
"Spare parts..." sub-heading, the product title above it is used and the row is marked as a spare part.
Pass A takes the fonts from pymupdf spans, pass B from pdfplumber chars (fontname); both must give the same title.

usage: python -I hella_catalogue.py <pdf>  -> JSON {rows, disagree} on stdout
"""
from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pdfplumber  # noqa: E402
import pymupdf  # noqa: E402

import number_desc_lines as ndl  # noqa: E402

PAT = ndl.PATTERNS["hella"]
SPARE = re.compile(r"^spare parts", re.I)


def _norm(t: str) -> str:
    return ndl.norm(t)


def _below(lines: list[dict], l: dict) -> dict | None:
    under = [o for o in lines if abs(o["x0"] - l["x0"]) < 3 and l["top"] + 1 < o["top"] < l["top"] + 40]
    return min(under, key=lambda o: o["top"]) if under else None


def _title_for(lines: list[dict], num_x: float, num_top: float) -> tuple[str, bool, str]:
    """lines: [{x0, x1, top, text, medium, alone}] for one page. Returns (title, spare, group): the product
    title (a Medium line alone on its line whose next line in the column is Light text), whether a "Spare
    parts" sub-heading lies between title and number, and the Medium sub-heading printed over the variant
    column (e.g. "With bracket and switch") nearest above the number, if any."""
    col = [l for l in lines if abs(l["x0"] - num_x) < 3 and l["top"] < num_top - 1 and not PAT.match(l["text"])
           and l["medium"] and l["alone"]]
    col.sort(key=lambda l: l["top"])
    spare = False
    title = None
    while col:
        t = col.pop()
        if SPARE.match(t["text"]):
            spare = True
            continue
        nxt = _below(lines, t)
        if nxt is not None and not nxt["medium"]:
            title = t
            break
    if title is None:
        return "", spare, ""
    me = [l for l in lines if abs(l["top"] - num_top) < 2 and l["x0"] > num_x + 20]
    group = ""
    if me:
        dx = min(me, key=lambda l: l["x0"])["x0"]
        g = [l for l in lines if l["medium"] and l["alone"] and abs(l["x0"] - dx) < 3
             and title["top"] < l["top"] < num_top - 1 and not PAT.match(l["text"])]
        if g:
            group = max(g, key=lambda l: l["top"])["text"]
    return title["text"], spare, group


def _mark_alone(lines: list[dict]) -> None:
    for l in lines:
        l["alone"] = not any(o is not l and abs(o["top"] - l["top"]) < 2 and o["x0"] > l["x1"] + 3
                             and o["x0"] - l["x1"] < 200 for o in lines)


def lines_a(page) -> list[dict]:
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans:
                continue
            out.append({"x0": spans[0]["bbox"][0], "x1": spans[-1]["bbox"][2], "top": spans[0]["bbox"][1],
                        "text": _norm(" ".join(s["text"] for s in spans)),
                        "medium": "Medium" in spans[0]["font"] and round(spans[0]["size"]) == 8})
    _mark_alone(out)
    return out


def lines_b(page) -> list[dict]:
    words = page.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5)
    segs: list[list[dict]] = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if segs and abs(segs[-1][-1]["top"] - w["top"]) < 2 and w["x0"] - segs[-1][-1]["x1"] < 12 \
                and w["fontname"] == segs[-1][-1]["fontname"]:
            segs[-1].append(w)
        else:
            segs.append([w])
    out = [{"x0": s[0]["x0"], "x1": s[-1]["x1"], "top": s[0]["top"], "text": _norm(" ".join(w["text"] for w in s)),
            "medium": "Medium" in s[0]["fontname"] and round(s[0]["size"]) == 8} for s in segs]
    _mark_alone(out)
    return out


def read(pdf: str) -> dict:
    a = ndl.pass_a(pdf, PAT, None)
    b = ndl.pass_b(pdf, PAT, None)
    cmp = ndl.compare(a, b)
    doc = pymupdf.open(pdf)
    plum = pdfplumber.open(pdf)
    cache: dict[int, tuple] = {}
    rows, disagree = [], []
    seen: dict[tuple, int] = {}
    for r in cmp["agree"]:
        p = r["page"]
        if p not in cache:
            cache[p] = (lines_a(doc[p - 1]), lines_b(plum.pages[p - 1]))
        la, lb = cache[p]
        # the k-th occurrence of this printed number on the page (numbers can repeat on a page)
        k = seen.get((p, r["printed"]), 0)
        seen[(p, r["printed"])] = k + 1
        na = [l for l in la if l["text"].startswith(r["printed"])]
        nb = [l for l in lb if l["text"].startswith(r["printed"].split(" ")[0]) and
              _norm(" ".join(x["text"] for x in lb if abs(x["top"] - l["top"]) < 2 and x["x0"] >= l["x0"]
                             and x["x0"] - l["x0"] < 60)).startswith(r["printed"])]
        if len(na) <= k or len(nb) <= k:
            disagree.append({**r, "why": "number line not located"})
            continue
        ta = _title_for(la, na[k]["x0"], na[k]["top"])
        tb = _title_for(lb, nb[k]["x0"], nb[k]["top"])
        if ndl.squash(ta[0]) != ndl.squash(tb[0]) or ta[1] != tb[1] or not ta[0]:
            disagree.append({**r, "why": "title", "title_a": ta, "title_b": tb})
            continue
        if ndl.squash(ta[2]) != ndl.squash(tb[2]):
            disagree.append({**r, "why": "group", "title_a": ta, "title_b": tb})
            continue
        rows.append({**r, "title": ta[0], "spare": ta[1], "group": ta[2]})
    return {"rows": rows, "disagree": disagree, "not_agreed": {k: v for k, v in cmp.items() if k != "agree"}}


def name(row: dict) -> str:
    d = ", ".join(x for x in (row.get("group", ""), row["description"]) if x)
    t = row["title"] + (" - spare part" if row["spare"] else "")
    return (t + ": " + d)[:200] if d else t[:200]


if __name__ == "__main__":
    res = read(sys.argv[1])
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)
    print(f"\n# rows={len(res['rows'])} disagree={len(res['disagree'])} "
          f"not_agreed={sum(len(v) for v in res['not_agreed'].values())}", file=sys.stderr)

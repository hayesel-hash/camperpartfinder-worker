"""Dometic "NEW FOR OLD - SIMPLY SWAP" refrigerator swap guide (EU 2026, InDesign, A3 spreads).

Each card: a DOMETIC "MODEL" list of old Dometic models, a "THETFORD" / "MODEL" list of old Thetford models,
and a small table (Model | W x H x D (mm) | Technology | Volume | SKU) for the current Dometic refrigerator
that Dometic says "best suits your size requirements" (p2).  This reader returns, per card, the Dometic
model / SKU cells and the THETFORD list items (old Dometic models are the same maker and are not read).

Geometry: a card is anchored on its bold "THETFORD" heading; the card's table "Model" label is the nearest
"Model" word to the right (60-160 pt) within 25 pt vertically; the THETFORD list is the words below the
"MODEL" sub-header, left of the label, down to the card's "SKU" row bottom + 6 pt (the RCD footnote sits lower).  List lines are split at
"/"; each line ends an item.

Two independent passes (pymupdf words, pdfplumber words); a card is returned only when both agree.
Items are classified, never repaired:
  ok           N3112A / T2160 (letter + digits + optional letter)
  ok_variant   "T1090 Floor level" -> number T1090, variant "Floor level"
  held         anything else ("N4175E+", "N100 1P", "N3100A-", "N4145E+ N4145A", empty)
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

OK = re.compile(r"^[NT]\d{3,4}[A-Z]?$")
VARIANT = re.compile(r"^(T\d{4}) ((?:Floor|Eye) level)$")


def _cards(words: list[tuple[float, float, float, float, str]]) -> list[dict]:
    heads = sorted([w for w in words if w[4] == "THETFORD"], key=lambda w: (round(w[1] / 20), w[0]))
    cards = []
    for h in heads:
        hx = (h[0] + h[2]) / 2
        labels = [w for w in words if w[4] == "Model" and 60 < w[0] - h[0] < 160 and abs(w[1] - h[1]) < 25]
        if len(labels) != 1:
            cards.append({"error": f"model label not found for THETFORD at {h[0]:.0f},{h[1]:.0f}"})
            continue
        lab = labels[0]
        lx = lab[0]

        def right_of(name: str) -> tuple[str, float]:
            ls = [w for w in words if w[4] == name and abs(w[0] - lx) < 15 and w[1] >= lab[1] - 1 and w[1] < lab[1] + 110]
            if not ls:
                return "", 0.0
            lw = min(ls, key=lambda w: w[1])
            ys = (lw[1] + lw[3]) / 2
            vals = sorted([w for w in words if lw[2] + 5 < w[0] and w[2] <= lx + 125 and abs((w[1] + w[3]) / 2 - ys) < 5],
                          key=lambda w: w[0])
            return " ".join(w[4] for w in vals), lw[3]

        model, _ = right_of("Model")
        sku, sku_bottom = right_of("SKU")
        vol, _ = right_of("Volume")
        tech, _ = right_of("Technology")
        # W x H x D value sits between the "W" line and the "(mm)" line
        wl = [w for w in words if w[4] == "W" and abs(w[0] - lx) < 10 and lab[1] < w[1] < lab[1] + 40]
        dims = ""
        if wl:
            y0 = wl[0][1] - 2
            y1 = y0 + 22
            dv = sorted([w for w in words if lx + 35 < w[0] and w[2] <= lx + 125 and y0 <= (w[1] + w[3]) / 2 <= y1],
                        key=lambda w: w[0])
            dims = " ".join(w[4] for w in dv)
        subs = [w for w in words if w[4] == "MODEL" and abs((w[0] + w[2]) / 2 - hx) < 20 and 0 < w[1] - h[1] < 40]
        if not subs:
            cards.append({"error": f"MODEL sub-header missing under THETFORD at {h[0]:.0f},{h[1]:.0f}"})
            continue
        top = subs[0][3]
        bottom = sku_bottom + 6
        lw = [w for w in words if top < (w[1] + w[3]) / 2 < bottom and abs((w[0] + w[2]) / 2 - hx) < 85 and w[2] < lx - 2]
        lines: list[list] = []
        for w in sorted(lw, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
            ym = (w[1] + w[3]) / 2
            if lines and abs(lines[-1][0] - ym) < 3:
                lines[-1][1].append(w)
            else:
                lines.append([ym, [w]])
        items: list[str] = []
        for _, ws in lines:
            text = " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]))
            items.extend(p.strip() for p in text.split("/"))
        cards.append({"heading_xy": [round(h[0]), round(h[1])], "model": model, "dims_wxhxd_mm": dims,
                      "technology": tech, "volume": vol, "sku": sku, "items": items})
    return cards


def classify(item: str) -> dict:
    s = item.replace("​", "").strip()
    if OK.match(s):
        return {"printed": s, "number": s, "state": "ok"}
    m = VARIANT.match(s)
    if m:
        return {"printed": s, "number": m.group(1), "variant": m.group(2), "state": "ok_variant"}
    return {"printed": s, "number": None, "state": "held"}


def pass_a(path: str, page: int) -> list[dict]:
    doc = pymupdf.open(path)
    ws = [(w[0], w[1], w[2], w[3], w[4].replace("​", "")) for w in doc[page - 1].get_text("words")]
    return _cards([w for w in ws if w[4]])


def pass_b(path: str, page: int) -> list[dict]:
    with pdfplumber.open(path) as pdf:
        ws = pdf.pages[page - 1].extract_words(x_tolerance=1.5, keep_blank_chars=False)
    ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"].replace("​", "")) for w in ws]
    return _cards([w for w in ws if w[4]])


def _norm(cards: list[dict]) -> list:
    return [(c.get("model"), c.get("sku"), c.get("dims_wxhxd_mm"), c.get("volume"),
             tuple(re.sub(r"\s+", " ", i) for i in c.get("items", [])), c.get("error")) for c in cards]


def read(path: str, pages: list[int]) -> dict:
    out = {"cards": [], "disagree": []}
    for pg in pages:
        a, b = pass_a(path, pg), pass_b(path, pg)
        na, nb = _norm(a), _norm(b)
        if na != nb:
            out["disagree"].append({"page": pg, "a": na, "b": nb})
            continue
        for c in a:
            if "error" in c:
                out["disagree"].append({"page": pg, "error": c["error"]})
                continue
            c["page"] = pg
            c["classified"] = [classify(i) for i in c["items"]]
            out["cards"].append(c)
    return out


if __name__ == "__main__":
    pdf = sys.argv[1]
    pages = [int(p) for p in sys.argv[2].split(",")] if len(sys.argv) > 2 else [3, 4, 5]
    print(json.dumps(read(pdf, pages), indent=1, ensure_ascii=False))

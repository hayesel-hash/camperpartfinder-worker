"""Progressive Dynamics "Reliable Power Conversion Products & Accessories" catalogue (2020, (c) 2018, 29 pp;
supplied as ChatGPT splits pp 001-009 / 010-020 / 021-029): PD's own model numbers on the product pages.

The pages are free-form marketing layouts, so only model numbers printed with a label are read:
  "Retail Model PD9180AV*", "OEM Model PD9180A*", "OEM ModelPD9245-C", "OEM/Retail PD2180V", "OEM: PD5110010Q",
  "MODELS: PD1610, PD1610-J", "MODEL NO.: PD1618", "Model #PD4655V replaces ...", "Model PD4045CSV, Weight: ...",
  "Retail Models: PD4045KV & PD4060KV", "PD4560 Converter" (spec block), "PD4655V : 55 AMP".
Series names in running text ("PD9100L Series", "PD4000, PD4100 ... series", "PD1600 PURE SINE WAVE") carry no label
and are never read as models.

Per model: the page heading (largest text at the top), the role as printed (retail / OEM / OEM-retail / model /
replacement converter section / converter) and the output current where the page ties one to the model:
the "Output: ... NN Amp" line of the same block (up to 5 lines below, same column), else ": NN AMP" on the label
line, else the nearest "NN AMP" sub-heading above in the same column (within 150 pt). Conflicting currents -> hold.

Pass A: pymupdf text lines (dict layer). Pass B: pdfplumber words grouped into line segments (a gap > 25 pt splits
a baseline into column segments). Only rows on which both passes give the same number, role and current are loaded.

The product names come from the catalogue's own PRODUCT INDEX (printed p3), keyed by the page heading.

usage: python3 -I pd_catalogue_models.py <pdf> [<pdf> ...]   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

NUM = r"PD\d{2,}[0-9A-Z]*(?:-[0-9A-Z]+)*"
NUM_RE = re.compile(NUM)
LABEL = re.compile(
    r"(?P<label>Retail Models?:?|OEM/Retail|OEM Model:?|OEM:|Retail Model:?|MODELS?:|MODEL NO\.:|Model\s*#?)\s*"
    r"(?P<nums>" + NUM + r"(?:\s*(?:,|&|and)\s*" + NUM + r")*)", re.I
)
LABEL_ALONE = re.compile(r"^(?P<label>Retail Models?|OEM Models?|MODELS?)\s*:?\s*$", re.I)
NUM_LIST = re.compile(r"^(?P<nums>" + NUM + r"(?:\s*(?:,|&|and)\s*" + NUM + r")*)\*?$")
NUM_ALONE = re.compile(r"^(?P<num>" + NUM + r")\*?$")
CONVERTER = re.compile(r"^(?P<num>" + NUM + r")\s+Converter\b")
COLON_AMP = re.compile(r"(?P<num>" + NUM + r")\s*:\s*(?P<amp>\d+)\s*AMP\b")
OUTPUT_AMP = re.compile(r"VDC,?\s*(?P<amp>\d+)[\s-]*Amps?\b", re.I)
AMP_HEAD = re.compile(r"^(?P<amp>\d+)\s+AMP$")

# PRODUCT INDEX, printed p3 ("PRODUCT INDEX OEM & RETAIL"), keyed by the series word of the page heading.
INDEX_NAMES = {
    "1600": "Inteli-Power 1600 Series Watts Inverter",
    "4000": "Inteli-Power 4000 AC/DC Power Distribution Panel/Converter",
    "4100": "Inteli-Power 4100 AC/DC Power Distribution Panel/Converter",
    "4500": "Inteli-Power 4500 AC/DC Power Distribution Panel/Converter",
    "4600": "Inteli-Power 4600 Series Converter/Charger Upgrade",
    "9200": "Inteli-Power 9200 Series Converter/Chargers",
    "9100": "Inteli-Power 9100 Series Converter/Chargers",
    "24 VOLT": "Inteli-Power 24 Volt Power Converter/Charger",
    "9100L": "Inteli-Power 9100L Series Converters for Lithium Batteries",
    "2100": "Inteli-Power 2100 Series Electronic Converter/Chargers",
    "5100 & 5200": "5100 & 5200 Series Automatic Transfer Switches",
}


def series_key(heading: str) -> str | None:
    h = heading.upper()
    for k in ("5100 & 5200", "9100L", "24 VOLT", "1600", "4000", "4100", "4500", "4600", "9200", "9100", "2100"):
        if k in h:
            return k
    return None


def role_of(label: str, num: str, page_text: str) -> str:
    l = label.lower().replace(" ", "")
    if num.endswith("CSV") and "Replacement Converter Section" in page_text:
        return "replacement converter section"
    if l.startswith("oem/retail"):
        return "OEM / retail model"
    if l.startswith("oem"):
        return "OEM model"
    if l.startswith("retail"):
        return "retail model"
    if l.startswith("converter"):
        return "converter"
    return "model"


def read_lines(lines, page_text):
    """lines: list of (x0, top, text) in reading order of the page (sorted by top, then x0)."""
    found = {}
    holds = []

    def amp_for(i, num, role):
        x0, top, text = lines[i]
        amps = set()
        m = COLON_AMP.search(text)
        if m and m.group("num") == num:
            amps.add(m.group("amp"))
        if role == "replacement converter section":
            return amps          # the page ties a weight, not a current, to these lines
        cands = []
        for j in range(len(lines)):
            if j == i:
                continue
            x1, t1, tx = lines[j]
            if not (top - 12 <= t1 <= top + 75) or not (x0 - 90 <= x1 <= x0 + 200):
                continue
            mo = OUTPUT_AMP.search(tx)
            if mo:
                cands.append((round(t1 / 3), abs(x1 - x0), t1, mo.group("amp")))
        # a later labelled model in the same column closes this model's block
        stop = min([t1 for j, (x1, t1, tx) in enumerate(lines)
                    if j != i and t1 > top + 2 and abs(x1 - x0) <= 90 and (LABEL.search(tx) or CONVERTER.search(tx))],
                   default=1e9)
        cands = sorted(c for c in cands if c[2] < stop)
        if cands:
            amps.add(cands[0][3])
        if not amps:
            for j in range(i - 1, -1, -1):
                x1, t1, tx = lines[j]
                if top - t1 > 150:
                    break
                if abs(x1 - x0) > 90:
                    continue
                mh = AMP_HEAD.match(tx.strip())
                if mh:
                    amps.add(mh.group("amp"))
                    break
        return amps

    for i, (x0, top, text) in enumerate(lines):
        hits = []
        for m in LABEL.finditer(text):
            for n in NUM_RE.findall(m.group("nums")):
                hits.append((n, m.group("label")))
        m = CONVERTER.search(text)
        if m:
            hits.append((m.group("num"), "Converter"))
        m = COLON_AMP.search(text)
        if m and not hits:
            hits.append((m.group("num"), "Model"))
        if not hits and NUM_LIST.match(text):
            # label printed alone on the line above ("Retail Models:" / "PD4045KV & PD4060KV")
            for j in range(i - 1, -1, -1):
                x1, t1, tx = lines[j]
                if top - t1 > 20:
                    break
                if abs(x1 - x0) <= 60 and LABEL_ALONE.match(tx):
                    hits += [(n, LABEL_ALONE.match(tx).group("label")) for n in NUM_RE.findall(text)]
                    break
        if not hits and NUM_ALONE.match(text):
            # a bare model line directly over its own "NN VDC, NN Amp" line (24 Volt page)
            for j in range(i + 1, len(lines)):
                x1, t1, tx = lines[j]
                if t1 - top > 50:
                    break
                if abs(x1 - x0) <= 40 and OUTPUT_AMP.search(tx) and not NUM_RE.search(tx):
                    hits.append((NUM_ALONE.match(text).group("num"), "Model"))
                    break
        for n, label in hits:
            role = role_of(label, n, page_text)
            amps = amp_for(i, n, role)
            if len(amps) > 1:
                holds.append({"number": n, "reason": f"currents disagree: {sorted(amps)}"})
                continue
            rec = {"role": role, "amp": next(iter(amps)) if amps else None}
            prev = found.get(n)
            if prev is None:
                found[n] = rec
            elif prev != rec:
                # the same number printed twice on a page (caption + spec block): keep the more specific reading
                merged = dict(prev)
                if prev["amp"] is None:
                    merged["amp"] = rec["amp"]
                elif rec["amp"] not in (None, prev["amp"]):
                    holds.append({"number": n, "reason": f"printed with two currents on the page: {prev['amp']} / {rec['amp']}"})
                    found[n] = {"role": "HOLD", "amp": None}
                    continue
                if prev["role"] in ("model", "converter") and rec["role"] not in ("model", "converter"):
                    merged["role"] = rec["role"]
                found[n] = merged
    return found, holds


def pass_a(page):
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if t:
                lines.append((round(l["bbox"][0], 1), round(l["bbox"][1], 1), " ".join(t.split())))
    lines.sort(key=lambda r: (round(r[1] / 3), r[0]))
    return lines


def pass_b(ppage):
    words = ppage.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
    rows = {}
    for w in words:
        key = round(w["top"] / 3)
        rows.setdefault(key, []).append(w)
    lines = []
    for key in sorted(rows):
        ws = sorted(rows[key], key=lambda w: w["x0"])
        seg = [ws[0]]
        for w in ws[1:]:
            if w["x0"] - seg[-1]["x1"] > 25:
                lines.append((round(seg[0]["x0"], 1), round(seg[0]["top"], 1), " ".join(s["text"] for s in seg)))
                seg = [w]
            else:
                seg.append(w)
        lines.append((round(seg[0]["x0"], 1), round(seg[0]["top"], 1), " ".join(s["text"] for s in seg)))
    lines.sort(key=lambda r: (round(r[1] / 3), r[0]))
    return lines


def heading_of(page) -> str:
    parts = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["size"] >= 17 and s["bbox"][1] < 40 and s["text"].strip():
                    parts.append(s["text"].strip())
    return " ".join(parts).replace("®", "").strip()


def read(path: str) -> dict:
    doc = pymupdf.open(path)
    pl = pdfplumber.open(path)
    rows, held, disagree = [], [], []
    for i, page in enumerate(doc):
        text = page.get_text()
        heading = heading_of(page)
        a, ha = read_lines(pass_a(page), text)
        b, hb = read_lines(pass_b(pl.pages[i]), text)
        for h in ha + hb:
            held.append({"page": i + 1, **h})
        key = series_key(heading)
        for n in sorted(set(a) | set(b)):
            ra, rb = a.get(n), b.get(n)
            if ra != rb or ra is None or ra["role"] == "HOLD":
                disagree.append({"page": i + 1, "number": n, "a": ra, "b": rb})
                continue
            if key is None:
                held.append({"page": i + 1, "number": n, "reason": f"page heading not in the product index: {heading!r}"})
                continue
            desc = INDEX_NAMES[key] + f" - {ra['role']}"
            if ra["amp"]:
                desc += f", {ra['amp']} A"
            rows.append({"page": i + 1, "number": n, "description": desc, "section": INDEX_NAMES[key],
                         "heading": heading})
        # every labelled-looking PD token must be accounted for
    return {"file": path.rsplit("/", 1)[-1], "pages": doc.page_count, "rows": rows, "held": held,
            "disagree": disagree}


def main(argv):
    out = [read(p) for p in argv[1:]]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

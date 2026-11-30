"""Whale (Munster Simms) product sheets that list pump models per plug type, e.g. "Exterior Water Pump Range"
(ref ah_ps_wmaster_ext_range_v1_0314, 2 pp, 2014):

  Your Whale Watermaster(R) with Easi-Push(TM) Plug includes:
  * Easi-Push(TM) Plug
  * Premium (EP1312) or High Flow Pump (EP1612)

Each model gets "<product> with <plug> Plug - <Premium | High Flow> pump". The page-1 "Compatible with <other maker's
socket / filter housing>" lines are plug-to-socket fitment and are NOT read (never interchangeability).

Pass A: pymupdf plain text (one text block per column). Pass B: pdfplumber, the page cropped to each "Your ..."
column (side-by-side columns would otherwise interleave). Rows are kept only when both passes give the same set.

usage: python3 -I whale_plug_pump_sheet.py <pdf>   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

BLOCK = re.compile(r"Your\s+(?P<product>Whale\s+Watermaster)\s*®?\s*with\s+(?P<plug>Easi-\w+)\s*(?:TM|™)?\s*Plug\s+includes:?", re.S)
PUMP = re.compile(r"(?P<kind>Premium|High\s+Flow(?:\s+Pump)?)\s*\((?P<num>EP\d{4})\)")
NUM = re.compile(r"\bEP\d{4}\b")


def parse(text: str) -> dict:
    text = re.sub(r"[ \t]+", " ", text)
    out = {}
    starts = list(BLOCK.finditer(text))
    for k, m in enumerate(starts):
        end = starts[k + 1].start() if k + 1 < len(starts) else len(text)
        body = text[m.end():min(end, m.end() + 400)]
        for p in PUMP.finditer(body):
            kind = "Premium" if p.group("kind").startswith("Premium") else "High Flow"
            plug = re.sub(r"(TM|™)$", "", m.group("plug"))      # pdfplumber glues the superscript TM to the word
            desc = f"Whale Watermaster with {plug} Plug - {kind} pump"
            if out.get(p.group("num"), desc) != desc:
                out[p.group("num")] = "CONFLICT"
            else:
                out[p.group("num")] = desc
    return out


def pass_b(ppage) -> dict:
    words = ppage.extract_words()
    heads = sorted((w for k, w in enumerate(words[:-1]) if w["text"] == "Your" and words[k + 1]["text"] == "Whale"),
                   key=lambda w: w["x0"])
    out = {}
    for k, w in enumerate(heads):
        x1 = heads[k + 1]["x0"] - 2 if k + 1 < len(heads) else ppage.width
        crop = ppage.crop((max(0, w["x0"] - 2), max(0, w["top"] - 2), x1, min(ppage.height, w["top"] + 200)))
        for n, d in parse(crop.extract_text() or "").items():
            out[n] = d if out.get(n, d) == d else "CONFLICT"
    return out


def read(path: str) -> dict:
    doc = pymupdf.open(path)
    pl = pdfplumber.open(path)
    rows, disagree = [], []
    for i, page in enumerate(doc):
        a = parse(page.get_text())
        b = pass_b(pl.pages[i])
        for n in sorted(set(a) | set(b)):
            if a.get(n) != b.get(n) or a.get(n) == "CONFLICT":
                disagree.append({"page": i + 1, "number": n, "a": a.get(n), "b": b.get(n)})
            else:
                rows.append({"page": i + 1, "number": n, "description": a[n]})
    tokens = {t for p in doc for t in NUM.findall(p.get_text())}
    return {"pages": doc.page_count, "rows": rows, "disagree": disagree,
            "numbers_not_read": sorted(tokens - {r["number"] for r in rows})}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), indent=1, ensure_ascii=False))

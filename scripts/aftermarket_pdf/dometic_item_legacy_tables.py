"""Dometic "Home Anywhere" RV Product Catalog 2025: current Item number against Legacy number (same product renumbered by
Dometic), for the legacy-map v2 lane.

Two layouts carry both numbers:
  - product cards: a two-column key / value table ("Item number", "Legacy number", "Description", "Model", ...);
  - service-parts tables: "Item number | Legacy Number | Description" (often two such column groups side by side; the
    sail-switch table adds S / M / L tick columns).
Pass A pymupdf find_tables(), pass B pdfplumber extract_tables(); a pair is kept only when both passes give the same
(item, legacy, description).  Only plain single numbers are paired (never inferred): a cell with "/", ",", a space, a
footnote "*", an "X" wildcard (B79516.XX1C0), "N/A", or item = legacy is reported as held / identity-only, not paired.
usage: python3 -I dometic_item_legacy_tables.py <pdf> <page> [<page> ...]   (PDF page numbers)
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^[0-9A-Z][0-9A-Za-z.\-]{3,24}$")


def _sp(s) -> str:
    return " ".join((s or "").split())


def _rows_from_tables(page_no: int, tables: list[list[list[str]]]) -> list[dict]:
    out = []
    for ex in tables:
        ex = [[_sp(c) for c in r] for r in ex if r]
        if not ex:
            continue
        keys = [r[0] for r in ex]
        if "Item number" in keys and any(k.lower() == "legacy number" for k in keys):  # product card
            kv = {}
            for r in ex:
                if len(r) > 1 and r[0] and r[0] not in kv:
                    kv[r[0]] = r[1]
            legacy = kv.get("Legacy number", kv.get("Legacy Number", ""))
            desc = kv.get("Description", "")
            if kv.get("Model"):
                desc = f"{desc} (model {kv['Model']})" if desc else f"model {kv['Model']}"
            out.append({"page": page_no, "layout": "card", "item": kv.get("Item number", ""), "legacy": legacy, "desc": desc})
            continue
        hdr = [h.lower() for h in ex[0]]
        idx = [j for j, h in enumerate(hdr) if h == "item number" and j + 2 < len(hdr) and hdr[j + 1].startswith("legacy")
               and hdr[j + 2] == "description"]
        for r in ex[1:]:
            for j in idx:
                if j + 2 < len(r) and (r[j] or r[j + 1]):
                    out.append({"page": page_no, "layout": "table", "item": r[j], "legacy": r[j + 1], "desc": r[j + 2]})
    return out


def classify(r: dict) -> str | None:
    """None when the row is a storable pair; otherwise the reason it is not paired."""
    it, lg = r["item"], r["legacy"]
    if not it or it.upper() == "N/A":
        return "no item number printed"
    if not lg or lg.upper() == "N/A":
        return "no legacy number printed"
    for v in (it, lg):
        if any(ch in v for ch in "/,* ") or not NUM.match(v):
            return f"not a single plain number: {v!r}"
        if re.search(r"X{2,}|\(X", v):
            return f"wildcard in {v!r}"
    if it == lg:
        return "item number = legacy number (identity only)"
    if not r["desc"]:
        return "no description"
    return None


def read(path: str, pages: list[int]) -> dict:
    doc = pymupdf.open(path)
    a, b = [], []
    with pdfplumber.open(path) as pl:
        for pg in pages:
            a += _rows_from_tables(pg, [t.extract() for t in doc[pg - 1].find_tables().tables])
            b += _rows_from_tables(pg, pl.pages[pg - 1].extract_tables())
    key = lambda r: (r["page"], r["item"], r["legacy"], r["desc"].casefold().replace(" ", ""))
    kb = {key(r) for r in b}
    ka = {key(r) for r in a}
    pairs, held, one_pass = [], [], []
    seen = set()
    for r in a:
        if key(r) not in kb:
            one_pass.append(r)
            continue
        if key(r) in seen:
            continue
        seen.add(key(r))
        why = classify(r)
        (held if why else pairs).append({**r, **({"reason": why} if why else {})})
    one_pass += [r for r in b if key(r) not in ka]
    # a legacy number paired with two different item numbers (or the reverse) is not stored
    from collections import defaultdict
    by_leg, by_item = defaultdict(set), defaultdict(set)
    for p in pairs:
        by_leg[p["legacy"]].add(p["item"]); by_item[p["item"]].add(p["legacy"])
    keep = []
    for p in pairs:
        if len(by_leg[p["legacy"]]) > 1 or len(by_item[p["item"]]) > 1:
            held.append({**p, "reason": "number paired differently on another row"})
        else:
            keep.append(p)
    return {"pages": pages, "pairs": keep, "held": held, "one_pass_only": one_pass}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], [int(x) for x in sys.argv[2:]]), indent=1, ensure_ascii=False))

"""Column attributes for the multi-pair rows of the AL-KO "Zusatzkatalog ... Referenz BPW Fahrzeugtechnik" (2018) axle tables.

alko_bpw_reference_pairs.py holds rows that carry several Bestell-Nr. / Referenz-Nr. pairs on one baseline (axle tables:
one pair per wheel-connection column, first axle vs second axle for tandem). The pair itself is already given identically
by both passes there; what was missing is the column each pair stands in. This script reads it:

- the diagonal column headers (pymupdf lines with a non-horizontal direction) - a header column starts at a line beginning
  "Bestell-Nr." or "Referenz-Nr." and takes the following diagonal lines whose left edge is less than 35 pt further right
  ("Bestell-Nr. | gemäß Radanschluss | CB 854 | 4/ø100/60°");
- the horizontal group labels above the table ("ERSTE ACHSE incl. Bremsseilzüge lose", "ZWEITE ACHSE FÜR TANDEM incl.
  Widerlager geschweißt (ohne Bremsseilzüge)*") are returned for the table, NOT per column: the group bar does not line up
  with the columns (printed p64: the second-axle columns, whose own headers say "zweite Achse für Tandem", stand under
  "ERSTE ACHSE"), so the column's position among the Bestell-Nr. columns ("2 of 4") is given instead of a group.

A pair is resolved only when its Bestell-Nr. word and its Referenz-Nr. word each sit under a header start of the right kind
(header left edge -3 to +16 pt from the number's left edge; header columns are >= 40 pt apart) and both headers give the same attribute text; otherwise it stays
held. Page images are checked by eye (the header text is clean in the text layer, but this is one pass).

usage: python3 -I alko_bpw_column_attributes.py <pdf> <pairs.json from alko_bpw_reference_pairs.py --json> <out.json> [--to-next]
"""
import json
import re
import sys

import pymupdf


def sp(s):
    return " ".join(s.replace("\xad", "").split())


def headers(page, to_next=False):
    """to_next=True (--to-next): a header takes the diagonal lines of its own band (vertical overlap) up to the next header
    start to its right, at most 50 pt - for headers that wrap over five lines (printed p82 "Referenz-Nr. zweite Achse | für
    Tandem incl. Widerlager | geschweißt (ohne | Bremsseilzüge)* | DB 1805 | 5/ø112/R12": the last line starts 37 pt right)."""
    rot = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > 0.1:
                t = sp("".join(s["text"] for s in l["spans"]))
                if t:
                    rot.append((l["bbox"][0], t, l["bbox"][1], l["bbox"][3]))
    rot.sort()
    starts = [r for r in rot if re.match(r"^(Bestell|Referenz)-Nr\.", r[1])]
    out = []
    for s in starts:
        kind = "B" if s[1].startswith("Bestell") else "R"
        if to_next:
            nxt = min([t[0] for t in starts if t[0] > s[0]] + [s[0] + 50])
            members = [r[1] for r in rot if s[0] < r[0] < nxt and r not in starts and r[2] < s[3] and r[3] > s[2]]
        else:
            members = [r[1] for r in rot if s[0] < r[0] < s[0] + 35 and r not in starts]
        first = re.sub(r"^(Bestell|Referenz)-Nr\.\s*/?\s*", "", s[1])
        out.append({"x0": s[0], "kind": kind, "attr": sp(" ".join([first] + members))})
    return out


def groups(page):
    lab = {}
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = sp("".join(s["text"] for s in l["spans"]))
            if t.startswith("ERSTE ACHSE"):
                lab["ERSTE"] = t
            elif t.startswith("ZWEITE ACHSE"):
                lab["ZWEITE"] = t
    xz = next((w[0] for w in page.get_text("words") if w[4] == "ZWEITE"), None)
    return lab, xz


def main(pdf, pairs_json, out, to_next=False):
    doc = pymupdf.open(pdf)
    rows = [r for r in json.load(open(pairs_json))["rows"] if r.get("multi")]
    res, held = [], []
    cache = {}
    for r in rows:
        pg = r["pdf_page"]
        if pg not in cache:
            p = doc[pg - 1]
            cache[pg] = (p.get_text("words"), headers(p, to_next), groups(p))
        words, hdr, (lab, xz) = cache[pg]
        bw = [w for w in words if w[4] == r["bestell_nr"]]
        rw = [w for w in words if w[4] == r["referenz_nr"]]
        pair = [(b, w) for b in bw for w in rw if abs(b[3] - w[3]) < 1.5 and 0 < w[0] - b[2] < 40]
        if len(pair) != 1:
            held.append({**r, "why": "pair words not found once on the page"}); continue
        b, w = pair[0]
        hb = [h for h in hdr if h["kind"] == "B" and -3 <= h["x0"] - b[0] <= 16]
        hr = [h for h in hdr if h["kind"] == "R" and -3 <= h["x0"] - w[0] <= 16]
        if len(hb) != 1 or len(hr) != 1:
            held.append({**r, "why": "no single diagonal header over the pair (%d / %d)" % (len(hb), len(hr))}); continue
        if hb[0]["attr"] != hr[0]["attr"] or not hb[0]["attr"]:
            held.append({**r, "why": "Bestell / Referenz headers differ", "b": hb[0]["attr"], "r": hr[0]["attr"]}); continue
        bstarts = sorted(h["x0"] for h in hdr if h["kind"] == "B")
        res.append({**r, "column_attribute": hb[0]["attr"], "column_position": [bstarts.index(hb[0]["x0"]) + 1, len(bstarts)],
                    "table_groups": [lab[k] for k in ("ERSTE", "ZWEITE") if k in lab],
                    "x_bestell": round(b[0], 1), "x_header": round(hb[0]["x0"], 1)})
    json.dump({"resolved": res, "held": held}, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"resolved": len(res), "held": len(held)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], "--to-next" in sys.argv[4:])

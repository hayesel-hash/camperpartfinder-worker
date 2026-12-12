"""COMET-Pumpen pump overview table (2011 catalogue, last page, "Pumpentyp | Artikelnummer | Leistung | ...").

Reads the pump type and article number of each row under the water-pump section headings
("Tauchpumpen 12 V", "Schlauchpumpen 12 V", "Membranpumpen 12 V ..."); the
"Sonderpumpen fuer Heizoel und Dieselkraftstoff" section is reported, not kept (not caravan water).

Pass A: pymupdf text lines in reading order (type line, then number line, or "TYPE NNNN.NN.NN" on one line).
Pass B: pdfplumber words grouped by baseline; the number is the word matching NNNN.NN.NN, the type is the
words to its left on the same baseline (or on the baseline directly above when the type wraps).
Each row also records the printed "Seite" (page) cell so callers can check the number on the product page.

Usage: comet_pump_summary.py <pdf> [page_no (1-based, default last)]  -> JSON on stdout
"""
import json
import re
import sys

NUM = re.compile(r"^\d{4}\.\d{2}\.\d{2}$")
WATER_SECTIONS = ("Tauchpumpen", "Schlauchpumpen", "Membranpumpen")
SPECIAL = "Sonderpumpen"


def _section_for(line, current):
    for s in WATER_SECTIONS + (SPECIAL,):
        if line.startswith(s):
            return s
    return current


def _norm(name):
    """Join a type name wrapped after a hyphen ("GEO-DUPLO- INLINE-PLUS" -> "GEO-DUPLO-INLINE-PLUS")."""
    return re.sub(r"-\s+", "-", name.strip())


def pass_a(lines):
    """lines: page text lines (stripped). Returns list of (section, type, number)."""
    out, section, pending = [], None, []
    started = False
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line.startswith("Pumpentyp"):
            started = True
            continue
        if not started:
            continue
        if line.startswith("pump type"):
            break
        new = _section_for(line, section)
        if new != section:
            section, pending = new, []
            continue
        toks = line.split()
        if NUM.match(toks[-1]):
            name = _norm(" ".join(pending + toks[:-1]))
            out.append((section, name, toks[-1]))
            pending = []
        elif re.match(r"^[A-Za-z]", line) and not re.match(r"^(immersion|inline|diaphragm|special)\b", line):
            pending.append(line)
        else:
            pending = []
    return out


def pass_b(words):
    """words: dicts with text, x0, top (pdfplumber). Returns list of (section, type, number)."""
    head = [w for w in words if w["text"] == "Pumpentyp"]
    seite = [w for w in words if w["text"] == "Seite"]
    # the page is a two-up spread: keep only the table half (Pumpentyp .. Seite header columns)
    xmin = head[0]["x0"] - 2 if head else 0
    xmax = seite[0]["x1"] + 15 if seite else 1e9
    rows = {}
    for w in words:
        if w["x0"] < xmin or w["x0"] > xmax:
            continue
        rows.setdefault(round(w["top"]), []).append(w)
    keys = sorted(rows)
    out, section, started, prev_text = [], None, False, None
    for k in keys:
        ws = sorted(rows[k], key=lambda w: w["x0"])
        text = " ".join(w["text"] for w in ws)
        if text.startswith("Pumpentyp"):
            started = True
            continue
        if not started:
            continue
        if text.startswith("pump type"):
            break
        new = _section_for(text, section)
        if new != section:
            section, prev_text = new, None
            continue
        nums = [w for w in ws if NUM.match(w["text"])]
        if len(nums) == 1:
            left = [w["text"] for w in ws if w["x0"] < nums[0]["x0"]]
            name = " ".join(left)
            if prev_text:
                name = (prev_text + " " + name).strip()
            out.append((section, _norm(name), nums[0]["text"]))
            prev_text = None
        elif out and out[-1][1].endswith("-") and ws and re.match(r"^[A-Z][A-Z-]+$", text):
            sec, name, num = out[-1]
            out[-1] = (sec, _norm(name + " " + text), num)
        elif ws and re.match(r"^[A-Za-z]", ws[0]["text"]) and not re.match(
            r"^(immersion|inline|diaphragm|special)\b", text
        ):
            prev_text = text
        else:
            prev_text = None
    return out


def main(argv):
    import pdfplumber
    import pymupdf

    path = argv[1]
    doc = pymupdf.open(path)
    pno = int(argv[2]) - 1 if len(argv) > 2 else doc.page_count - 1
    a = pass_a(doc[pno].get_text().split("\n"))
    with pdfplumber.open(path) as pdf:
        b = pass_b(pdf.pages[pno].extract_words())
    sa, sb = set(a), set(b)
    agreed = [r for r in a if r in sb]
    print(json.dumps({
        "page": pno + 1,
        "agreed": agreed,
        "only_a": sorted(sa - sb),
        "only_b": sorted(sb - sa),
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv)

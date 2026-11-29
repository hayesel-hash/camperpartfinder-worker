"""Dinosaur Electronics installation / replacement sheets (CorelDRAW PDFs, one board per sheet).

    python3 -I dinosaur_install_sheets.py <kind> <pdf>      kind = 6212xx | fan50 | 3850712

Three layouts, each naming the OEM brand and number(s) the Dinosaur board replaces:

- 6212xx  "6212XX Installation Instructions" (Rev3): the "Replacing Norcold(R) part # | Jumper position" table is
          part of a 300-dpi page raster (only a few cells have a text overlay).  Read by two tesseract passes over
          the table crop (300 dpi grey psm 6 / 400 dpi thresholded psm 4); a row is kept only when both passes give
          the same numbers and jumper.  Every row must also be checked by eye on the rendered page image.
          "621267 & 621267.001  67" gives two rows (one per printed number).  The Fuses paragraph is kept verbatim.
- fan50   "FAN 50 PLUS INSTALLATION": "IF you are replacing an OEM fan board such as the Suburban(R) PN232613 or the
          Atwood(R) /Hydroflame(R) PN37875. This mode select jumper STAYS on both pins." -> one row per "<brand> PN<number>".
          Pass A = page text, pass B = words joined in reading order.  The "upgrading an older furnace" path names no
          part number and gives no row.
- 3850712 "Dinosaurs #3850712.01 REPLACEMENT": "Use ONLY as a REPLACEMENT for PREVIOUSLY PROPERLY INSTALLED Dometic(R)
          3850712.01 circuit boards with their 2 way & 3 way kits." -> one row.

Output: JSON list of rows {page, aftermarket_number, oem_brand, oem_brand_printed, oem_number, qualifiers, row_text}.
Nothing here contains maker content; the sheets are read at run time.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile

TABLE_HEADER = re.compile(r"Replacing\s+Norcold\S*\s+part\s*#\s+Jumper\s+position", re.I)
TABLE_ROW = re.compile(r"^\W*(\d{6}(?:\.\d{3})?)(?:\s*&\s*(\d{6}(?:\.\d{3})?))?\s+(\d{2})\b")
FAN_SENTENCE = re.compile(r"IF you are replacing an OEM fan board such as (.+?)\.\s*This mode select jumper STAYS\s+on both pins\.",
                          re.S | re.I)
FAN_ITEM = re.compile(r"(?:the\s+)?((?:[A-Z][A-Za-z\-]+®?\s*/?\s*)+?)\s*PN\s?([0-9A-Z][0-9A-Z.\-]+)")
DOMETIC_REPL = re.compile(r"Use ONLY as a REPLACEMENT for PREVIOUSLY PROPERLY INSTALLED\s+Dometic®?\s+(\d{7}\.\d{2})\s+circuit"
                          r"\s+boards\s+with\s+their\s+2\s+way\s+&\s+3\s+way\s+kits\.", re.S)
DINO_TITLE = re.compile(r"Dinosaurs\s+#(\d{7}\.\d{2})\s+REPLACEMENT")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_table_lines(text: str) -> list[tuple[str, str]]:
    """(number, jumper) pairs from OCR text of the 6212XX table; lines before the header are ignored."""
    m = TABLE_HEADER.search(text)
    if not m:
        return []
    out = []
    for line in text[m.end():].splitlines():
        r = TABLE_ROW.match(line.strip())
        if not r:
            continue
        for num in (r.group(1), r.group(2)):
            if num:
                out.append((num, r.group(3)))
    return out


def parse_fan_sentence(text: str) -> list[tuple[str, str]]:
    """(brand as printed, number) pairs from the Fan 50 Plus sheet."""
    m = FAN_SENTENCE.search(norm(text))
    if not m:
        return []
    out = []
    for part in re.split(r"\s+or\s+", m.group(1)):
        it = FAN_ITEM.search(part)
        if it:
            out.append((norm(it.group(1)), it.group(2)))
    return out


def brand_of(printed: str) -> str:
    """First registered-mark brand as printed ("Atwood(R) /Hydroflame(R)" -> "Atwood"); the full print is kept too."""
    return re.split(r"[®/]", printed)[0].strip()


def _ocr(page, dpi: int, psm: int, threshold: int | None, clip) -> str:
    import pymupdf
    from PIL import Image
    pix = page.get_pixmap(dpi=dpi, clip=clip, colorspace=pymupdf.csGRAY)
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    if threshold is not None:
        im = im.point(lambda v: 255 if v > threshold else 0)
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        im.save(f.name)
        return subprocess.run(["tesseract", f.name, "-", "--psm", str(psm)], capture_output=True, text=True).stdout


def read_6212xx(doc) -> tuple[list[dict], list[str]]:
    import pymupdf
    page = doc[0]
    clip = pymupdf.Rect(240, 252, 480, 388)  # table crop in PDF points (page 602.9 x 768.7 pt)
    a = parse_table_lines(_ocr(page, 300, 6, None, clip))
    b = parse_table_lines(_ocr(page, 400, 4, 150, clip))
    holds = []
    if a != b:
        holds.append(f"OCR passes disagree: A={a} B={b}")
    agreed = [x for x in a if x in b]
    full = _ocr(page, 300, 6, None, pymupdf.Rect(0, 640, 603, 769))
    fm = re.search(r"(When replacing the .+?)\s*Service Note", full, re.S)
    fuses = norm(fm.group(1)) if fm else None
    rows = []
    for num, jumper in agreed:
        rows.append({"page": 1, "aftermarket_number": "6212XX", "oem_brand": "Norcold", "oem_brand_printed": "Norcold®",
                     "oem_number": num,
                     "qualifiers": {"jumper_position": jumper, "scope_note": "For use with these part numbers only! NO EXCEPTIONS!",
                                    "fuses_note_verbatim": fuses},
                     "row_text": f"6212XX Installation Instructions: Replacing Norcold® part # {num} | Jumper position {jumper}"})
    return rows, holds


def read_fan50(doc) -> tuple[list[dict], list[str]]:
    page = doc[0]
    a = parse_fan_sentence(page.get_text())
    words = sorted(page.get_text("words"), key=lambda w: (w[5], w[6], w[7]))
    b = parse_fan_sentence(" ".join(w[4] for w in words))
    holds = [] if a == b else [f"passes disagree: A={a} B={b}"]
    rows = []
    for printed, num in [x for x in a if x in b]:
        rows.append({"page": 1, "aftermarket_number": "FAN 50 PLUS", "oem_brand": brand_of(printed), "oem_brand_printed": printed,
                     "oem_number": num,
                     "qualifiers": {"conditions": "This mode select jumper STAYS on both pins. The RED and ORANGE wires DO NOT get used.",
                                    "replaced_part_type": "OEM fan board"},
                     "row_text": f"FAN 50 PLUS INSTALLATION: IF you are replacing an OEM fan board such as the ... {printed} PN{num}. "
                                 "This mode select jumper STAYS on both pins."})
    return rows, holds


def read_3850712(doc) -> tuple[list[dict], list[str]]:
    page = doc[0]
    t = page.get_text()
    words = " ".join(w[4] for w in sorted(page.get_text("words"), key=lambda w: (w[5], w[6], w[7])))
    out = []
    for txt in (t, words):
        m, d = DOMETIC_REPL.search(norm(txt)), DINO_TITLE.search(norm(txt))
        out.append((m.group(1) if m else None, d.group(1) if d else None))
    if out[0] != out[1] or None in out[0]:
        return [], [f"passes disagree or statement missing: {out}"]
    oem, dino = out[0]
    return [{"page": 1, "aftermarket_number": dino, "oem_brand": "Dometic", "oem_brand_printed": "Dometic®", "oem_number": oem,
             "qualifiers": {"conditions": f"Use ONLY as a REPLACEMENT for PREVIOUSLY PROPERLY INSTALLED Dometic® {oem} circuit "
                                          "boards with their 2 way & 3 way kits."},
             "row_text": f"Dinosaurs #{dino} REPLACEMENT: Use ONLY as a REPLACEMENT for PREVIOUSLY PROPERLY INSTALLED Dometic® "
                         f"{oem} circuit boards with their 2 way & 3 way kits."}], []


def main(argv: list[str]) -> None:
    import pymupdf
    kind, path = argv[1], argv[2]
    doc = pymupdf.open(path)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        print(json.dumps({"rows": [], "holds": ["copy-protected, not read"]}))
        return
    rows, holds = {"6212xx": read_6212xx, "fan50": read_fan50, "3850712": read_3850712}[kind](doc)
    print(json.dumps({"rows": rows, "holds": holds}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv)

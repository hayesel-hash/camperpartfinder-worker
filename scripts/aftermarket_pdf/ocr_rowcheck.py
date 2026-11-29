"""Row-check sheets for sealand_render_ocr.py output (OCR rows must be checked on the page image before loading).

For every agreed / candidate row of a page, the printed row is cropped from a 220 dpi render (the number's box is found in
OCR pass A, else pass C word boxes) and the OCR reading is typed beside the crop, so each row can be compared by eye with
the printed sheet in one image; a 60 dpi overview of the whole sheet is written too.  Set SKIP=<file of numbers> to leave
out numbers already loaded or already checked on an earlier sheet.  A crop that shows a different number from the one
typed beside it is an OCR misread that two passes shared (29 Nov: 385311304 for 385311394, 985345892 for 385345892) -
never load those.  Descriptions that run over two lines are not in the crop: check the overview (or the wrap list printed
by the run notes' wrap check) before loading.

usage: python3 -I ocr_rowcheck.py <pdf> <reader.json> <page> <out_prefix> [rows_per_image]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from sealand_render_ocr import _render, _tsv_words

pdf, rj, pg, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
per = int(sys.argv[5]) if len(sys.argv) > 5 else 24
r = json.load(open(rj))["pages"][str(pg)]
turn = r["turn"]
page = pymupdf.open(pdf)[pg - 1]
DPI = 220
img = _render(page, DPI, None, turn)
wa = _tsv_words(_render(page, 300, None, turn), 6, 300)
wc = _tsv_words(_render(page, 400, None, turn), 6, 400)
rows = [("A", n, t) for n, t in r["agreed"]]
for c in r["candidates"]:
    rows.append(("?", c["number"], " || ".join(f"{k}:{'/'.join(v)}" for k, v in c.items() if k != "number")))
for c in r["one_pass"]:
    rows.append(("1", c["number"], " || ".join(f"{k}:{'/'.join(v)}" for k, v in c.items() if k != "number")))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
s = DPI / 72.0
strips = []
for i, (kind, n, t) in enumerate(rows):
    box = next((w for w in wa if w[4] == n), None) or next((w for w in wc if w[4] == n), None)
    if box is None:
        strips.append((i, kind, n, t, None)); continue
    x0, y0, x1, y1 = box[0] - 6, box[1] - 3, box[0] + 300, box[3] + 3
    crop = img.crop((int(x0 * s), int(y0 * s), int(min(x1 * s, img.width)), int(y1 * s)))
    strips.append((i, kind, n, t, crop))
SW = int(306 * s)
W = SW + 820
k = 0
skip = set(open(os.environ["SKIP"]).read().split()) if os.environ.get("SKIP") else set()
part_all = [st for st in strips if st[1] != "1" and st[2] not in skip]
print("skipped (already verified):", sum(1 for st in strips if st[2] in skip))
for start in range(0, len(part_all), per):
    part = part_all[start:start + per]
    H = sum(max(st[4].height if st[4] else 30, 26) + 4 for st in part) + 10
    canvas = Image.new("L", (W, H), 255)
    dr = ImageDraw.Draw(canvas)
    y = 5
    for i, kind, n, t, crop in part:
        h = max(crop.height if crop is not None else 30, 26)
        if crop is not None:
            canvas.paste(crop, (5, y))
        dr.text((SW + 10, y + 4), f"#{i+1}{kind} {n} {t}"[:80], font=font, fill=0)
        y += h + 4
        dr.line((0, y - 2, W, y - 2), fill=170)
    k += 1
    canvas.save(f"{outp}_{k}.png")
    print(f"{outp}_{k}.png", len(part))
ov = _render(page, 60, None, turn); ov.save(f"{outp}_page.png")
print("title:", r["title"], "turn:", turn, "rows:", len(rows))

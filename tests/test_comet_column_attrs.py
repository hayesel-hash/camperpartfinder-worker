import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "comet_column_attrs", os.path.join(HERE, "..", "scripts", "aftermarket_pdf", "comet_column_attrs.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

GREY = 0x6D6E71


def L(x0, y0, text, bold=False, size=8.0, color=0x231F20, width=None):
    return dict(x0=x0, x1=x0 + (width or 4.2 * len(text)), y0=y0, y1=y0 + 11, text=text, bold=bold, size=size,
                color=color, grey=color == GREY)


def rules(ys, xs):
    return [(y, a, b) for y in ys for a, b in zip(xs[:-1], xs[1:])]


XS = [31, 91, 150, 255, 360]          # DE label | EN label | two data columns


def brass_page():
    lines = [
        L(34, 160, "Einhebelmischer", True, 14, 0x06425C), L(34, 178, "single lever mixer", True, 14, 0x77CFE0),
        L(34, 205, "DUCALE", True, 16),
        L(155, 252, "4506.30.68", True), L(260, 252, "4500.30.68", True),
        L(34, 267, "Bezeichnung", True), L(94, 267, "name", True, color=GREY),
        L(155, 267, "DUCALE", True), L(260, 267, "DUCALE", True),
        L(34, 281, "Auslauf", True), L(94, 281, "spout", True, color=GREY),
        L(155, 281, "12 cm", True), L(260, 281, "15 cm", True),
        L(34, 295, "Farbe"), L(94, 295, "colour", color=GREY),
        L(155, 295, "chrom / chrome"), L(260, 295, "chrom / chrome"),
        L(34, 309, "Anschluss"), L(94, 309, "connection", color=GREY),
        L(155, 309, "für Schlauch-Ø 10 mm, shared text", width=200),          # runs across both columns
        L(34, 323, "mit Schalter", True), L(94, 323, "with", True, color=GREY), L(94, 331, "microswitch", True, color=GREY),
        L(155, 323, "nicht lieferbar /"), L(260, 323, "4501.30.68", True),
        L(34, 345, "Durchmesser"), L(94, 345, "diameter", color=GREY),
        L(260, 345, "Ø 45 mm"),
    ]
    segs = rules([264.7, 280.0, 293.8, 307.7, 321.0, 342.0, 358.0], XS)
    return lines, segs


def test_brass_columns_and_switch_variant():
    lines, segs = brass_page()
    res, holds = c.read_page(lines, segs, 2)
    by = {r["number"]: r for r in res}
    assert by["4506.30.68"]["description"] == \
        "Einhebelmischer / single lever mixer DUCALE; Auslauf / spout: 12 cm; Farbe / colour: chrom / chrome"
    # the switch variant keeps the identity rows above + its own rows below, not the shared Anschluss text
    assert by["4501.30.68"]["description"] == ("Einhebelmischer / single lever mixer DUCALE; Auslauf / spout: 15 cm; "
                                               "Farbe / colour: chrom / chrome; mit Schalter / with microswitch; "
                                               "Durchmesser / diameter: Ø 45 mm")
    assert by["4501.30.68"].get("variant")
    assert "4500.30.68" in by and len(res) == 3


def test_column_not_closed_by_rules_is_held():
    lines, segs = brass_page()
    segs = [s for s in segs if not (s[0] == 293.8 and s[1] == 255)]      # second column loses one rule segment
    res, holds = c.read_page(lines, segs, 2)
    nums = {r["number"] for r in res}
    assert "4500.30.68" not in nums and "4501.30.68" not in nums
    assert {"4500.30.68", "4501.30.68"} <= {h["number"] for h in holds}


def test_variante_row_numbers_are_held():
    lines, segs = brass_page()
    lines = [l for l in lines if l["text"] not in ("mit Schalter", "with", "microswitch", "nicht lieferbar /", "4501.30.68")]
    lines += [L(34, 323, "Variante", True), L(94, 323, "other", True, color=GREY), L(260, 323, "4670.30.68", True)]
    res, holds = c.read_page(lines, segs, 2)
    assert "4670.30.68" not in {r["number"] for r in res}
    assert any(h["number"] == "4670.30.68" and "Variante" in h["reason"] for h in holds)


def test_norm_and_join():
    assert c._join(["Montage-", "bohrung"]) == "Montage-bohrung"
    assert c._norm("Nylonfl exschläuche, (spout tilted )") == "Nylonflexschläuche, (spout tilted)"

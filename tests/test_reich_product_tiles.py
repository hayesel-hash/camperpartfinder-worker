import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from reich_product_tiles import tiles  # noqa: E402


def L(x, top, text, kind):
    return {"x0": x, "top": top, "bottom": top + 8, "text": text, "kind": kind}


def test_tile_with_finishes_and_shared_descriptor():
    rows, holds, seen = tiles([
        L(22.7, 199.6, "Einhebelmischer", "small_sb"), L(22.7, 208.9, "CONTUR S", "name"),
        L(22.7, 222.0, "mit 100 mm Verlängerung", "light"),
        L(22.7, 230.0, "571-705300 matt schwarz", "light"), L(22.7, 238.0, "571-705000 chrom", "light")], 14)
    assert [(r["number"], r["name"]) for r in rows] == [
        ("571-705300", "Einhebelmischer CONTUR S mit 100 mm Verlängerung, matt schwarz"),
        ("571-705000", "Einhebelmischer CONTUR S mit 100 mm Verlängerung, chrom")]
    assert not holds


def test_per_number_descriptors_and_holds():
    rows, holds, _ = tiles([
        L(137, 100, "Stadtwasserregler", "small_sb"), L(137, 109, "COLORADO", "name"),
        L(137, 122, "Ausgangsdruck 0,7 bar", "light"), L(137, 130, "723100", "light"),
        L(137, 138, "Ausgangsdruck 1,4 bar", "light"), L(137, 146, "723200", "light"),
        L(300, 100, "POWERFLOW", "name"), L(300, 113, "510-1200 / 510-1201", "light"),
        L(400, 100, "TANKENTLEERUNG", "name"), L(400, 113, "533-0667KXX", "light")], 36)
    assert [(r["number"], r["name"]) for r in rows] == [
        ("723100", "Stadtwasserregler COLORADO Ausgangsdruck 0,7 bar"),
        ("723200", "Stadtwasserregler COLORADO Ausgangsdruck 1,4 bar")]
    assert {h["number"]: h["why"] for h in holds} == {"510-1200": "two numbers on one line",
                                                      "533-0667KXX": "order template (XX = option code)"}


def test_mixed_descriptors_held():
    rows, holds, _ = tiles([
        L(22, 100, "Mixing tap and tap", "small_sb"), L(22, 109, "DE LUXE", "name"),
        L(22, 122, "540-180000", "light"), L(22, 134, "Water tap", "small_sb"), L(22, 142, "541-180000", "light")], 10)
    assert not rows and len(holds) == 2

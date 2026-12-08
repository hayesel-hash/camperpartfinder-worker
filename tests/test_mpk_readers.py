import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import mpk_extras_table as met  # noqa: E402
import mpk_spare_matrix as msm  # noqa: E402


def w(x, y, t):
    return (x, y, x + 6 * len(t), y + 8, t)


def test_spare_matrix_colours_variants_and_split_cells():
    words = [w(79, 120, "No."), w(107, 120, "Spare"), w(334, 120, "beige"), w(403, 120, "white"), w(476, 120, "grey"),
             w(79, 160, "1a"), w(107, 160, "Replacement"), w(163, 160, "dome"),
             w(107, 175, "opaque"), w(334, 175, "420.52VB"), w(405, 175, "420.52VW"), w(475, 175, "420.52VG"),
             w(107, 186, "clear"), w(334, 186, "440.52"), w(364, 186, "VB-3"), w(405, 186, "440.52VW-3"), w(475, 186, "440.52VG-3"),
             w(107, 210, "Section"), w(150, 210, "heading"),
             w(79, 230, "7"), w(107, 230, "Locks"), w(334, 230, "420.99S"), w(405, 230, "420.99S"), w(475, 230, "420.99S")]
    rows, held = msm.read(words)
    got = {n: d for _, n, d in rows}
    assert got["420.52VB"] == "Replacement dome - opaque (frame colour beige)"
    assert got["420.52VG"].endswith("(frame colour grey)")
    assert "440.52VW-3" in got and "440.52" not in got and "440.52VB-3" not in got
    assert got["420.99S"] == "Locks"
    assert any(h.get("cell") == ["440.52", "VB-3"] for h in held)


def test_extras_table_skips_neighbouring_column():
    words = [w(41, 60, "Designation"), w(282, 60, "Article"), w(313, 60, "No."),
             w(442, 70, "can"), w(470, 70, "be"),
             w(41, 80, "Adapter"), w(75, 80, "frame"), w(282, 80, "2828ARW"),
             w(442, 88, "To"), w(455, 88, "open"),
             w(41, 92, "Roller"), w(67, 92, "blind"), w(282, 92, "290.7"),
             w(36, 125, "Installation")]
    assert met.read_page(words) == [("2828ARW", "Adapter frame"), ("290.7", "Roller blind")]

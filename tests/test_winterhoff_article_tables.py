import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "winterhoff_article_tables",
    pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/winterhoff_article_tables.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def w(x, y, text):
    return (x, y, x + 5 * len(text), y + 8, text)


HEADER = [w(60, 400, "Art.-Nr."), w(123, 400, "Artikel-Bez."), w(241, 400, "passend für"), w(400, 400, "Bemerkung"),
          w(616, 400, "Gewicht")]


def test_rows_take_name_and_applicability_and_hold_specify_variants():
    words = HEADER + [w(60, 440, "6216"), w(123, 440, "REIBBELAG"), w(170, 440, "WS"), w(241, 440, "WS"), w(260, 440, "3000"),
                      w(285, 440, "bis"), w(300, 440, "Bj."), w(315, 440, "07-2002"), w(616, 440, "0,24"), w(640, 440, "kg"),
                      w(60, 452, "6217"), w(123, 452, "SICHERUNG"), w(175, 452, "WS"), w(241, 452, "WS"), w(260, 452, "3000"),
                      w(400, 452, "Gewinde"), w(440, 452, "M22"), w(460, 452, "erhältlich"), w(510, 452, "bitte"),
                      w(535, 452, "angeben"), w(616, 452, "0,18"), w(640, 452, "kg")]
    rows, held = m.read(words)
    assert rows == [("6216", "REIBBELAG WS (suitable for: WS 3000 bis Bj. 07-2002)")]
    assert held and held[0][0] == "6217"


def test_coupling_table_keeps_spec_cells_and_drops_weight_and_approvals():
    hdr = [w(60, 400, "Art.-Nr."), w(103, 400, "Artikel-Bez."), w(192, 400, "Deichsel-Ø"), w(276, 400, "Anhängelast"),
           w(347, 400, "Stützlast"), w(424, 400, "Kugel-Ø"), w(468, 400, "D/Dc-Wert"), w(521, 400, "Gewicht"),
           w(567, 400, "EG"), w(624, 400, "ECE")]
    row = [w(60, 440, "1451"), w(103, 440, "WS"), w(120, 440, "3000-D50-K1412+Z"), w(192, 440, "50"), w(205, 440, "mm"),
           w(276, 440, "3.000"), w(300, 440, "kg"), w(347, 440, "150"), w(365, 440, "kg"), w(424, 440, "50"), w(437, 440, "mm"),
           w(468, 440, "27,0"), w(490, 440, "kN"), w(521, 440, "5,80"), w(545, 440, "kg"), w(567, 440, "00-0065"),
           w(605, 440, "e1"), w(624, 440, "55R-010065")]
    rows, held = m.read(hdr + row)
    assert held == []
    assert rows == [("1451", "WS 3000-D50-K1412+Z (shaft Ø 50 mm, towed load 3.000 kg, nose load 150 kg, ball Ø 50 mm, D/Dc 27,0 kN)")]

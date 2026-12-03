import importlib.util
import pathlib

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "comet_pump_summary.py"
_spec = importlib.util.spec_from_file_location("comet_pump_summary", _p)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

LINES = """Systemtechnik GmbH
Pumpentyp
Artikel-
nummer
Tauchpumpen 12 V
immersion pumps 12V
ELEGANT
1300.01.00
24
2
LUX-PLUS / AURO 1530.78.00
45
Schlauchpumpen 12 V
inline pumps 12 V
GEO-DUPLO-
INLINE-PLUS
1850.77.00
80
Sonderpumpen für Heizöl und Dieselkraftstoff
COMET_IN 12 V
1600.00.00
pump type
LATE 9999.99.99""".split("\n")


def test_pass_a_rows_sections_and_wrap():
    rows = m.pass_a(LINES)
    assert ("Tauchpumpen", "ELEGANT", "1300.01.00") in rows
    assert ("Tauchpumpen", "LUX-PLUS / AURO", "1530.78.00") in rows
    assert ("Schlauchpumpen", "GEO-DUPLO-INLINE-PLUS", "1850.77.00") in rows
    assert ("Sonderpumpen", "COMET_IN 12 V", "1600.00.00") in rows
    assert all(r[2] != "9999.99.99" for r in rows)  # stops at the English footer row


def _w(text, x0, top):
    return {"text": text, "x0": x0, "x1": x0 + 5 * len(text), "top": top}


def test_pass_b_drops_address_half_and_joins_wrap():
    words = [
        _w("Pumpentyp", 21, 18), _w("Seite", 316, 40),
        _w("Tauchpumpen", 120, 60), _w("12", 180, 60), _w("V", 190, 60),
        _w("ELEGANT", 21, 72), _w("1300.01.00", 82, 72), _w("Industriestraße", 424, 72),
        _w("Schlauchpumpen", 120, 90), _w("12", 190, 90), _w("V", 200, 90),
        _w("GEO-DUPLO-", 21, 100), _w("1850.77.00", 82, 100),
        _w("INLINE-PLUS", 21, 108),
        _w("pump", 21, 200), _w("type", 45, 200),
    ]
    rows = m.pass_b(words)
    assert rows == [
        ("Tauchpumpen", "ELEGANT", "1300.01.00"),
        ("Schlauchpumpen", "GEO-DUPLO-INLINE-PLUS", "1850.77.00"),
    ]

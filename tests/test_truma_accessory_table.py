import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "truma_accessory_table",
    pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/truma_accessory_table.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Cells (y centre, x0, text, bold) as pymupdf gives them for Truma "Die neue Bedienteilgeneration" 01/2002, printed p12.
CELLS = [
    (211, 336, "alte Art.-Nr. 33311-01", True),  # intro example above the table: never read
    (305, 515, "Menge der", False),
    (315, 57, "Benennung", False), (315, 404, "Art.-Nr. ", False), (315, 480, "Verpackungseinheit", False),
    (346, 57, "Abdeckrahmen achatgrau", False), (346, 404, "34000-60600", False), (346, 544, "100", False),
    (574, 60, "Aufputzrahmen ", False), (574, 404, "40000-52600", False), (574, 554, "1", False),
    (596, 57, "Abdeckrahmen groß für die ", True),
    (605, 57, "Truma-Zeitschaltuhren ZUE, ZUC 2 und Truma-Sonatic L", True),
    (620, 57, "Abdeckrahmen groß achatgrau", False), (620, 404, "34000-65200", False), (620, 549, "10", False),
    (635, 57, "Abdeckrahmen groß platin", False), (635, 404, "34000-72600", False), (635, 549, "10", False),
    (686, 57, "Montageschablone Alu", False), (686, 404, "34000-61300", False), (686, 554, "1", False),
    (701, 57, "Montageschablone Karton", False), (701, 404, "34000-68400 34000-68500", False),
]


def test_rows_heading_and_qty_dropped():
    rows, held = m.assemble(CELLS, m.header(CELLS))
    assert rows == [
        ("34000-60600", "Abdeckrahmen achatgrau"),
        ("40000-52600", "Aufputzrahmen"),
        ("34000-65200", "Abdeckrahmen groß achatgrau (für die Truma-Zeitschaltuhren ZUE, ZUC 2 und Truma-Sonatic L)"),
        ("34000-72600", "Abdeckrahmen groß platin (für die Truma-Zeitschaltuhren ZUE, ZUC 2 und Truma-Sonatic L)"),
        ("34000-61300", "Montageschablone Alu"),  # heading ends at a row of another name family
    ]
    assert len(held) == 1 and "34000-68400" in held[0]["text"]


def test_header_ignores_intro_lines():
    h = m.header(CELLS)
    assert h["art"] == 404 and h["qty"] == 480 and h["top"] == 315

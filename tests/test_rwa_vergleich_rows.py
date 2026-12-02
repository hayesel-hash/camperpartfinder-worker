import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "rwa_vergleich_rows",
    pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/rwa_vergleich_rows.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Text as pymupdf returns it for RWA Lagerhaus "Verschleissteile und Zubehoer" March 2017, page 1 (two rows per block).
TEXT = """Symbolbild
Auflaufdämpfer
für PKW-Anhänger
passend zu AL-KO, Länge: 350 mm, passend zu 251 S,
Vergleichsnummer(n): AL-KO 355338
Art. Nr. 29276397 45,90*
passend zu WESTFALIA, Länge 280 mm, passend zu WAE 1202,
Vergleichsnummer(n): WESTFALIA 16.12.051
Art. Nr. 29276417 44,90*
Symbolbild
Bremstrommel
für PKW-Anhänger
passend zu BPW, Maße: 200x50 mm, passend zu S 2005-
7 RASK, Vergleichsnummer(n): BPW 05.434.84.10.0
Art. Nr. 29276444
114,90*
"""


def test_rows_keep_heading_size_fit_and_both_numbers_as_printed():
    rows = m._rows(TEXT, 1, "A")
    got = [(r["heading"], r["maker"], r["number"], r["retailer_art_nr"], r["attrs"], r["fit"]) for r in rows]
    assert got == [
        ("Auflaufdämpfer", "AL-KO", "355338", "29276397", "Länge: 350 mm", "251 S"),
        ("Auflaufdämpfer", "WESTFALIA", "16.12.051", "29276417", "Länge 280 mm", "WAE 1202"),
        ("Bremstrommel", "BPW", "05.434.84.10.0", "29276444", "Maße: 200x50 mm", "S 2005-7 RASK"),
    ]


def test_price_without_superscript_star_still_closes_the_row():
    # pdfplumber drops the 3.5 pt "*" after the price (pass B)
    rows = m._rows(TEXT.replace("45,90*", "45,90"), 1, "B")
    assert [r["number"] for r in rows] == ["355338", "16.12.051", "05.434.84.10.0"]

import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "short_parts_sheets", pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/short_parts_sheets.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_kit_lines_name_each_variant_and_stop_at_the_first_other_line():
    lines = ["DOOR SWING KIT N3000/N4000", "Spare part numbers", "691880 (N3080-N4080)",
             "691881 (Flat doors E/E+ controls)", "Content", "691999 (not part of the list)"]
    assert m.kit_lines(lines) == [("", "691880", "DOOR SWING KIT N3000/N4000 (N3080-N4080)"),
                                  ("", "691881", "DOOR SWING KIT N3000/N4000 (Flat doors E/E+ controls)")]


def test_kit_number_without_bracketed_variant_ends_the_list():
    assert m.kit_lines(["KIT X", "Spare part numbers", "691880", "691881 (A)"]) == []

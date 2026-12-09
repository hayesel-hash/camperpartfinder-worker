"""Midland Chandlers and Trailblazer distributor readers: a maker number is read only where the maker is named for the block."""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mc = load("midland_chandlers_blocks")
tb = load("trailblazer_blocks")


def block(title, desc, heading=""):
    return {"y": 100, "title": title, "desc": desc, "stock": "NSA169/KIT", "heading": heading}


def test_title_bracket_and_components_under_maker_heading():
    b = block(["12V Spark Generator Box Kit", "(SSPA0399)"],
              ["12V Spark generator box kit (SSPA0399).", "Comprises:", "12V spark box (SPCC1399) x 1", "Kit replaces: NSA184."],
              heading="Thetford / Spinflo - Cocina Cooker")
    rows, held = mc.rows_of(b, "Thetford", 176)
    nums = [r[1] for r in rows]
    assert nums == ["SSPA0399", "SPCC1399"]
    assert rows[1][2].startswith("12V spark box (component of SSPA0399")
    assert "NSA184" not in nums and not held


def test_no_maker_named_reads_nothing():
    rows, held = mc.rows_of(block(["Oven Burner Kit (SSPA0191)"], ["Oven burner kit"], heading="Belling - GG720"), "Thetford", 174)
    assert rows == [] and held == []


def test_title_and_part_number_line_disagree_is_held():
    b = block(["Thetford Toilet Seat and Lid", "for C2 White (16194)"],
              ["Thetford Part Number:", "16194-62 (62 denotes colour - white)"])
    rows, held = mc.rows_of(b, "Thetford", 165)
    assert rows == [] and held and "differ" in held[0][3]


def test_other_brand_title_is_skipped():
    rows, _ = mc.rows_of(block(["Jabsco Toilet DF-V 12V (TC-025)"], ["x"], heading="Thetford / Spinflo"), "Thetford", 160)
    assert rows == []


MAKERS = {"VALTERRA": "Valterra", "THETFORD": "Thetford", "CAMCO": "Camco", "HENG'S": "Heng's"}


def test_maker_of_heading_start_only():
    assert tb.maker_of("VALTERRA TWIST-ON VALVE", MAKERS) == ("Valterra", [])
    assert tb.maker_of("BLADEX™ DOUBLE WASTE VALVE ASSEMBLIES", MAKERS) == (None, None)
    assert tb.maker_of("HENG’S INDUSTRIES ESCAPE HATCH", MAKERS)[0] == "Heng's"
    mk, others = tb.maker_of("VALTERRA ADAPTER FOR THETFORD HUB", MAKERS)
    assert mk == "Valterra" and others == ["Thetford"]


def test_rows_attributed_to_nearest_maker_heading_above():
    # kind, x0, top, x1, bottom, text  (pass B tuples)
    words = [("H", 40, 100, 120, 110, "CAMCO"), ("H", 40, 111, 160, 121, "REVOLUTION"),
             ("S", 40, 200, 60, 208, "20302"), ("D", 64, 200, 150, 208, "Swivel"), ("N", 155, 200, 190, 208, "#39625"),
             ("H", 300, 100, 380, 110, "POLYETHYLENE"), ("S", 300, 200, 320, 208, "23717"), ("N", 300, 210, 330, 218, "#H492")]
    rows, held = tb.rows_of(words, MAKERS, 3)
    assert [r[1:3] for r in rows] == [["Camco", "39625"]]

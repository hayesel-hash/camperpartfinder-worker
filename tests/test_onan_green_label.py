"""Onan Green Label reader: superscript letters are split by font size only; shapes and odd cells are held."""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "onan_green_label", pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/onan_green_label.py")
og = importlib.util.module_from_spec(spec)
spec.loader.exec_module(og)

HDR_Y = 100


def cells_for(rows):
    """rows: list of (model, spec, {col: text}) -> full-size cells and superscripts at the header's column centres."""
    xs = {"Brand / Model": (50, 130), "Spec": (140, 160), "Oil Filter": (170, 215), "Oil Capacity": (240, 285),
          "Air Filter": (300, 345), "Fuel Filter": (360, 400), "Glow/Spark Plug": (425, 480), "Maintenance Kit": (505, 555)}
    cells = [(x0, x1, HDR_Y, name) for name, (x0, x1) in xs.items()]
    sups = []
    for i, (model, spec_, vals) in enumerate(rows):
        y = HDR_Y + 20 + 14 * i
        cells.append((*xs["Brand / Model"], y, model))
        cells.append((*xs["Spec"], y, spec_))
        for col, (num, sup) in vals.items():
            x0, x1 = xs[col]
            cells.append((x0, x0 + 34, y, num))
            if sup:
                sups.append((x0 + 34.5, x0 + 37, y, sup))
    return cells, sups


def test_letters_split_and_holds():
    cells, sups = cells_for([
        ("KVD", "A-C", {"Air Filter": ("140-2105", "C"), "Fuel Filter": ("149-2137", "H")}),
        ("HDKAJ", "L", {"Fuel Filter": ("147-0860I", "I")}),
        ("CCK", "A-Q", {"Oil Filter": ("122-08004", "D")}),
        ("NH RV", "A-H", {"Fuel Filter": ("167-0241", "D")}),
    ])
    got, holds = og.triples(og.table_rows(cells, sups))
    assert ("140-2105", "Air Filter", "KVD spec A-C", "") in got
    assert ("149-2137", "Fuel Filter", "KVD spec A-C", "") in got
    held = {h[0] for h in holds}
    assert held == {"147-0860I", "122-08004", "167-0241"}


def test_onan_shapes():
    for n in ("140-2105", "167-0263-02", "A060Z345", "149-2341-01"):
        assert og.ONAN.match(n)
    for n in ("122-08004", "147-0860I", "1 quart"):
        assert not og.ONAN.match(n)

import importlib.util
import pathlib

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "thetford_conversion_guide_2020.py"
_spec = importlib.util.spec_from_file_location("thetford_conversion_guide_2020", _p)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def W(x, y, text, h=10.0):
    return (x, y, x + 6 * len(text), y + h, text)


def BIG(x, y, text):
    return W(x, y, text, h=16.0)


def _line(x, y, text):
    out, cx = [], x
    for t in text.split(" "):
        out.append(W(cx, y, t))
        cx += 6 * len(t) + 4
    return out


# One grey box (Thetford + Dometic sections) beside one blue box titled "Thetford N4100", then a second pair to the
# right whose Model header must not be taken by the first pair.
WORDS = [
    BIG(87, 321, "Thetford"),
    W(21, 358, "Model"), W(190, 358, "Depth"), W(240, 358, "Door"),
    *_line(21, 380, "N100 1P / N100 2E /"), *_line(21, 391, "N3100-E / N3100-A"), W(190, 386, "543"), W(206, 386, "mm"),
    BIG(87, 430, "Dometic"),
    W(21, 466, "Model"), W(190, 466, "Depth"), W(240, 466, "Door"),
    *_line(21, 485, "RM 6400 / RM 6401 /"), *_line(21, 496, "RM 401 / RM 7405 /"), W(190, 490, "541"), W(206, 490, "mm"),
    *_line(21, 525, "RM 10.5T"), W(190, 528, "548"), W(206, 528, "mm"),
    BIG(259, 321, "Thetford"), BIG(310, 321, "N4100"),
    W(215, 465, "Model"), W(270, 465, "Depth"), W(330, 465, "Door"),
    W(215, 490, "N4100-E+"), W(270, 490, "543"), W(215, 528, "N4100-A"), W(270, 528, "543"),
    # second pair
    BIG(477, 321, "Thetford"),
    W(411, 359, "Model"), W(518, 359, "Depth"), W(560, 359, "Door"),
    W(411, 380, "N3108-E"), W(518, 380, "593"),
    BIG(477, 430, "Dometic"), W(525, 430, "*", h=14.0),
    W(411, 466, "Model"), W(518, 466, "Depth"), W(560, 466, "Door"),
    *_line(411, 485, "RCD10.5(S)(T)"), W(518, 485, "565"),
    BIG(649, 321, "Thetford"), BIG(700, 321, "T2160"),
    W(605, 469, "Model"), W(660, 469, "Depth"), W(720, 469, "Door"),
    W(605, 490, "T2160"), W(660, 490, "563"),
    W(24, 800, "Provided"),
]


def _rows(mode):
    return m._read_page(WORDS, 1, 1190, mode)


def test_pairs_boxes_and_both_passes_agree():
    a, b = _rows("nearest"), _rows("gaps")
    key = lambda r: (r["replacement_family"], r["brand_label"], r["installed_model"])
    assert sorted(a, key=key) == sorted(b, key=key)
    dom = {(r["installed_model"], tuple(r["replacements"])) for r in a if r["brand_label"] == "Dometic"}
    assert ("RM 6400", ("N4100-E+", "N4100-A")) in dom
    assert ("RM 7405", ("N4100-E+", "N4100-A")) in dom
    assert ("RM 10.5T", ("N4100-E+", "N4100-A")) in dom
    star = [r for r in a if r["brand_label"] == "Dometic *"]
    assert [(r["installed_model"], r["replacements"]) for r in star] == [("RCD10.5(S)(T)", ["T2160"])]
    # the second pair's Model header is never read into the first pair
    assert all("T2160" not in r["replacements"] for r in a if r["replacement_family"] == "N4100")


def test_lines_without_trailing_slash_still_split():
    assert m.split_models("N97 6A / N3097-E / N3097-A") == ["N97 6A", "N3097-E", "N3097-A"]
    assert m.split_models("N3170//N4170") == ["N3170", "N4170"]
    assert m.split_models("RM 7400 / RM 401 / RM 7405 /") == ["RM 7400", "RM 401", "RM 7405"]


def test_hold_reasons():
    row = lambda brand, model: {"brand_label": brand, "installed_model": model}
    assert m.hold_reason(row("Dometic", "RM 6400"), "N4100-A") is None
    assert m.hold_reason(row("Dometic", "RMD 10.5XT"), "T2175") is None
    assert m.hold_reason(row("Dometic", "RM 7551 L"), "N4112-A") is None
    assert "brackets" in m.hold_reason(row("Dometic", "RM 6400"), "N4100-E+")
    assert "brackets" in m.hold_reason(row("Dometic", "RM 7651 L+"), "T2160")
    assert "unexpected" in m.hold_reason(row("Dometic", "RM 401"), "N4100-A")
    assert "one to one" in m.hold_reason(row("Dometic *", "RCD10.5X"), "T2175")
    assert "same maker" in m.hold_reason(row("Thetford", "N3100-E"), "N4100-A")

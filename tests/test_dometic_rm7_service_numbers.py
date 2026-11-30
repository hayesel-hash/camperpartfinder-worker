import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from dometic_rm7_service_numbers import burner_rows, door_rows, label_rows  # noqa: E402


def _w(x, y, text, h=8):
    return (x, y, x + 6 * len(text), y + h, text)


def test_burner_rows_spanning_model_cells_go_to_the_nearest_row():
    """Model / burner cells are printed top-aligned in cells spanning rows; the 78X label belongs to the KZ43 row
    below the KZ16 row, not to the KZ16 row (the first table-based version got this wrong)."""
    hdr = [_w(90, 100, "Model"), _w(185, 100, "Burner-"), _w(250, 100, "Gas"), _w(320, 100, "Jet"),
           _w(400, 100, "Nominal"), _w(480, 100, "Jet")]
    rows = [
        _w(80, 130, "RM"), _w(95, 130, "7XX0"), _w(165, 130, "292"), _w(186, 130, "3430-60/3"),
        _w(240, 136, "30"), _w(255, 136, "mbar"), _w(330, 136, "KZ45"), _w(410, 136, "202"), _w(430, 136, "W"),
        _w(470, 136, "292"), _w(490, 136, "2033-04/4"),
        _w(240, 166, "30"), _w(255, 166, "mbar"), _w(330, 166, "KZ43"), _w(410, 166, "252"), _w(430, 166, "W"),
        _w(470, 166, "292"), _w(490, 166, "2033-06/9"),
        _w(80, 190, "RM(T)"), _w(110, 190, "76X1"), _w(165, 190, "241"), _w(186, 190, "2802-80/9"),
        _w(240, 196, "30"), _w(255, 196, "mbar"), _w(330, 196, "KZ16"), _w(410, 196, "310"), _w(430, 196, "W"),
        _w(470, 196, "292"), _w(490, 196, "2033-10/1"),
        _w(80, 222, "RM(T)"), _w(110, 222, "78X1"),
        _w(240, 226, "50"), _w(255, 226, "mbar"), _w(330, 226, "KZ43"), _w(410, 226, "310"), _w(430, 226, "W"),
        _w(470, 226, "292"), _w(490, 226, "2033-06/9"),
    ]
    out = burner_rows(hdr + rows)
    assert out["2923430603"] == ["Gas burner (RM 7XX0)"]
    assert out["2412802809"] == ["Gas burner (RM(T) 76X1, RM(T) 78X1)"]
    assert out["2922033101"] == ["Gas burner jet KZ16 (RM(T) 76X1 30 mbar 310 W)"]
    assert out["2922033069"] == ["Gas burner jet KZ43 (RM 7XX0 30 mbar 252 W; RM(T) 78X1 50 mbar 310 W)"]


def test_door_rows_or_pairs_serial_note_and_wrapped_washer():
    lines = ["The spare part numbers of the operation knobs are:",
             "241 2757-20/1, operation knob cpl., savannah (Hymer) or 241 2883-03/1 slider, savannah before Serial-No.",
             "337....",
             "The spare part numbers of the new doors including the new door locking device are:",
             "241 2384-30/3, door, 486mmx758mm, grey (RM 727X, RM 736X)",
             "If the door doesn't close properly, it can be adjusted with a washer (spare part number 734 1146-60/8) on",
             "bottom hinge pin."]
    out = door_rows(lines)
    assert out["2412757201"] == ["operation knob cpl., savannah (Hymer) (before Serial-No. 337....)"]
    assert out["2412883031"] == ["slider, savannah (before Serial-No. 337....)"]
    assert out["2412384303"] == ["door, 486mmx758mm, grey (RM 727X, RM 736X) incl. the new door locking device"]
    assert out["7341146608"] == ["Washer for the bottom hinge pin (door adjustment)"]


def test_label_rows_label_and_number_on_one_baseline():
    out = label_rows(["__", "Gas pipe, long: 241 2423-90/3", "Service-Kit:", "295 2461-40/4"], "__")
    assert out == {"2412423903": ["Gas pipe, long"], "2952461404": ["Service-Kit"]}

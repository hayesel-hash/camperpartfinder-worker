"""Synthetic line tests for scripts/aftermarket_pdf/pd_catalogue_models.py (invented model numbers, no PD content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import pd_catalogue_models as pd  # noqa: E402


def test_three_columns_take_their_own_amp_and_output():
    lines = [
        (40, 200, "80 AMP"), (322, 200, "60 AMP"),
        (40, 220, "Retail Model PD9980AV*"), (322, 220, "Retail Model PD9960-CV"),
        (40, 230, "OEM Model PD9980A*"), (322, 230, "OEM ModelPD9960-C"),
        (40, 270, "14.4 VDC, 80 Amp"), (322, 270, "14.4 VDC, 60 Amp"),
    ]
    found, holds = pd.read_lines(sorted(lines, key=lambda r: (round(r[1] / 3), r[0])), "")
    assert not holds
    assert found["PD9980AV"] == {"role": "retail model", "amp": "80"}
    assert found["PD9980A"] == {"role": "OEM model", "amp": "80"}
    assert found["PD9960-C"] == {"role": "OEM model", "amp": "60"}


def test_label_value_table_and_csv_rows_get_no_current():
    text = "Replacement Converter Section:"
    lines = [
        (433, 567, "Model PD9945CSV, Weight: 3.0 lbs."), (283, 576, "Replacement Converter Section:"),
        (433, 589, "Model PD9960CSV, Weight: 4.0 lbs."),
        (433, 610, "Input: 105-130VAC 50/60Hz 725 Watts"), (283, 614, "PD9945KA Converter"),
        (433, 621, "Output: 13.6-14.6 VDC 45 Amps"),
        (433, 642, "Input: 105-130VAC 50/60Hz 1,000 Watts"), (283, 647, "PD9960K Converter"),
        (433, 654, "Output: 13.6-14.6 VDC 60 Amps"),
    ]
    found, _ = pd.read_lines(lines, text)
    assert found["PD9945CSV"] == {"role": "replacement converter section", "amp": None}
    assert found["PD9960CSV"] == {"role": "replacement converter section", "amp": None}
    assert found["PD9945KA"] == {"role": "converter", "amp": "45"}
    assert found["PD9960K"] == {"role": "converter", "amp": "60"}


def test_series_names_are_not_models_and_label_alone_reaches_next_line():
    lines = [
        (10, 100, "The Charge Wizard is built into our PD9000, PD9100 and PD9200 series converters."),
        (10, 120, "In-the-field programming the PD9900 Series for battery type"),
        (350, 330, "Retail Models:"), (350, 342, "PD9945KV & PD9960KV"),
        (126, 512, "PD9940-24A*"), (108, 555, "27.2 VDC, 40 Amp"),
    ]
    found, _ = pd.read_lines(lines, "")
    assert set(found) == {"PD9945KV", "PD9960KV", "PD9940-24A"}
    assert found["PD9945KV"]["role"] == "retail model"
    assert found["PD9940-24A"] == {"role": "model", "amp": "40"}


def test_colon_amp_and_series_key():
    found, _ = pd.read_lines([(300, 400, "PD9955V : 55 AMP")], "")
    assert found["PD9955V"] == {"role": "model", "amp": "55"}
    assert pd.series_key("INTELI-POWER 9100L SERIES") == "9100L"
    assert pd.series_key("INTELI-POWER 24 VOLT") == "24 VOLT"
    assert pd.series_key("5100 & 5200 SERIES") == "5100 & 5200"

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import enduro_brochure as eb  # noqa: E402


def test_model_code_kept_and_page_ref_dropped():
    occ = eb.occurrences(["Technische Daten EM515FL       Art.-Nr. 11774"], 8)
    assert occ == [{"page": 8, "number": "11774", "desc": "EM515FL", "td": True}]
    occ = eb.occurrences(["• AS201 (AL-KO)      Art.-Nr. 11798FL (S.14)"], 21)
    assert occ[0]["number"] == "11798FL" and occ[0]["desc"] == "AS201 (AL-KO)"


def test_short_label_takes_line_above_but_not_a_numbered_line():
    occ = eb.occurrences(["Montageset AL-KO M", "bis 1800 kg Art.-Nr.: 11993"], 23)
    assert occ[0]["desc"] == "Montageset AL-KO M bis 1800 kg"
    occ = eb.occurrences(["2 x Spacer Set, 15mm passend für Montageklammer 50 x 50", "Art. Nr.11777"], 22)
    assert occ[0]["desc"] == "2 x Spacer Set, 15mm passend für Montageklammer 50 x 50"
    occ = eb.occurrences(["LI1220BT Art.-Nr. 11783 und", "Technische Daten Art.-Nr. 84251"], 16)
    assert [o["number"] for o in occ] == ["11783"]


def test_accessory_wording_dropped_and_conflicts_held():
    occ = eb.occurrences(["Bluetooth-Adapter  BC101 als Zubehör, Art.-Nr. 11797 (S.21)"], 8)
    assert occ[0]["desc"] == "Bluetooth-Adapter BC101"
    rows, held = eb.resolve([{"page": 1, "number": "1", "desc": "A b c", "td": False},
                             {"page": 2, "number": "1", "desc": "X y z", "td": False}])
    assert not rows and held == {"1": ["A b c", "X y z"]}

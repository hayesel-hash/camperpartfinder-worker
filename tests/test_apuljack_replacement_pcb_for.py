import importlib.util
import pathlib

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "apuljack_replacement_pcb_for.py"
_spec = importlib.util.spec_from_file_location("apuljack_replacement_pcb_for", _p)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

PAGE = """ \n©2024ÊApuljackÊElectronicsÊLtd \n \nDocÊRef:ÊAE-UI-00009ÊV2.0 \nAE 183-T56 \n
Replacement Control Panel PCB for Nordelettronica         \nNE183-T56 (1432.183.02) \n \nProduct Code: CTP-APU-002-NE \n"""


def test_title_with_bracketed_number():
    code, brand, model, br, item, held, ref = m.parse_text(PAGE)
    assert (code, brand, model, br, held) == ("CTP-APU-002-NE", "Nordelettronica", "NE183-T56", "1432.183.02", None)
    assert item == "Control Panel PCB"
    assert ref == "AE-UI-00009 V2.0"


def test_without_bracket():
    t = "Replacement Display PCB for Nordelettronica NE190\nProduct Code: CTP-APU-009-NE"
    assert m.parse_text(t)[1:4] == ("Nordelettronica", "NE190", None)


def test_alternatives_held():
    t = "Replacement Control Panel PCB for Nordelettronica NE183 / NE190\nProduct Code: CTP-APU-002-NE"
    assert m.parse_text(t)[5].startswith("alternatives")


def test_plain_replacement_for_and_for_the_do_not_match():
    assert m.parse_text("Replacement for BCA PS276 and PS277\nProduct Code: CHR-APU-001-NE")[5] is not None
    assert m.parse_text("Replacement PCB for the Truma panel\nProduct Code: X-APU-1")[5] is not None


def test_lowercase_replaces_sentence_not_read():
    t = ("Product Code: SEN-APU-001-NE\nThis replaces the Thetford boards with the part number 50569 or 42775.")
    assert m.parse_text(t)[5] is not None


EM40 = """ \n©2024ÊApuljackÊElectronicsÊLtd \n \nDocÊRef:ÊAE-FI-00008ÊV2.1 \nAE EM40  \nFuse Board Module \n
Replacement PCB for the original Sargent EM40 \n \nProduct Code: MOD-APU-005-NE \n \nREAD THE FITTING INSTRUCTIONS"""


def test_for_the_original_brand_model():
    code, brand, model, br, item, held, ref = m.parse_text(EM40)
    assert (code, brand, model, br, item, held) == ("MOD-APU-005-NE", "Sargent", "EM40", None, "PCB", None)
    assert ref == "AE-FI-00008 V2.1"


def test_for_the_original_alternatives_still_held():
    t = "Replacement PCB for the original Sargent EM40 / EM50\nProduct Code: MOD-APU-005-NE"
    assert m.parse_text(t)[5].startswith("alternatives")

import importlib.util
import pathlib

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "apuljack_direct_swap.py"
_spec = importlib.util.spec_from_file_location("apuljack_direct_swap", _p)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

P1 = " \n©Ê2026ÊApuljackÊElectronicsÊLtd \n \nDocÊRef:ÊAE-UI-00022ÊV3.0 \nZF0268 PLUS \nUser Instructions \nPart Number: 12355 \n"
P2 = "Index: \n1. \nOverview \n2. \nInstallation \n"
P3 = ("1. Overview \nThe Apuljack Electronics ZF0268 PLUS is a replacement for the ZF0268 control panel, \n"
      "offering an improved user experience. \n2. Installation \n"
      "The ZF0268 Plus is a direct swap for the original Zonefollow ZF0268, the replacement \n"
      "product is the same size and connectors are the same as the original.   \n")


def test_zf0268_sheet():
    assert m.parse_pages([P1, P2, P3]) == ("12355", "Zonefollow", "ZF0268", None, "AE-UI-00022 V3.0", 3)


def test_no_part_number_held():
    assert m.parse_pages([P1.replace("Part Number: 12355", ""), P3])[3].startswith("page 1 has not")


def test_no_swap_sentence_held():
    assert m.parse_pages([P1, P2])[3].startswith("not exactly one direct-swap")


def test_two_different_targets_held():
    p4 = "The ZF0268 Plus is a direct swap for the original Zonefollow ZF0270."
    assert m.parse_pages([P1, P3, p4])[3].startswith("not exactly one direct-swap")


def test_title_model_mismatch_held():
    p1 = P1.replace("ZF0268 PLUS", "ZF0300 PLUS")
    assert m.parse_pages([p1, P3])[3].startswith("page-1 title model")


def test_code_kept_as_printed_letter_o():
    p1 = P1.replace("ZF0268 PLUS", "ZFO268 PLUS")
    p3 = P3.replace("Zonefollow ZF0268", "Zonefollow ZFO268")
    assert m.parse_pages([p1, p3])[2] == "ZFO268"

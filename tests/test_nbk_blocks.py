import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location(
    "nbk_blocks", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "nbk_blocks.py")
nbk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nbk)


def test_slash_brand_cells_unchanged():
    assert nbk.split_equiv("LIP/236575") == [("Lippert", "236575")]
    assert nbk.split_equiv("ATW/91602") == [("Atwood", "91602")]


def test_brand_space_number_cells_are_read():
    # 28 Nov fix: these used to glue into one number-shaped token and were dropped
    assert nbk.split_equiv("DOMETIC 3851299036, 3851299010") == [("Dometic", "3851299036"), ("Dometic", "3851299010")]
    assert nbk.split_equiv("COLEMAN 1468B3239, 1468A3239") == [("Coleman", "1468B3239"), ("Coleman", "1468A3239")]
    assert nbk.split_equiv("DOMETIC 3308106.000B") == [("Dometic", "3308106.000B")]


def test_unknown_or_abbreviated_brands_are_not_guessed():
    assert nbk.split_equiv("DOM 385310063") == []
    out = nbk.split_equiv("KLAUBER 523900, LIPPERT 383745, K01469-B300")
    assert ("Lippert", "383745") in out
    assert all(b != "Klauber" for b, _ in out)
    assert nbk.split_equiv("DOMETIC 3105054.005, CENTURY ORV4540, DUO THERM F42C40A61") == [
        ("Dometic", "3105054.005"), ("Duo-Therm", "F42C40A61")]

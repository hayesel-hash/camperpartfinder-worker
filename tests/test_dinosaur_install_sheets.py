import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf"))

from dinosaur_install_sheets import brand_of, parse_fan_sentence, parse_table_lines  # noqa: E402


def test_table_lines_split_ampersand_rows_and_ignore_text_before_header():
    text = ("is being replaced, as illustrated in this table.\n"
            "Replacing Norcold® part # Jumper position\n"
            "621267 & 621267.001 67\n"
            "> 621270 &621270.001 70 pz\n"
            "619361 67\n"
            "632168.001 67\n")
    assert parse_table_lines(text) == [("621267", "67"), ("621267.001", "67"), ("621270", "70"), ("621270.001", "70"),
                                       ("619361", "67"), ("632168.001", "67")]


def test_table_lines_need_the_header():
    assert parse_table_lines("621267 & 621267.001 67\n") == []


def test_fan_sentence_names_brand_and_number():
    text = ("IF you are replacing an OEM fan board such as the Suburban® PN232613 \n"
            "or the Atwood® /Hydroflame® PN37875. This mode select jumper STAYS \non both pins.")
    rows = parse_fan_sentence(text)
    assert rows == [("Suburban®", "232613"), ("Atwood® /Hydroflame®", "37875")]
    assert [brand_of(b) for b, _ in rows] == ["Suburban", "Atwood"]


def test_fan_sentence_absent_gives_nothing():
    assert parse_fan_sentence("IF you are upgrading an older furnace that has a standard ignitor board") == []

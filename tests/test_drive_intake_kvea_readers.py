"""Unit tests for the readers added / extended by the 29 Nov 2026 15:19 Drive intake run (no maker content: synthetic
word boxes only)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import alde_uk_price_list as alde  # noqa: E402
import dometic_au_item_table as au  # noqa: E402
import dometic_swap_guide as swap  # noqa: E402


def test_swap_guide_classify():
    assert swap.classify("N3112A")["state"] == "ok"
    assert swap.classify("T2160")["number"] == "T2160"
    v = swap.classify("T1090 Floor level")
    assert v["state"] == "ok_variant" and v["number"] == "T1090" and v["variant"] == "Floor level"
    for bad in ("N4175E+", "N112 1P", "N4100A-", "N4145E+ N4145A", ""):
        assert swap.classify(bad)["state"] == "held", bad


def test_swap_guide_card():
    w = []

    def put(x, y, text, width=30):
        w.append((x, y, x + width, y + 8, text))

    put(70, 438, "THETFORD", 50)
    put(84, 460, "MODEL", 24)
    put(52, 484, "N3100A", 25); put(78, 484, "/", 3); put(84, 484, "N4100E+", 28)
    put(52, 492, "N100", 16); put(70, 492, "1P", 8)
    put(177, 447, "Model", 20); put(236, 447, "RM", 9); put(247, 447, "10.5T", 16)
    put(172, 464, "W", 6); put(226, 468, "523", 12); put(239, 468, "x", 3); put(244, 468, "821", 11)
    put(176, 509, "Volume", 24); put(244, 509, "93", 8); put(253, 509, "L", 3)
    put(181, 530, "SKU", 13); put(230, 530, "9600027098", 40)
    put(340, 484, "N9999A", 25)  # next card's list: right of the label, never read
    cards = swap._cards(w)
    assert len(cards) == 1
    c = cards[0]
    assert c["model"] == "RM 10.5T" and c["sku"] == "9600027098" and c["volume"] == "93 L"
    assert c["items"] == ["N3100A", "N4100E+", "N100 1P"]


def test_au_numeric_codes_and_nine_digit_hold():
    words = [(63, 101, 114, "Item"), (87, 101, 114, "No"), (155, 101, 114, "Description"),
             (34, 115, 128, "001"), (63, 115, 128, "2426011199"), (155, 115, 128, "COVER"), (190, 115, 128, "COMPLETE"),
             (34, 129, 141, "024"), (63, 129, 141, "242601187"), (155, 129, 141, "PCB")]
    held = []
    rows = au.rows_from_words(words, held)
    assert rows == [("001", "2426011199", "COVER COMPLETE")]
    assert held == ["242601187"]


def test_au_free_mode():
    words = [(375, 94, 105, "Description"), (63, 94, 105, "PW1500"),
             (31, 172, 183, "5"), (54.7, 172, 183, "4470000014"), (130, 172, 183, "ARM"), (155, 172, 183, "2.5M"),
             (31, 188, 198, "6"), (54.7, 188, 198, "4470000015"), (130, 188, 198, "ARM"), (155, 188, 198, "RH")]
    rows = au.rows_free(words, [])
    assert rows == [("5", "4470000014", "ARM 2.5M"), ("6", "4470000015", "ARM RH")]


def test_alde_price_list_rows():
    words = [(130, 127, 136, "RETAIL"), (158, 127, 136, "PRODUCTS"),
             (41, 139, 148, "4070‐120"), (102, 139, 148, "8"), (130, 139, 148, "ANTIFREEZE"), (482, 139, 148, "2,673.00"),
             (41, 151, 160, "3020‐113"), (102, 151, 160, "24"), (130, 151, 160, "[SEE"), (150, 151, 160, "3020‐112]"),
             (41, 163, 172, "0714871"), (102, 163, 172, "53"), (130, 163, 172, "RUBBER"), (160, 163, 172, "REDUCER"),
             (41, 175, 184, "3020‐9090"), (102, 175, 184, "21"), (130, 175, 184, "BOILER")]
    rows, held = alde._rows(words, 1)
    assert rows == [("RETAIL PRODUCTS", "4070120", "4070‐120", "ANTIFREEZE"),
                    ("RETAIL PRODUCTS", "0714871", "0714871", "RUBBER REDUCER")]
    assert {h.get("code") for h in held} == {"3020‐113", "3020‐9090"}

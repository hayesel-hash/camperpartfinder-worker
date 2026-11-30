"""Synthetic tests for valterra_replaces_rows.py and valterra_phoenix_cards.py (invented numbers, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import valterra_phoenix_cards as vpc  # noqa: E402
import valterra_replaces_rows as vrr  # noqa: E402


def words_line(x, y, text, step=4, h=10):
    out = []
    for t in text.split():
        out.append((x, x + 6 * len(t), y - h, y, t))
        x += 6 * len(t) + step
    return out


def test_replaces_rows_wrap_and_labels():
    ws = words_line(36, 129, "PF999001") + words_line(92, 129, "Test Valve, Replaces Acme #12-3,")
    ws += words_line(357, 129, "10")
    ws += words_line(443, 149, "PF999001")  # photo label on its own baseline between the two description lines
    ws += words_line(92, 140, "Pair, Brass, Carded")
    ws += words_line(36, 160, "PF999002") + words_line(92, 160, "Test Seat, Pair") + words_line(357, 160, "10")
    rows = vrr.rows(ws)
    assert rows[0] == ("PF999001", "Test Valve, Replaces Acme #12-3, Pair, Brass, Carded")
    st = vrr.statements(rows)
    assert st == [("PF999001", "Acme", "12-3", rows[0][1])]


def test_phoenix_card():
    ws = words_line(45, 150, "Test stem for test faucets.")
    ws += words_line(45, 164, "Replaces Acme #77-1.")
    ws += [(105, 122, 182, 190, "Valterra"), (154, 162, 182, 190, "Old"), (163, 181, 182, 190, "Phoenix"),
           (104, 113, 188, 196, "Part"), (114, 122, 188, 196, "No.")]
    ws += [(52, 82, 196, 209, "Phoenix"), (97, 134, 196, 209, "PF999020"), (158, 182, 196, 209, "9-9-0"),
           (499, 531, 193, 206, "PF999020")]
    cards = vpc.cards(ws)
    assert len(cards) == 1
    c = cards[0]
    assert (c["valterra"], c["old_phoenix"], c["brand"]) == ("PF999020", "9-9-0", "Phoenix")
    assert c["statements"] == [{"brand": "Acme", "number": "77-1"}]

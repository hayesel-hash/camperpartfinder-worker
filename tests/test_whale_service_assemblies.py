"""Tests for scripts/aftermarket_pdf/whale_service_assemblies.py rows_from_words (two-line titles, 29 Nov 2026)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "whale", os.path.join(HERE, "..", "scripts", "aftermarket_pdf", "whale_service_assemblies.py"))
whale = importlib.util.module_from_spec(spec)
spec.loader.exec_module(whale)


def line(y, parts, size=9.0):
    """parts [(x0, text)] -> words (x0, top, bottom, size, text, x1), 5 pt per character"""
    out = []
    for x0, text in parts:
        x = x0
        for t in text.split():
            out.append((x, y - size, y, size, t, x + 5 * len(t)))
            x += 5 * len(t) + 3
    return out


HEAD = line(60, [(70, "Whale Gusher 30 Pump")], size=13.8)


def test_two_line_title_followed_by_containing_is_read():
    words = HEAD + line(100, [(70, "AK3050"), (114, "Service kit with complete set of")]) \
        + line(111, [(114, "serviceable parts for G30")]) + line(122, [(114, "Containing:")])
    rows, held, unread = whale.rows_from_words(words)
    assert rows == [("AK3050", "Service kit with complete set of serviceable parts for G30", "Whale Gusher 30 Pump")]
    assert held == []


def test_next_line_not_followed_by_containing_stays_held():
    words = HEAD + line(100, [(70, "AK3037"), (114, "Shower hose connectors beige assembly")]) \
        + line(111, [(114, "Outer collars")]) + line(122, [(114, "Inner collars")])
    rows, held, unread = whale.rows_from_words(words)
    assert rows == [] and [h["number"] for h in held] == ["AK3037"]


def test_continuation_starting_with_a_quantity_stays_held():
    words = HEAD + line(100, [(70, "AS3018"), (114, "Inlet & outlet nipple kit")]) \
        + line(111, [(114, "1 nipple")]) + line(122, [(114, "Containing:")])
    rows, held, unread = whale.rows_from_words(words)
    assert rows == [] and [h["number"] for h in held] == ["AS3018"]


if __name__ == "__main__":
    test_two_line_title_followed_by_containing_is_read()
    test_next_line_not_followed_by_containing_stays_held()
    test_continuation_starting_with_a_quantity_stays_held()
    print("ok")

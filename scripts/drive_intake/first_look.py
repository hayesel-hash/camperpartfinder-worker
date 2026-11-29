"""First look at distributor / dealer catalogue splits before building a reader.

For each PDF: page count, permissions (copy protection), text-layer size, and every line that names a
maker-number column or a replacement statement ("Vergleichs-Nr.", "Original-Nr.", "Hersteller-Nr.",
"ersetzt", "Ersatz für", "replaces", "AL-KO-Nr." ...). A split with no such line has nothing a current lane
can load: its numbers are the dealer's own order numbers (never parts), and maker names beside them are
product names or fitment.

usage: python3 -I first_look.py <pdf> [<pdf> ...]
"""
from __future__ import annotations

import collections
import re
import sys

import pymupdf

LABELS = re.compile(
    r"(Vergleich\w*|Original[- ]?Nr|OE[- ]?Nr|Hersteller[- ]?Nr|ersetzt|Ersatz f\w+r|replaces|AL-KO[- ]?Nr|"
    r"Knott[- ]?Nr|BPW[- ]?Nr|Referenz|Ref\.? ?Nr|cross[- ]?ref\w*|Erstausr\w*|Nr\. ?AL-KO|Nr\. ?Knott|"
    r"OLD PART|NEW PART|superseded)",
    re.I,
)


def first_look(path: str, examples: int = 4) -> dict:
    doc = pymupdf.open(path)
    hits: dict[str, list[tuple[int, str]]] = collections.defaultdict(list)
    chars = 0
    for i, page in enumerate(doc):
        text = page.get_text()
        chars += len(text)
        for line in text.splitlines():
            for m in LABELS.finditer(line):
                hits[m.group(1).lower()].append((i + 1, line.strip()[:100]))
    return {
        "file": path.rsplit("/", 1)[-1],
        "pages": doc.page_count,
        "permissions": doc.permissions,
        "copy_allowed": bool(doc.permissions & pymupdf.PDF_PERM_COPY),
        "chars": chars,
        "labels": {k: len(v) for k, v in hits.items()},
        "examples": {k: v[:examples] for k, v in hits.items()},
    }


def main(argv: list[str]) -> int:
    for path in argv[1:]:
        r = first_look(path)
        print(f"## {r['file']}: {r['pages']} pp, copy_allowed={r['copy_allowed']}, chars={r['chars']}, labels={r['labels']}")
        for label, rows in r["examples"].items():
            for page, line in rows:
                print(f"   {label:>14}  p{page}: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

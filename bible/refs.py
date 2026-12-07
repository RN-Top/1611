"""Reads Bible references like
"John 3:16", "1 Jn 4:8" or "Ps 23:1-3".
"""

import re

from data.books import find_book

PATTERN = re.compile(
    r"^\s*(.+?)\s*(\d+)\s*[:.]\s*(\d+)"
    r"(?:\s*[-–]\s*(\d+))?\s*$"
)


def parse(text):
    """(book, chapter, first, last) or None."""
    m = PATTERN.match(text or "")
    if not m:
        return None
    book = find_book(m.group(1))
    if not book:
        return None
    ch = int(m.group(2))
    first = int(m.group(3))
    last = int(m.group(4) or first)
    if last < first:
        first, last = last, first
    if last - first > 30:
        last = first + 30
    return book, ch, first, last


def label(book, ch, first, last=None):
    if last and last != first:
        return f"{book} {ch}:{first}-{last}"
    return f"{book} {ch}:{first}"

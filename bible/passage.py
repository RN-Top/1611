"""Reads a passage to search: a verse,
verses, a chapter, chapters, or a whole
book.

  "John 3:16"      one verse
  "Psalm 23:1-4"   verses
  "Genesis 1"      a chapter
  "Genesis 1-3"    chapters
  "Ruth"           a whole book
  "Torah", "Gospels", "Old Testament",
  "New Testament", "Whole Bible"
"""

import re

from bible import refs
from data.books import NAMES
from data.books import find_book

GROUPS = {
    "wholebible": ("Whole Bible", None),
    "bible": ("Whole Bible", None),
    "all": ("Whole Bible", None),
    "oldtestament": ("Old Testament", "OT"),
    "ot": ("Old Testament", "OT"),
    "hebrewbible": ("Old Testament", "OT"),
    "newtestament": ("New Testament", "NT"),
    "nt": ("New Testament", "NT"),
    "torah": ("Torah", ("Genesis", "Deuteronomy")),
    "law": ("Torah", ("Genesis", "Deuteronomy")),
    "pentateuch": ("Torah",
                   ("Genesis", "Deuteronomy")),
    "gospels": ("Gospels", ("Matthew", "John")),
    "prophets": ("Prophets", ("Isaiah", "Malachi")),
}


def _group(b, text):
    key = "".join(c for c in text.lower()
                  if c.isalnum())
    key = key.replace("the", "", 1) \
        if key.startswith("the") else key
    if key not in GROUPS:
        return None, []
    label, what = GROUPS[key]
    if what is None:
        return label, list(b.verses)
    if what in ("OT", "NT"):
        return label, [r for r in b.verses
                       if r[3] == what]
    first, last = NAMES.index(what[0]), \
        NAMES.index(what[1])
    keep = set(NAMES[first:last + 1])
    return label, [r for r in b.verses
                   if r[0] in keep]


CHAPTERS = re.compile(
    r"^\s*(.+?)\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*$"
)


def rows_of(b, text):
    """(label, [verse rows]) or (None, [])."""
    text = (text or "").strip()
    if not text:
        return None, []
    label, rows = _group(b, text)
    if rows:
        return label, rows
    ref = refs.parse(text)
    if ref:
        book, c, first, last = ref
        rows = [b.verse(book, c, v)
                for v in range(first, last + 1)]
        rows = [r for r in rows if r]
        return refs.label(*ref), rows
    book = find_book(text)
    if book:
        rows = [r for r in b.verses if r[0] == book]
        return book, rows
    m = CHAPTERS.match(text)
    if m:
        book = find_book(m.group(1))
        if book:
            a = int(m.group(2))
            z = int(m.group(3) or a)
            if z < a:
                a, z = z, a
            rows = [r for r in b.verses
                    if r[0] == book and a <= r[1] <= z]
            label = f"{book} {a}"
            if z != a:
                label += f"-{z}"
            return label, rows
    return None, []

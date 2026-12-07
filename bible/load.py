"""Reads the packed data files.

data/bible/ot.json.gz  King James Old
    Testament, each English word tied to
    the Hebrew words behind it.
data/bible/nt.json.gz  King James New
    Testament, tied to the Greek words of
    the Textus Receptus.
data/strongs/*.json.gz  Strong's Hebrew
    and Greek dictionaries.

A verse is [chapter, verse, tokens, words]
(words: the Hebrew or Greek words in their
own order, for letter patterns).
A token is plain text (a str) or a word:
[english, flag, strongs_numbers, words].
flag: '' plain, 'i' italic (added by the
translators), 'd' LORD, 't' psalm title,
'h' hidden (an original word with no
English word of its own).
"""

import gzip
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read_gz(rel):
    path = DATA / rel
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def testament(t):
    """{book: [verse, ...]} for 'OT' or 'NT'."""
    return read_gz(f"bible/{t.lower()}.json.gz")


def strongs(t):
    """{number: [lemma, translit, meaning,
    kjv_renderings]}"""
    name = "hebrew" if t == "OT" else "greek"
    raw = read_gz(f"strongs/{name}.json.gz")
    return {int(k): v for k, v in raw.items()}

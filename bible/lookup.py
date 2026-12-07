"""Turns what the user typed into a number.

- A reference ("John 3:16"): the total of
  the Hebrew or Greek words of the verse.
- A number: itself.
- Words: each word is counted on its own
  and the totals are added:
  * Hebrew or Greek letters: counted as
    typed.
  * An English word the King James uses:
    the Hebrew or Greek word it translates
    (its Strong's dictionary form).
  * Any other name: spelled in Hebrew
    letters the modern Israeli way.
"""

import re

from bible import refs
from bible import tokens as K
from bible.index import STOP
from ciphers import english
from ciphers import greek
from ciphers import hebrew
from translit.en_to_he import prepare_hebrew


def _part(word, how, t, spelling, value,
          num=None, options=None):
    return {
        "word": word, "how": how, "t": t,
        "spelling": spelling, "value": value,
        "num": num, "options": options or [],
    }


def verse_range(bible, ref):
    """[(verse tuple), ...] or []."""
    book, c, first, last = ref
    out = []
    for v in range(first, last + 1):
        row = bible.verse(book, c, v)
        if row:
            out.append(row)
    return out


def word_part(bible, word, pick=0):
    if hebrew.is_hebrew(word):
        return _part(word, "typed in Hebrew", "OT",
                     word, hebrew.value(word))
    if greek.is_greek(word):
        return _part(word, "typed in Greek", "NT",
                     word, greek.value(word))
    clean = re.sub(r"[^A-Za-z']", "", word)
    if not clean:
        return None
    if clean.lower() in STOP:
        return _part(word, "small word, not counted",
                     None, "", 0)
    opts = bible.options(clean)
    if opts:
        t, n, _ = opts[min(pick, len(opts) - 1)]
        lemma = bible.entry(t, n)[0]
        return _part(
            word, "King James word", t, lemma,
            bible.lemma_value[(t, n)], n, opts,
        )
    he, _ = prepare_hebrew(clean, "modern")
    return _part(
        word, "spelled in Hebrew letters", "OT",
        he, hebrew.value(he),
    )


def resolve(bible, text, picks=None):
    """Returns a dict:
    kind: 'verse', 'number', 'words' or ''
    value: the total
    parts: one per word (kind 'words')
    verses: verse tuples (kind 'verse')
    simple: English A=1 total (modern)
    """
    text = (text or "").strip()
    out = {"kind": "", "value": 0, "parts": [],
           "verses": [], "text": text,
           "simple": english.value(text)}
    if not text:
        return out
    if text.isdigit():
        out.update(kind="number", value=int(text))
        return out
    ref = refs.parse(text)
    if ref:
        rows = verse_range(bible, ref)
        if rows:
            out.update(
                kind="verse", verses=rows,
                ref=refs.label(*ref),
                t=rows[0][3],
                value=sum(r[5] for r in rows),
            )
            return out
    picks = picks or {}
    parts = []
    for i, w in enumerate(text.split()):
        p = word_part(bible, w, picks.get(i, 0))
        if p:
            parts.append(p)
    out.update(
        kind="words", parts=parts,
        value=sum(p["value"] for p in parts),
    )
    return out


def method_note(res):
    """One line on how the number was made."""
    if res["kind"] == "verse":
        return (
            f"The {K.lang(res['t'])} words behind"
            f" {res['ref']}, added together."
        )
    if res["kind"] == "number":
        return "The number you typed."
    hows = {p["how"] for p in res["parts"]}
    return "Counted from: " + ", ".join(sorted(hows))

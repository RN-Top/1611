"""Shows what shares a number: Bible words,
dictionary words, whole verses, and the
modern English count."""

from html import escape

import streamlit as st

from bible import matches as M
from bible import tokens as K
from styles import render as R
from views.common import show


def word_rows(bible, found):
    rows = []
    for w in found:
        ref = ""
        if w.get("refs"):
            ref = R.ref_of(bible.verses[w["refs"][0]])
        eng = ", ".join(w.get("english", [])[:2])
        rows.append([
            R.orig(w["shown"], w["t"]),
            f"{escape(w['xlit'])}<br>"
            f'<span class="small">{escape(w["meaning"][:90])}'
            "</span>",
            f"{escape(eng)}<br>"
            f'<span class="small">{escape(ref)} ·'
            f" {w['count']} verses</span>",
            w["tag"],
        ])
    return rows


def head_rows(found):
    return [[
        R.orig(h["lemma"], h["t"]),
        f"{escape(h['xlit'])}<br>"
        f'<span class="small">{escape(h["meaning"][:90])}'
        "</span>",
        h["tag"],
        str(h["uses"]),
    ] for h in found]


def show_words(bible, value):
    found = M.words(bible, value)
    if not found:
        show(R.note("No word in the King James Bible's"
                    " Hebrew or Greek counts to"
                    f" {value}."))
        return []
    show(R.table(
        ["Word", "Meaning", "King James", "Strong's"],
        word_rows(bible, found),
    ))
    return found


def show_verse_samples(bible, found, value, n=3):
    for w in found[:n]:
        if w.get("refs"):
            row = bible.verses[w["refs"][0]]
            hits = M.hits_in(row[4], row[3], value)
            show(R.verse(row, hits))


def show_headwords(bible, value):
    found = M.headwords(bible, value)
    if found:
        show(R.table(
            ["Word", "Meaning", "Strong's", "Uses"],
            head_rows(found), num_col=3,
        ))
    else:
        show(R.note("No dictionary word counts to"
                    f" {value}."))


def show_whole_verses(bible, value):
    found = M.verses(bible, value)
    total = M.verse_count(bible, value)
    if not found:
        show(R.note(f"No whole verse adds up to {value}."))
        return []
    show(R.note(f"{total} verse(s) add up to {value}."))
    for row in found:
        show(R.verse(row))
    return found


def show_simple(bible, value):
    words = M.simple(bible, value)
    show(R.note(
        "A modern method (A=1, B=2 … Z=26). No"
        " ancient writer counted English."
    ))
    if words:
        show("<p>" + escape(", ".join(words)) + "</p>")
    else:
        show(R.note("No King James English word"
                    f" counts to {value} this way."))


def all_matches(bible, value, simple_value=None):
    """The full set, in folded sections."""
    with st.expander("Words of the same number",
                     expanded=True):
        found = show_words(bible, value)
        show_verse_samples(bible, found, value)
    with st.expander("Dictionary words (Strong's)"):
        show_headwords(bible, value)
    with st.expander("Whole verses that add up to it"):
        show_whole_verses(bible, value)
    if simple_value:
        with st.expander(
            f"English letters: {simple_value}"
            " (modern)"
        ):
            show_simple(bible, simple_value)


def lang_name(t):
    return K.lang(t) if t else ""

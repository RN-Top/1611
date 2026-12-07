"""The 666 tab.

1. Revelation 13:18 in the King James,
   and the Greek letters behind its
   number.
2. Readings from the ancient world.
3. Words of the Bible that reach 666.
4. Why so many things reach it.
"""

from html import escape

import streamlit as st

from bible import matches as M
from ciphers import greek
from ciphers import hebrew
from data.beast import CLAIMS
from styles import render as R
from views import results
from views.common import bible
from views.common import show
from views.save_bar import save_doc
from save.sheets import beast_doc


def _steps(text, alphabet):
    mod = hebrew if alphabet == "Hebrew" else greek
    return [(c, mod.VALUES[mod.base(c)])
            for c in mod.letters(text)]


def the_verse(b):
    row = b.verse("Revelation", 13, 18)
    hits = M.hits_in(row[4], row[3], 666)
    show(R.verse(row, hits))
    tok = next(
        t for t in row[4]
        if isinstance(t, list) and 5516 in t[2]
    )
    word = tok[3][0]
    show(R.dropcap(
        "Where the King James reads \"Six"
        " hundred threescore and six\", the"
        " Greek text the translators used"
        " writes the number with three letters:"
        " chi, xi and stigma."
    ))
    show(f'<p class="sum">{R.orig(word, "NT")}</p>')
    show(R.sum_line(_steps(word, "Greek")))


def claims(b):
    """Shows the table; returns plain lines
    for saving."""
    rows, lines = [], []
    for name, alpha, spell, note in CLAIMS:
        mod = hebrew if alpha == "Hebrew" else greek
        t = "OT" if alpha == "Hebrew" else "NT"
        rows.append([
            f"<b>{escape(name)}</b><br>"
            f"{R.orig(spell, t)}<br>"
            f'<span class="small">{escape(note)}'
            "</span>",
            str(mod.value(spell)),
        ])
        lines.append(f"{name}: {spell} ="
                     f" {mod.value(spell)}. {note}")
    show(R.table(["Reading", "Total"], rows,
                 num_col=1))
    return lines


def chance(b):
    forms = len(b.forms)
    hits = len(b.by_value.get(666, []))
    text = (
        f"The app knows {forms:,} different"
        " Hebrew and Greek spellings in the"
        f" King James Bible. {hits} of them"
        " count to exactly 666. With so many"
        " ways to spell a name and so many"
        " ways to count, almost any name can"
        " be made to reach 666 if someone"
        " tries hard enough. That is why this"
        " app never points 666 at a living"
        " person."
    )
    show(R.dropcap(text))
    return text


def run():
    b = bible()
    show(R.section("The Number of a Man"))
    the_verse(b)
    show(R.section("Readings from History"))
    show(R.note(
        "Totals counted live by the app."
    ))
    lines = claims(b)
    show(R.section("Words That Reach 666"))
    with st.expander("Bible words of 666",
                     expanded=True):
        found = results.show_words(b, 666)
        results.show_verse_samples(b, found, 666)
    with st.expander("Dictionary words (Strong's)"):
        results.show_headwords(b, 666)
    show(R.section("Why So Many?"))
    text = chance(b)
    save_doc(beast_doc(b, lines, text), "page|666")
    show(R.ornament())

"""The Counting tab: number patterns and
hidden words in any passage, up to the
whole Bible.

Type a verse, verses, a chapter, chapters,
a book, or a group: Torah, Gospels,
Prophets, Old Testament, New Testament,
Whole Bible. The app counts and searches;
every pattern is set beside how often
chance alone would make it.
"""

from html import escape

import streamlit as st

from save.sheets import notes_doc
from styles import render as R
from views import counting_data as CD
from views import counting_show as CS
from views.common import bible
from views.common import show
from views.save_bar import save_doc

INTRO = (
    "Pick a passage, a book, or the Whole Bible."
    " The app looks for number patterns and"
    " hidden words in its Hebrew and Greek. Each"
    " find is set beside what chance alone would"
    " give, so you can tell a true surprise from"
    " an everyday one."
)

ALPHABET = {"OT": "Old Testament (Hebrew)",
            "NT": "New Testament (Greek)"}


def _where(b, i):
    return R.ref_of(b.verses[i])


def scan(text, t, max_skip):
    rows, lines = [], []
    for name, word, n, expect in CD.scan_all(
            text, t, max_skip):
        v = CS.verdict(n, expect)
        rows.append([
            R.orig(word, t) + "<br>"
            f'<span class="small">{escape(name)}</span>',
            f"{n:,}", f"{expect:,}",
            f'<span class="small">{escape(v)}</span>',
        ])
        lines.append(f"{name} {word}: found {n:,},"
                     f" chance {expect:,} ({v})")
    show(R.table(["Word", "Found", "Chance", ""], rows))
    return lines


def show_grid(text, t, paths):
    width = abs(paths[0][1])
    if width > 40:
        return
    g = CD.grid(text, t, tuple(paths), width)
    show(R.note("Laid out in rows of"
                f" {width} letters, the word stands"
                " in a column:"))
    show(CS.grid_html(g, t))


def own_word(b, text, t, max_skip, typed):
    word = CD.target(typed, t)
    if len(word) < 2:
        show(R.note(
            f"“{typed}” has no spelling in the"
            f" {ALPHABET[t]}. Try another word, or"
            " type it in Hebrew or Greek letters."
        ))
        return []
    n, expect, first = CD.hidden(text, t, word,
                                 max_skip)
    v = CS.verdict(n, expect)
    show("<p>" + R.orig(word, t)
         + f" · found <b>{n:,}</b> · chance about"
         f" {expect:,}<br>"
         f'<span class="small">{escape(v)}</span></p>')
    lines = [f"{typed} = {word}: found {n:,};"
             f" chance about {expect:,} ({v})"]
    if first:
        show(R.note("Closest-spaced finds first:"))
    for start, skip, i in first[:6]:
        way = "forwards" if skip > 0 else "backwards"
        s = (f"every {abs(skip)} letters, {way},"
             f" starting in {_where(b, i)}")
        show(f'<p class="small">{escape(s)}</p>')
        lines.append(s)
    if first:
        start, skip, _ = first[0]
        show_grid(text, t, [(start, skip, len(word))])
    return lines


def pair(b, text, t, max_skip, one, two):
    w1, w2 = CD.target(one, t), CD.target(two, t)
    if len(w1) < 2 or len(w2) < 2:
        show(R.note("Both words need a spelling in"
                    f" the {ALPHABET[t]}."))
        return []
    window = int(st.session_state.get(
        "count_window", 50))
    n, expect, top = CD.pair_search(
        text, t, w1, w2, max_skip, window)
    v = CS.verdict(n, expect)
    show("<p>" + R.orig(w1, t) + " + " + R.orig(w2, t)
         + f" · close pairs <b>{n:,}</b> · chance"
         f" about {expect:,}<br>"
         f'<span class="small">{escape(v)}</span></p>')
    lines = [f"{one} {w1} + {two} {w2}: {n:,} close"
             f" pairs; chance about {expect:,} ({v})"]
    for gap, h1, h2, i in top[:5]:
        s = (f"{_where(b, i)}: skips {h1[1]} and"
             f" {h2[1]}, {gap} letters apart")
        show(f'<p class="small">{escape(s)}</p>')
        lines.append(s)
    if top:
        _, h1, h2, _ = top[0]
        show_grid(text, t, [(h1[0], h1[1], len(w1)),
                            (h2[0], h2[1], len(w2))])
    return lines


def hidden_words(b, text, a):
    lines = []
    show(R.note(
        "Reading every 2nd, 3rd, 4th… letter,"
        " forwards and backwards: the \"Bible"
        " code\" method."
    ))
    wanted = int(st.number_input(
        "Largest skip", min_value=2, max_value=3000,
        value=300, step=50, key="count_skip",
    ))
    max_skip = CD.skip_for(a["letters"], wanted)
    if max_skip < wanted:
        show(R.note(f"For a passage this big the skip"
                    f" stops at {max_skip}, so the"
                    " search stays quick."))
    typed = st.text_input(
        "Look for your own word",
        placeholder="e.g. light, Jerusalem, or"
        " Hebrew / Greek letters",
        key="count_word",
    ).strip()
    show("<p><b>Two words close together</b></p>")
    one = st.text_input("First word", key="count_w1",
                        placeholder="e.g. Messiah")
    two = st.text_input("Second word", key="count_w2",
                        placeholder="e.g. David")
    st.number_input("How close (letters apart)",
                    min_value=0, max_value=1000,
                    value=50, step=10,
                    key="count_window")
    for t in a["ts"]:
        if len(a["ts"]) > 1:
            show(f'<p class="vref">{ALPHABET[t]}</p>')
        with st.spinner("Reading every n-th letter…"):
            lines += scan(text, t, max_skip)
        if typed:
            lines += own_word(b, text, t, max_skip,
                              typed)
        if one.strip() and two.strip():
            lines += pair(b, text, t, max_skip,
                          one.strip(), two.strip())
    show(R.note(
        "Long passages hide almost any short word"
        " many times over, and any two words near"
        " each other. A find means something only"
        " if it clearly beats chance."
    ))
    return lines


def run():
    b = bible()
    show(R.note(INTRO))
    text = st.text_input(
        "A passage, book, or the Whole Bible",
        placeholder="e.g. Genesis 1, Psalm 119,"
        " Torah, Gospels, Whole Bible",
        key="count_text",
    ).strip()
    if not text:
        show(R.ornament())
        return
    with st.spinner("Counting every letter (the"
                    " Whole Bible takes a little"
                    " while)…"):
        a = CD.analyse(text)
    if not a:
        show(R.note("That passage was not found. Try"
                    " Genesis 1, Torah or Whole"
                    " Bible."))
        return
    notes = []
    show(R.section(f"Counts: {a['label']}"))
    notes.append(("Counts", CS.counts(a)))

    show(R.section("Twin Verses"))
    notes.append(("Twin Verses", CS.twins(b, a)))

    show(R.section("Mirrors"))
    notes.append(("Mirrors", CS.mirrors(b, a)))

    show(R.section("First and Last Letters"))
    notes.append(("First and Last Letters",
                  CS.first_letters(b, a)))

    show(R.section("Hidden Words (Letter Skips)"))
    notes.append(("Hidden Words",
                  hidden_words(b, text, a)))

    show(R.section("Most Repeated Words"))
    notes.append(("Most Repeated Words",
                  CS.repeated(b, a)))

    save_doc(notes_doc(f"Counting: {a['label']}",
                       notes),
             f"page|count|{text}")
    show(R.ornament())

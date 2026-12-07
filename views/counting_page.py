"""The Counting tab: number patterns and
hidden words in any passage.

Type a verse, verses, a chapter, chapters
or a whole book. The app counts and
searches; every pattern is set beside how
often chance alone would make it.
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
    "Pick a passage and the app looks for number"
    " patterns and hidden words in its Hebrew or"
    " Greek. Each find is set beside what chance"
    " alone would give, so you can tell a true"
    " surprise from an everyday one."
)


def scan(b, text, a, max_skip):
    """The common words, searched by letter
    skips."""
    rows, lines = [], []
    for name, word in CD.SCAN[a["t"]]:
        n, expect, _ = CD.hidden(text, word, max_skip)
        v = CS.verdict(n, expect)
        rows.append([
            R.orig(word, a["t"]) + "<br>"
            f'<span class="small">{escape(name)}</span>',
            f"{n:,}", f"{expect:,}",
            f'<span class="small">{escape(v)}</span>',
        ])
        lines.append(f"{name} {word}: found {n:,},"
                     f" chance {expect:,} ({v})")
    show(R.table(["Word", "Found", "Chance", ""],
                 rows))
    return lines


def own_word(b, text, a, max_skip):
    lines = []
    typed = st.text_input(
        "Look for your own word",
        placeholder="e.g. light, Jerusalem, or Hebrew"
        " / Greek letters",
        key="count_word",
    )
    if not typed.strip():
        return lines
    word = CD.target(typed, a["t"])
    if len(word) < 2:
        show(R.note(
            "That word has no spelling in this"
            " passage's alphabet. Try another, or"
            " type it in Hebrew or Greek letters."
        ))
        return lines
    n, expect, first = CD.hidden(text, word, max_skip)
    v = CS.verdict(n, expect)
    line = (f"{typed} = {word}: found {n:,} times;"
            f" chance gives about {expect:,} ({v}).")
    show("<p>" + R.orig(word, a["t"])
         + f" · found <b>{n:,}</b> · chance about"
         f" {expect:,}<br>"
         f'<span class="small">{escape(v)}</span></p>')
    lines.append(line)
    for start, skip, i in first[:6]:
        way = "forwards" if skip > 0 else "backwards"
        s = (f"every {abs(skip)} letters, {way},"
             f" starting in {R.ref_of(b.verses[i])}")
        show(f'<p class="small">{escape(s)}</p>')
        lines.append(s)
    small = [h for h in first if abs(h[1]) <= 20]
    if small:
        start, skip, _ = small[0]
        g = CD.grid(text, start, skip, len(word))
        show(R.note("The word stands in a column when"
                    " the letters are laid out in rows"
                    f" of {abs(skip)}:"))
        show(CS.grid_html(g, a["t"]))
    return lines


def run():
    b = bible()
    show(R.note(INTRO))
    text = st.text_input(
        "A verse, chapter or book",
        placeholder="e.g. Genesis 1, Psalm 119,"
        " John 1:1-14, Ruth",
        key="count_text",
    ).strip()
    if not text:
        show(R.ornament())
        return
    with st.spinner("Counting every letter…"):
        a = CD.analyse(text)
    if not a:
        show(R.note("That passage was not found. Try"
                    " Genesis 1 or John 1:1-14."))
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
    show(R.note(
        "Reading every 2nd, 3rd, 4th… letter,"
        " forwards and backwards. This is the"
        " \"Bible code\" method."
    ))
    max_skip = int(st.number_input(
        "Largest skip", min_value=2, max_value=3000,
        value=500, step=50, key="count_skip",
    ))
    with st.spinner("Reading every n-th letter…"):
        scanned = scan(b, text, a, max_skip)
    notes.append(("Hidden Words", scanned))
    notes[-1][1].extend(own_word(b, text, a, max_skip))
    show(R.note(
        "Long passages hide almost any short word"
        " many times over. A find means something"
        " only if it clearly beats chance."
    ))

    show(R.section("Most Repeated Words"))
    notes.append(("Most Repeated Words",
                  CS.repeated(b, a)))

    save_doc(notes_doc(f"Counting: {a['label']}",
                       notes),
             f"page|count|{text}|{max_skip}")
    show(R.ornament())

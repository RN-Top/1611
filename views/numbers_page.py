"""The Bible Numbers tab: every number the
King James writes out, in all 66 books,
and what counts to it.

Like 666 and Nero: pick a number, see
every verse that writes it, the names and
words whose Hebrew or Greek reach it, and
a reading. At the bottom: verses that
state a number and hold a word worth it.
"""

import re
from html import escape

import streamlit as st

from bible.numbers import Numbers
from bible.numbers import names
from bible.numbers import self_counting
from bible.patterns import facts
from data.books import NAMES
from save.sheets import notes_doc
from styles import render as R
from views import results
from views.common import bible
from views.common import show
from views.evidence import plain
from views.reading_view import show_reading
from views.save_bar import save_doc

FAMOUS = [666, 153, 144000, 318, 1260, 40, 12, 7,
          70, 1335, 2300, 969, 120]

NOTE = (
    "The user asks what this number, written"
    " in the King James Bible, might mean."
    " Start from the verses where it is"
    " written. Mention traditional meanings"
    " (such as 40 for testing or 7 for"
    " completeness) only as tradition, and"
    " the names that count to it only as"
    " possible links, which may be chance."
)


@st.cache_resource(show_spinner=False)
def _numbers():
    return Numbers(bible())


@st.cache_resource(show_spinner=False)
def _self_counting():
    b = bible()
    return self_counting(b, _numbers())


GAP = r"(?:\s|<[^>]+>)+"


def marked(b, i, phrase):
    """A verse with the written number in
    red, even where the translators' added
    words (italics) sit inside it."""
    html = R.verse(b.verses[i])
    words = [re.escape(w) for w in phrase.split()]
    m = re.search(r"\b" + GAP.join(words) + r"\b", html)
    if not m:
        return html
    inner = re.sub(
        r"(?<![<\w=\"/])\b([A-Za-z]+)\b(?![^<]*>)",
        r'<span class="hit">\1</span>',
        m.group(0),
    )
    return html[:m.start()] + inner + html[m.end():]


def overview(nums):
    rows = [[str(v), str(k)] for v, k in nums.top(12)]
    show(R.table(["Number", "Times written"], rows,
                 num_col=1))
    show(R.note(
        f"{nums.count:,} numbers written out in the"
        f" King James, {len(nums.at)} different"
        " ones."
    ))


def choose(nums):
    way = st.radio(
        "Find a number", ["Famous", "All numbers",
                          "By book"],
        horizontal=True, key="num_way",
    )
    if way == "Famous":
        pick = [v for v in FAMOUS if v in nums.at]
        return st.selectbox(
            "Number", pick, key="num_famous",
            format_func=lambda v:
                f"{v} (written {len(nums.at[v])}×)",
        ), None
    if way == "All numbers":
        return st.selectbox(
            "Number", nums.all(), key="num_all",
            index=nums.all().index(666),
            format_func=lambda v:
                f"{v} (written {len(nums.at[v])}×)",
        ), None
    b = bible()
    book = st.selectbox("Book", NAMES, key="num_book",
                        index=NAMES.index("Revelation"))
    here = sorted({v for v, places in nums.at.items()
                   for i, _ in places
                   if b.verses[i][0] == book})
    if not here:
        show(R.note(f"{book} writes no numbers out."))
        return None, book
    return st.selectbox(
        f"Numbers in {book}", here, key="num_in_book",
        format_func=lambda v: str(v),
    ), book


def where(b, nums, value, book):
    places = nums.at[value]
    if book:
        places = sorted(
            places, key=lambda p: b.verses[p[0]][0] != book)
    lines = []
    n = len(places)
    times = "once" if n == 1 else f"{n} times"
    show(R.note(f"Written {times} in the King"
                " James."))
    for i, phrase in places[:12]:
        show(marked(b, i, phrase))
        lines.append(f"{R.ref_of(b.verses[i])}:"
                     f" {plain(b.verses[i][4])}")
    if len(places) > 12:
        with st.expander(f"All {len(places)} verses"):
            for i, phrase in places[12:120]:
                show(marked(b, i, phrase))
    return lines


def name_rows(b, value):
    found = names(b, value)
    lines = []
    if not found:
        show(R.note(f"No Bible name counts to {value}."))
        return lines
    rows = []
    for t, n, e in found:
        rows.append([R.orig(e[0], t),
                     escape(e[3][:60]),
                     f"{'H' if t == 'OT' else 'G'}{n}"])
        lines.append(f"{e[0]}: {e[3][:60]}")
    show(R.table(["Name", "King James", "Strong's"],
                 rows))
    return lines


def evidence(b, nums, value):
    places = nums.at[value][:8]
    return {
        "number": value,
        "where_the_kjv_writes_it": [
            {"ref": R.ref_of(b.verses[i]),
             "kjv": plain(b.verses[i][4]),
             "written_as": phrase}
            for i, phrase in places
        ],
        "names_that_count_to_it": [
            {"name": e[0], "kjv": e[3][:60]}
            for _, _, e in names(b, value, 6)
        ],
        "note": NOTE,
    }, {R.ref_of(b.verses[i]): b.verses[i]
        for i, _ in places}


def self_count(b):
    found, expect = _self_counting()
    show(R.dropcap(
        f"Across the whole Bible, {len(found)}"
        " verses state a number and also hold a"
        " Hebrew or Greek word worth exactly that"
        f" number. Chance alone would give about"
        f" {expect:.0f}, so as a whole they are"
        " what chance makes. Some may still be"
        " worth reading."
    ))
    lines = [f"{len(found)} found; chance about"
             f" {expect:.0f}"]
    with st.expander("See them"):
        for i, value, phrase, hits in found[:60]:
            row = b.verses[i]
            words = " ".join(R.orig(w, row[3]) for w in hits)
            show(marked(b, i, phrase)
                 + f'<p class="small">{words} ='
                 f" {value}</p>")
            lines.append(f"{R.ref_of(row)}: {phrase} ="
                         f" {value}")
    return lines


def run():
    b = bible()
    nums = _numbers()
    show(R.note(
        "Every number the King James writes out, in"
        " all 66 books. Pick one to see where it is"
        " written and what counts to it, the way"
        " 666 leads to Nero."
    ))
    value, book = choose(nums)
    notes = []
    if value:
        value = int(value)
        show(R.seal(value, "; ".join(facts(value))))
        show(R.section("Where It Is Written"))
        notes.append(("Where It Is Written",
                      where(b, nums, value, book)))
        show(R.section("Names That Count to It"))
        notes.append(("Names That Count to It",
                      name_rows(b, value)))
        show(R.section("A Reading of the Number"))
        ev, refs = evidence(b, nums, value)
        show_reading(ev, refs, value, f"num|{value}",
                     place="num")
        show(R.section("Everything That Shares It"))
        results.all_matches(b, value, value)
    show(R.section("The Most Written Numbers"))
    overview(nums)
    show(R.section("Verses That Count Themselves"))
    notes.append(("Verses That Count Themselves",
                  self_count(b)))
    title = f"Bible Numbers: {value}" if value else \
        "Bible Numbers"
    save_doc(notes_doc(title, notes),
             f"page|numbers|{value}")
    show(R.ornament())

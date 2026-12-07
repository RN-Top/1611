"""The Any Name tab. Three ways:

- Name to number: any name or word, its
  number, and what shares it.
- Number to words: any number, and the
  Bible words and verses that reach it.
- Two names: side by side, and together
  (views/pair_page.py).
"""

import streamlit as st

from styles import render as R
from views import number_view as NV
from views import pair_page
from views import results
from views.common import bible
from views.common import show
from views.reading_page import simple_of
from views.save_bar import save_doc
from save.sheets import name_doc
from save.sheets import number_doc


def name_to_number(b):
    name = st.text_input(
        "Any name or word",
        placeholder="e.g. Ruth, Gabriel, Emma",
        key="any_name",
    )
    if not name.strip():
        return
    res = NV.resolve(b, name, "any")
    if not res["value"]:
        show(R.note("Nothing to count yet."))
        return
    NV.show_number(b, res, "any")
    results.all_matches(b, res["value"],
                        simple_of(res))
    save_doc(name_doc(b, res, simple_of(res)),
             f"page|any|{name}|{res['value']}")


def number_to_words(b):
    value = st.number_input(
        "Any number", min_value=1,
        max_value=99999, value=26, step=1,
        key="any_number",
    )
    value = int(value)
    show(R.seal(value))
    results.all_matches(b, value, value)
    save_doc(number_doc(b, value),
             f"page|num|{value}")


def run():
    b = bible()
    way = st.radio(
        "Which way?",
        ["Name to number", "Number to words",
         "Two names"],
        horizontal=True, key="any_way",
    )
    if way == "Name to number":
        name_to_number(b)
    elif way == "Two names":
        pair_page.run(b)
    else:
        number_to_words(b)

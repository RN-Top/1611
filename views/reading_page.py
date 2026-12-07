"""The Your Reading tab.

1. A name, word or verse (and an
   optional question)
2. Its number, and how it was made
3. The reading
4. What shares the number (folded)
"""

import streamlit as st

from styles import render as R
from views import number_view as NV
from views import results
from views.common import bible
from views.common import show
from views.evidence import gather
from views.reading_view import show_reading
from views.save_bar import save_doc
from save.sheets import name_doc


def _from_link():
    """A shared link (?q=...) fills the box
    the first time the page opens."""
    try:
        q = st.query_params.get("q", "")
    except Exception:
        q = ""
    if q and "phrase" not in st.session_state:
        st.session_state["phrase"] = q


def simple_of(res):
    """The English A=1 number to list, if
    any (not for verses)."""
    if res["kind"] == "words":
        return res["simple"]
    if res["kind"] == "number":
        return res["value"]
    return None


def run():
    _from_link()
    phrase = st.text_input(
        "A name, a word, or a verse",
        placeholder="e.g. Sarah, light, John 3:16",
        key="phrase",
    )
    question = st.text_input(
        "Your question (optional)",
        key="question",
        placeholder="e.g. What should I hold on to?",
    )
    if not phrase.strip():
        show(R.ornament())
        show(R.note("Write above to open the Book."))
        return

    b = bible()
    res = NV.resolve(b, phrase, "read")
    if not res["value"]:
        show(R.note("Nothing to count yet."))
        return

    st.session_state["last_value"] = res["value"]
    show(R.section("The Number"))
    NV.show_number(b, res, "read")

    show(R.section("Your Reading"))
    evidence, refs = gather(b, res, question)
    key = f"{phrase}|{res['value']}|{question}"
    show_reading(evidence, refs, res["value"], key)

    show(R.section("What Shares Your Number"))
    results.all_matches(b, res["value"],
                        simple_of(res))
    save_doc(name_doc(b, res, simple_of(res)),
             f"page|read|{phrase}|{res['value']}")
    show(R.ornament())

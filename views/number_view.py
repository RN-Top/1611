"""Shows how the app made the number: one
row per word, or the verse word by word.
"""

from html import escape

import streamlit as st

from bible import lookup as L
from bible import tokens as K
from styles import render as R
from views.common import BEAST_NOTE
from views.common import show


def _pick_key(place, i, word):
    return f"{place}|pick|{i}|{word}"


def resolve(bible, text, place):
    """Resolve with the user's chosen
    meanings for each English word."""
    picks = {}
    for i, w in enumerate((text or "").split()):
        k = _pick_key(place, i, w)
        picks[i] = st.session_state.get(k, 0)
    return L.resolve(bible, text, picks)


def _label(bible, opt):
    t, n, count = opt
    e = bible.entry(t, n)
    return (
        f"{e[0]} {e[1]} ({K.tag(n, t)}),"
        f" {count}×"
    )


def choices(bible, res, place):
    """Lets the user pick which Hebrew or
    Greek word an English word stands for."""
    for i, p in enumerate(res["parts"]):
        if len(p["options"]) < 2:
            continue
        opts = p["options"]
        st.selectbox(
            f"“{p['word']}” in the King James"
            " translates…",
            list(range(len(opts))),
            format_func=lambda j, o=opts:
                _label(bible, o[j]),
            key=_pick_key(place, i, p["word"]),
        )


def parts_table(res):
    rows = []
    for p in res["parts"]:
        spell = ""
        if p["spelling"]:
            spell = R.orig(p["spelling"], p["t"])
        how = escape(p["how"])
        if p["num"]:
            how += f"<br>{K.tag(p['num'], p['t'])}"
        rows.append([
            escape(p["word"]), spell, how,
            str(p["value"]),
        ])
    show(R.table(
        ["You typed", "Counted as", "How", "Value"],
        rows, num_col=3,
    ))


def show_number(bible, res, place):
    """Seal, then the working."""
    value = res["value"]
    show(R.seal(value, L.method_note(res)))
    if value == 666:
        show(R.note(BEAST_NOTE))
    if res["kind"] == "words":
        parts_table(res)
        choices(bible, res, place)
    elif res["kind"] == "verse":
        show(R.passage(res["verses"]))
        with st.expander("Word by word"):
            for row in res["verses"]:
                show(R.interlinear(row))
    if res["simple"] and res["kind"] == "words":
        show(R.note(
            f"English letters A=1 (a modern"
            f" method): {res['simple']}"
        ))

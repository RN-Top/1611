"""The reading: a title, an opening, a key
verse, the four senses, and counsel.

The key verse is shown from the app's own
King James text, never from the AI.
"""

from html import escape

import streamlit as st

from api import client
from api.interpret import SENSES
from api.interpret import reading
from bible.matches import hits_in
from styles import render as R
from views.common import secret
from views.common import show
from views.save_bar import save_bar

HEADS = {
    "literal": "The Letter",
    "allegorical": "The Figure",
    "moral": "The Walk",
    "anagogical": "The Hope",
}


def _para(text):
    return "".join(
        f"<p>{escape(p.strip())}</p>"
        for p in text.split("\n") if p.strip()
    )


def draw(r, refs, value, ev=None, key=""):
    show(f'<p class="reading-title">'
         f"{escape(r['title'] or 'Your Reading')}</p>")
    if r["opening"]:
        show(R.dropcap(r["opening"]))
    row = refs.get(r["key_ref"])
    if row is None and refs:
        row = next(iter(refs.values()))
    if row:
        hits = hits_in(row[4], row[3], value)
        show(R.verse(row, hits))
    if r["key_word"]:
        show(R.note(r["key_word"]))
    body = ['<div class="reading">']
    for s in SENSES:
        if r[s]:
            body.append(f"<h3>{HEADS[s]}</h3>")
            body.append(_para(r[s]))
    if r["counsel"]:
        body.append("<h3>Counsel</h3>")
        body.append(_para(r["counsel"]))
    body.append("</div>")
    show("".join(body))
    if r["caution"]:
        show(R.note(r["caution"]))
    show(R.note("For reflection, not prophecy."))
    save_bar(r, ev or {}, row, value, key)


def show_reading(evidence, refs, value, key,
                 place="read"):
    api_key = secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note(
            "The reading is not switched on yet:"
            " the app owner needs to add"
            " ANTHROPIC_API_KEY in Streamlit"
            " Secrets."
        ))
        return
    store = st.session_state.setdefault("readings", {})
    if key in store:
        draw(store[key], refs, value, evidence, key)
        return
    if not st.button("Open the Book",
                     key=f"{place}_open"):
        show(R.note("Tap the button for your reading."))
        return
    model = secret("ANTHROPIC_MODEL",
                   client.DEFAULT_MODEL)
    with st.spinner("Turning the pages… (about"
                    " 30 seconds)"):
        try:
            store[key] = reading(evidence, api_key,
                                 model)
        except client.ApiError as e:
            st.error(f"The reading could not be"
                     f" made. Details: {e}")
            return
    draw(store[key], refs, value, evidence, key)

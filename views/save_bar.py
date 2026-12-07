"""Save buttons under every reading: a
picture (PNG) and a text file."""

import streamlit as st

from save.doc import make_doc
from save.picture import to_png
from save.text import file_name
from save.text import to_text
from views.common import show


@st.cache_data(show_spinner=False, max_entries=32)
def _png(key, doc, look):
    """Made once per reading and look."""
    return to_png(doc, look)


def save_bar(r, ev, row, value, key):
    doc = make_doc(r, ev, row, value)
    look = "matrix" if st.session_state.get(
        "matrix", True) else "page"
    show('<div class="section-head">Save Your'
         " Reading</div>")
    left, right = st.columns(2)
    with left:
        st.download_button(
            "Save as picture",
            data=_png(key, doc, look),
            file_name=file_name(doc, "png"),
            mime="image/png",
            key=f"png|{key}",
        )
    with right:
        st.download_button(
            "Save as text",
            data=to_text(doc).encode("utf-8"),
            file_name=file_name(doc, "txt"),
            mime="text/plain",
            key=f"txt|{key}",
        )

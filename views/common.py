"""Shared helpers for the tabs."""

import streamlit as st

from bible.index import Bible

BEAST_NOTE = (
    "666 here is plain arithmetic. Many words"
    " and names reach it by chance, and it"
    " says nothing about any person."
)


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


@st.cache_resource(show_spinner=False)
def _bible():
    return Bible()


def bible():
    with st.spinner("Opening the Bible (the first"
                    " time takes a few seconds)…"):
        return _bible()

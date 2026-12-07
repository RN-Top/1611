"""Adds the 1611 page style."""

from pathlib import Path

import streamlit as st

CSS_FILE = Path(__file__).with_name("page.css")

FONTS = (
    "https://fonts.googleapis.com/css2"
    "?family=IM+Fell+English:ital@0;1"
    "&family=IM+Fell+English+SC"
    "&family=UnifrakturMaguntia"
    "&family=Frank+Ruhl+Libre:wght@400;500"
    "&family=GFS+Didot"
    "&display=swap"
)


def load_page():
    """Call once, right after
    st.set_page_config()."""
    css = CSS_FILE.read_text(encoding="utf-8")
    st.markdown(
        f"<style>@import url('{FONTS}');"
        f"{css}</style>",
        unsafe_allow_html=True,
    )

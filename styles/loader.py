"""Adds the page style: Matrix mode (black,
green, falling code) or the 1611 printed
page."""

from pathlib import Path

import streamlit as st

from styles.rain import rain_html

HERE = Path(__file__).parent
CSS_FILE = HERE / "page.css"
MATRIX_FILE = HERE / "matrix.css"

FONTS = (
    "https://fonts.googleapis.com/css2"
    "?family=IM+Fell+English:ital@0;1"
    "&family=IM+Fell+English+SC"
    "&family=UnifrakturMaguntia"
    "&family=Frank+Ruhl+Libre:wght@400;500"
    "&family=GFS+Didot"
    "&family=Share+Tech+Mono"
    "&display=swap"
)


def load_page(matrix=True):
    """Call once, right after
    st.set_page_config()."""
    css = CSS_FILE.read_text(encoding="utf-8")
    if matrix:
        css += MATRIX_FILE.read_text(encoding="utf-8")
    html = f"<style>@import url('{FONTS}');{css}</style>"
    if matrix:
        html += rain_html()
    st.markdown(html, unsafe_allow_html=True)

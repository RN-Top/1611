"""The 1611 Oracle: the King James Bible,
counted in its Hebrew and Greek.

Eight tabs: your reading, any name,
bible numbers (every number the King
James writes, and what counts to it),
counting (patterns and hidden words), 666,
signs in the news, scripture codes, and
how it works.
"""

import streamlit as st

from styles import render as R
from styles.loader import load_page
from views import about_page
from views import beast_page
from views import codes_page
from views import counting_page
from views import name_page
from views import numbers_page
from views import reading_page
from views import signs_page

st.set_page_config(
    page_title="The 1611 Oracle",
    page_icon="📖",
    layout="centered",
)
st.markdown(R.title(), unsafe_allow_html=True)

# Matrix mode is the main look; switch it
# off for the 1611 printed page.
matrix = st.toggle("Matrix", value=True,
                   key="matrix")
load_page(matrix)

(tab_read, tab_name, tab_nums, tab_count,
 tab_666, tab_signs, tab_codes,
 tab_how) = st.tabs([
    "Your Reading", "Any Name", "Bible Numbers",
    "Counting", "666", "Signs",
    "Scripture Codes", "How It Works",
])

# The other tabs are drawn first: the
# reading tab may end early with "return".
with tab_name:
    name_page.run()

with tab_nums:
    numbers_page.run()

with tab_count:
    counting_page.run()

with tab_666:
    beast_page.run()

with tab_signs:
    signs_page.run()

with tab_codes:
    codes_page.run()

with tab_how:
    about_page.run()

with tab_read:
    reading_page.run()

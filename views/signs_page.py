"""The Signs tab: words from today's news,
counted the King James way.

1. Claude searches the news and lists each
   story's key words (never people).
2. The app finds the Hebrew or Greek word
   the King James uses for each, and
   counts it.
3. Words that reach your number are
   marked in red.
"""

from html import escape

import streamlit as st

from api import client
from api.signs import MAX_SEARCHES
from api.signs import find_news
from bible import tokens as K
from styles import render as R
from views.common import bible
from views.common import secret
from views.common import show


def count_word(b, word):
    """(t, n, value) or None."""
    opts = b.options(word)
    if not opts:
        return None
    t, n, _ = opts[0]
    return t, n, b.lemma_value[(t, n)]


def story_rows(b, story, watch):
    rows = []
    total = 0
    for w in story.get("key_words", [])[:6]:
        w = str(w).strip()
        found = count_word(b, w)
        if not found:
            rows.append([escape(w), '<span class="small">'
                         "not in the King James</span>",
                         "", ""])
            continue
        t, n, val = found
        total += val
        lemma = b.entry(t, n)[0]
        i = b.first.get((t, n))
        ref = R.ref_of(b.verses[i]) if i is not None else ""
        shown = str(val)
        if watch and val == watch:
            shown = f"<b>{val} ✠</b>"
        rows.append([
            escape(w), R.orig(lemma, t),
            f'<span class="small">{K.tag(n, t)}<br>'
            f"{escape(ref)}</span>", shown,
        ])
    return rows, total


def show_story(b, story, watch):
    head = escape(story.get("headline", ""))
    url = escape(story.get("url", ""), quote=True)
    src = escape(story.get("source", ""))
    date = escape(story.get("date", ""))
    show(
        f'<p><a href="{url}" target="_blank">'
        f"<b>{head}</b></a><br>"
        f'<span class="small">{src} · {date}'
        "</span><br>"
        f'{escape(story.get("summary", ""))}</p>'
    )
    rows, total = story_rows(b, story, watch)
    show(R.table(["Word", "Bible word", "Strong's",
                  "Value"], rows, num_col=3))
    mark = " ✠" if watch and total == watch else ""
    show(R.note(f"Key words together: {total}{mark}"))


def run():
    b = bible()
    show(R.note(
        "Today's news, read through the words of"
        " the King James Bible. People are never"
        " named or counted."
    ))
    topic = st.text_input(
        "Topic (optional)",
        placeholder="e.g. weather, harvest, the sea",
        key="signs_topic",
    )
    watch = st.number_input(
        "Your number (optional, 0 for none)",
        min_value=0, max_value=99999,
        value=int(st.session_state.get(
            "last_value", 0)),
        step=1, key="signs_watch",
    )
    api_key = secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note("Signs need ANTHROPIC_API_KEY"
                    " in Streamlit Secrets."))
        return
    store = st.session_state.setdefault("signs", {})
    key = topic.strip().lower()
    if st.button("Search the News", key="signs_go"):
        model = secret("ANTHROPIC_MODEL",
                       client.DEFAULT_MODEL)
        with st.spinner(
            f"Searching the news (up to"
            f" {MAX_SEARCHES} searches, about a"
            " minute)…"
        ):
            try:
                store[key] = find_news(topic, api_key,
                                       model)
            except client.ApiError as e:
                st.error(f"The search failed: {e}")
                return
    stories = store.get(key)
    if stories is None:
        return
    if not stories:
        show(R.note("No stories came back. Try again"
                    " or try another topic."))
        return
    show(R.section("The Signs"))
    for s in stories:
        show_story(b, s, int(watch))
        show(R.ornament())

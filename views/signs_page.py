"""The Signs tab: the whole world's news of
today, read through the words of the King
James Bible.

1. Claude searches the news and lists each
   story's key words (never people).
2. The app finds the Hebrew or Greek word
   behind each one and counts it.
3. Numbers of the Day: numbers that turn
   up in more than one story.
4. Stories that reach your number are
   marked and can get a reading.
5. Every story, with the verse for each
   word.
"""

from datetime import datetime
from datetime import timezone
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

from api import client
from api.signs import MAX_SEARCHES
from api.signs import find_news
from bible import matches as M
from bible import tokens as K
from styles import render as R
from views import results
from views import signs_count as SC
from views.common import bible
from views.common import secret
from views.common import show
from views.evidence import plain
from views.reading_view import show_reading
from views.save_bar import save_doc
from save.sheets import signs_doc

THEMES = [
    "World news", "Weather and the earth",
    "Sky and space", "Harvest and food",
    "Peace and war", "Water and the sea",
    "Light and fire", "Kings and nations",
]

NOTE = (
    "This is a news story. Read its words"
    " through scripture for reflection only."
    " Never say the news fulfils prophecy,"
    " never predict what will happen, and"
    " never blame or name any person, group"
    " or nation."
)


def word_rows(b, story, watch):
    rows = []
    for c in story["counted"]:
        val = str(c["value"])
        if watch and c["value"] == watch:
            val = f"<b>{val} ✠</b>"
        ref = ""
        if c["verse"] is not None:
            ref = R.ref_of(b.verses[c["verse"]])
        rows.append([
            escape(c["word"]),
            R.orig(c["lemma"], c["t"])
            + f'<br><span class="small">'
            f"{escape(c['xlit'])}</span>",
            f'<span class="small">{K.tag(c["num"], c["t"])}'
            f"<br>{escape(ref)}</span>",
            val,
        ])
    for w in story["missing"]:
        rows.append([escape(w), '<span class="small">'
                     "not in the King James</span>",
                     "", ""])
    return rows


def story_head(story):
    head = escape(story.get("headline", ""))
    url = escape(story.get("url", ""), quote=True)
    src = escape(story.get("source", ""))
    reg = escape(str(story.get("region", "")))
    if reg:
        src = f"{src} · {reg}"
    date = escape(story.get("date", ""))
    show(
        f'<p><a href="{url}" target="_blank">'
        f"<b>{head}</b></a><br>"
        f'<span class="small">{src} · {date}'
        "</span><br>"
        f'{escape(story.get("summary", ""))}</p>'
    )


def story_verses(b, story, watch):
    with st.expander("Verses for these words"):
        for c in story["counted"]:
            if c["verse"] is None:
                continue
            row = b.verses[c["verse"]]
            hit = M.hits_in(row[4], row[3], c["value"])
            show(R.verse(row, hit))


def show_story(b, story, watch):
    story_head(story)
    show(R.table(["Word", "Bible word", "Strong's",
                  "Value"],
                 word_rows(b, story, watch),
                 num_col=3))
    mark = ""
    if watch and story["total"] == watch:
        mark = " ✠"
    show(R.note(
        f"Key words together: {story['total']}{mark}"
    ))
    story_verses(b, story, watch)


def read_story(b, story, watch, i):
    ev, rows = SC.story_evidence(b, story, watch)
    ev["note"] = NOTE
    ev["verses"] = [{"ref": R.ref_of(r),
                     "kjv": plain(r[4])}
                    for r in rows]
    refs = {R.ref_of(r): r for r in rows}
    value = watch or story["total"]
    key = f"sign|{story.get('url')}|{watch}"
    show_reading(ev, refs, value, key,
                 place=f"sign{i}")


def numbers_of_day(b, stories):
    found = SC.numbers_of_day(stories)
    if not found:
        show(R.note("No number turned up in more"
                    " than one story today."))
        return
    for value, words, k in found:
        show(R.seal(value, f"in {k} stories: "
                    + ", ".join(words)))
        with st.expander(f"Bible words of {value}"):
            results.show_words(b, value)


def your_number(b, stories, watch):
    found = []
    for i, s in enumerate(stories):
        words, total = SC.hits(s, watch)
        if words or total:
            found.append((i, s))
    if not found:
        show(R.note(f"No story reaches {watch}"
                    " today."))
        return
    show(R.note(f"{len(found)} stor"
                + ("y reaches" if len(found) == 1
                   else "ies reach")
                + f" {watch}."))
    for i, s in found:
        show_story(b, s, watch)
        read_story(b, s, watch, i)
        show(R.ornament())


def controls():
    theme = st.selectbox("Theme", THEMES,
                         key="signs_theme")
    topic = st.text_input(
        "Or your own topic (optional)",
        placeholder="e.g. harvest, the sea, storms",
        key="signs_topic",
    ).strip()
    watch = st.number_input(
        "Your number (optional, 0 for none)",
        min_value=0, max_value=99999,
        value=int(st.session_state.get(
            "last_value", 0)),
        step=1, key="signs_watch",
    )
    if not topic and theme != THEMES[0]:
        topic = theme
    return topic, int(watch)


def today():
    """Today's date where the reader is, from
    the browser's clock on any phone, tablet
    or computer; else world time (UTC)."""
    zone = None
    try:
        zone = st.context.timezone
    except Exception:
        zone = None
    try:
        return datetime.now(ZoneInfo(zone)).date()
    except Exception:
        return datetime.now(timezone.utc).date()


def search(b, topic, api_key, day):
    """{'today': [...], 'late': [...]}"""
    model = secret("ANTHROPIC_MODEL",
                   client.DEFAULT_MODEL)
    with st.spinner(
        f"Searching the whole world's news for"
        f" today (up to {MAX_SEARCHES} searches,"
        " about two minutes)…"
    ):
        try:
            now, late = find_news(topic, api_key,
                                  day, model)
        except client.ApiError as e:
            st.error(f"The search failed: {e}")
            return None
    return {
        "today": [SC.count_story(b, s) for s in now],
        "late": [SC.count_story(b, s) for s in late],
    }


def regions(stories):
    """How far the search reached."""
    seen = sorted({str(s.get("region", "")).strip()
                   for s in stories} - {""})
    if seen:
        show(R.note(f"{len(stories)} stories from: "
                    + ", ".join(seen)))


def run():
    b = bible()
    day = today()
    show(R.seal(f"{day:%B} {day.day}",
                f"{day:%A}, {day.year}"))
    show(R.note(
        "The whole world's news of this day,"
        " read through the words of the King"
        " James Bible. Only stories published"
        " today. People are never named or"
        " counted. For reflection, not prophecy."
    ))
    topic, watch = controls()
    api_key = secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note("Signs need ANTHROPIC_API_KEY"
                    " in Streamlit Secrets."))
        return
    store = st.session_state.setdefault("signs", {})
    key = f"{day.isoformat()}|{topic.lower()}"
    if st.button("Search Today's News",
                 key="signs_go"):
        found = search(b, topic, api_key,
                       day.isoformat())
        if found is not None:
            store[key] = found
    got = store.get(key)
    if got is None:
        return
    stories = got["today"]
    if not stories and got["late"]:
        show(R.note(
            "No stories dated today were found yet"
            " (it may still be early). These are"
            " from yesterday."
        ))
        stories = got["late"]
    if not stories:
        show(R.note("No stories came back. Try again"
                    " or try another topic."))
        return
    regions(stories)

    show(R.section("Numbers of the Day"))
    numbers_of_day(b, stories)
    if watch:
        show(R.section(f"Signs of {watch}"))
        your_number(b, stories, watch)
    show(R.section("All the Signs"))
    for s in stories:
        show_story(b, s, watch)
        show(R.ornament())
    days = SC.numbers_of_day(stories)
    save_doc(signs_doc(b, stories, watch, topic, days),
             f"page|signs|{key}|{watch}")

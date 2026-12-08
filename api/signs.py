"""Signs: Claude searches the day's news and
lists each story's key words. The app does
all the counting itself (views/signs_page).

Only stories dated the chosen day are kept.
Each run uses up to MAX_SEARCHES web
searches on the API key (about one cent
each) plus the usual reply cost.
"""

from datetime import date
from datetime import timedelta

from api import client

MAX_SEARCHES = 14

REGIONS = (
    "Africa, the Middle East, Asia, Europe,"
    " Latin America, North America, and"
    " Oceania and the islands"
)

FIELDS = (
    "the earth and weather (storms, floods,"
    " fire, drought, earthquakes), the sky and"
    " space, the sea, harvest and food, water,"
    " animals and nature, health and plague,"
    " faith and holy places, peace and war,"
    " kings and nations, money and trade,"
    " science and discovery, and cities and"
    " building"
)

SYSTEM = f"""You gather the news of ONE DAY for \
a Bible word app. Use the web search tool \
many times, with different searches, to \
reach far: every region ({REGIONS}) and \
every field ({FIELDS}).

Find 24 to 32 real stories PUBLISHED ON THE \
DAY GIVEN, from reputable outlets. Skip \
anything older. No more than 3 stories from \
one country, and no more than 4 from one \
field. If a topic is given, keep to it but \
still reach across the world.

For each story list 4 to 8 KEY WORDS: plain \
English nouns and verbs a reader of the \
King James Bible would know (for example \
storm, fire, bread, king, sea, gold, war, \
peace, light, harvest, earth, star, flood, \
temple, plague, locust). One word each, no \
phrases.
NEVER list the name of a person, living or \
dead, and never a political party.

RULES: report only what the search results \
say; every story needs the real URL of a \
search result; give the date as YYYY-MM-DD; \
no opinions; do not do any counting or \
numerology yourself.

Reply with JSON only, after your searches:
{{"stories": [{{"headline": "...", \
"date": "YYYY-MM-DD", "region": "...", \
"source": "...", "url": "...", "summary": \
"one plain sentence", "key_words": ["..."]}}]}}"""


def _results(reply):
    urls = set()
    for b in reply.get("content", []):
        if b.get("type") != "web_search_tool_result":
            continue
        content = b.get("content")
        if not isinstance(content, list):
            continue
        for r in content:
            if r.get("type") == "web_search_result":
                urls.add(r.get("url", ""))
    return urls


def _last_text(reply):
    """Text after the last search."""
    parts = []
    for b in reply.get("content", []):
        kind = b.get("type")
        if kind == "web_search_tool_result":
            parts = []
        elif kind == "text":
            parts.append(b.get("text", ""))
    return "".join(parts)


def on_day(story, day):
    """True if the story is dated the day."""
    return str(story.get("date", ""))[:10] == day


def split_by_day(stories, day):
    """(stories of the day, of the day
    before)."""
    d = date.fromisoformat(day)
    before = (d - timedelta(days=1)).isoformat()
    today = [s for s in stories if on_day(s, day)]
    late = [s for s in stories if on_day(s, before)]
    return today, late


def find_news(topic, api_key, day,
              model=client.DEFAULT_MODEL):
    """Stories of the day with key words.
    A story whose URL was not in the search
    results is dropped, so nothing is made
    up. Returns (today, day_before)."""
    pretty = date.fromisoformat(day).strftime(
        "%A, %B %d, %Y")
    body = {
        "model": model,
        "max_tokens": 16000,
        "system": SYSTEM,
        "tools": [{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": MAX_SEARCHES,
        }],
        "messages": [{
            "role": "user",
            "content": f"The day: {pretty} ({day})."
            f"\nTopic: {topic or 'all the world news'}",
        }],
    }
    reply = client.post(body, api_key, timeout=480)
    known = _results(reply)
    data = client.loads(_last_text(reply))
    real = [
        s for s in data.get("stories", [])
        if isinstance(s, dict)
        and s.get("url") in known
    ]
    return split_by_day(real, day)

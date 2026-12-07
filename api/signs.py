"""Signs: Claude searches today's news and
lists each story's key words. The app does
all the counting itself (views/signs_page).

Each run uses up to MAX_SEARCHES web
searches on the API key (about one cent
each) plus the usual reply cost.
"""

from api import client

MAX_SEARCHES = 6

SYSTEM = """You gather recent news for a Bible \
word app. Use the web search tool.

Find 12 to 16 real stories from the last \
few days, from reputable outlets, spread \
across the world (no single country should \
dominate). If a topic is given, keep to it.

For each story list 3 to 6 KEY WORDS: plain \
English nouns and verbs a reader of the \
King James Bible would know (for example \
storm, fire, bread, king, sea, gold, war, \
peace, light, harvest, earth). One word \
each, no phrases.
NEVER list the name of a person, living or \
dead, and never a political party.

RULES: report only what the search results \
say; every story needs the real URL of a \
search result; no opinions; do not do any \
counting or numerology yourself.

Reply with JSON only, after your searches:
{"stories": [{"headline": "...", \
"date": "...", "source": "...", \
"url": "...", "summary": "one plain \
sentence", "key_words": ["..."]}]}"""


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


def find_news(topic, api_key,
              model=client.DEFAULT_MODEL):
    """Stories with key words. A story whose
    URL was not in the search results is
    dropped, so nothing is made up."""
    body = {
        "model": model,
        "max_tokens": 8000,
        "system": SYSTEM,
        "tools": [{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": MAX_SEARCHES,
        }],
        "messages": [{
            "role": "user",
            "content": "Topic: "
            + (topic or "main world news"),
        }],
    }
    reply = client.post(body, api_key, timeout=300)
    known = _results(reply)
    data = client.loads(_last_text(reply))
    return [
        s for s in data.get("stories", [])
        if isinstance(s, dict)
        and s.get("url") in known
    ]

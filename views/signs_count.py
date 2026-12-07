"""Counting for the Signs tab. No
Streamlit here, so tests can run it.

Each key word of a story is matched to the
Hebrew or Greek word the King James
translators rendered with it, and counted.
"""

from collections import Counter

from bible import matches as M


def count_word(b, word):
    """A dict for one English word, or None
    when the King James does not use it."""
    word = str(word).strip()
    opts = b.options(word)
    if not opts:
        return None
    t, n, _ = opts[0]
    e = b.entry(t, n)
    i = b.first.get((t, n))
    return {
        "word": word, "t": t, "num": n,
        "lemma": e[0], "xlit": e[1],
        "meaning": e[2],
        "value": b.lemma_value[(t, n)],
        "verse": i,
    }


def count_story(b, story):
    """Adds 'counted', 'missing' and 'total'
    to a story dict."""
    counted, missing = [], []
    for w in story.get("key_words", [])[:6]:
        c = count_word(b, w)
        if c:
            counted.append(c)
        else:
            missing.append(str(w))
    story["counted"] = counted
    story["missing"] = missing
    story["total"] = sum(c["value"] for c in counted)
    return story


def hits(story, watch):
    """Words of the story that reach the
    number, and whether the total does."""
    if not watch:
        return [], False
    words = [c for c in story["counted"]
             if c["value"] == watch]
    return words, story["total"] == watch


def numbers_of_day(stories, top=3):
    """Numbers that turn up in more than one
    story: [(value, [words], story count)]."""
    seen = Counter()
    words = {}
    for s in stories:
        vals = set()
        for c in s["counted"]:
            vals.add(c["value"])
            words.setdefault(c["value"], set())
            words[c["value"]].add(c["word"].lower())
        for v in vals:
            seen[v] += 1
    out = []
    for v, k in seen.most_common():
        if k < 2:
            break
        out.append((v, sorted(words[v]), k))
        if len(out) == top:
            break
    return out


def story_evidence(b, story, watch):
    """What a reading of one story may use."""
    verses = []
    for c in story["counted"]:
        if c["verse"] is not None:
            row = b.verses[c["verse"]]
            verses.append(row)
    return {
        "headline": story.get("headline", ""),
        "summary": story.get("summary", ""),
        "source": story.get("source", ""),
        "your_number": watch or None,
        "story_total": story["total"],
        "key_words": [
            {"english": c["word"],
             "bible_word": c["lemma"],
             "say": c["xlit"],
             "meaning": c["meaning"],
             "value": c["value"]}
            for c in story["counted"]
        ],
        "other_bible_words_of_total": [
            {"word": w["shown"], "meaning": w["meaning"]}
            for w in M.words(b, story["total"], 4)
        ],
    }, verses

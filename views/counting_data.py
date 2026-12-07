"""Does the searching for the Counting tab,
once per passage (cached). Returns plain
data: verse numbers in the app's list, not
the verses themselves.
"""

import streamlit as st

from bible import lookup as L
from bible import patterns as P
from bible.passage import rows_of
from views.common import bible

# Words people often look for, in each
# alphabet. Label, letters.
SCAN = {
    "OT": [
        ("YHWH, the LORD", "יהוה"),
        ("Torah, law", "תורה"),
        ("Mashiach, Messiah", "משיח"),
        ("Yeshua", "ישוע"),
        ("Emet, truth", "אמת"),
        ("Shalom, peace", "שלום"),
        ("Ahavah, love", "אהבה"),
        ("David", "דוד"),
    ],
    "NT": [
        ("Theos, God", "θεος"),
        ("Iesous, Jesus", "ιησους"),
        ("Christos, Christ", "χριστος"),
        ("Agape, love", "αγαπη"),
        ("Logos, word", "λογος"),
        ("Phos, light", "φως"),
        ("Zoe, life", "ζωη"),
    ],
}


def ids_of(b, rows):
    return [b.where[(r[0], r[1], r[2])] for r in rows]


@st.cache_data(show_spinner=False, max_entries=24)
def analyse(text):
    b = bible()
    label, rows = rows_of(b, text)
    if not rows:
        return None
    t = rows[0][3]
    letters, _ = P.stream(rows)
    st_ = P.stats(rows)
    found7, expect7 = P.sevens(st_)
    acro, acro_at = P.acrostic(rows)
    pals, pal_expect = P.mirror_numbers(rows)
    runs = P.mirror_runs(letters)
    return {
        "label": label, "t": t,
        "ids": ids_of(b, rows),
        "stats": st_,
        "facts": {k: P.facts(v) for k, v in st_.items()
                  if k in ("Words", "Letters",
                           "Number total")},
        "sevens": (found7, expect7),
        "twins": [(v, ids_of(b, rs))
                  for v, rs in P.twins(rows)[:8]],
        "twin_chance": P.twin_chance(rows),
        "edges": [(b.where[(r[0], r[1], r[2])], f, z)
                  for r, f, z in P.edges(rows)],
        "acrostic": (acro, ids_of(b, [acro_at])[0]
                     if acro_at else None),
        "repeated": P.repeated(rows),
        "mirror_words": P.mirror_words(rows)[:10],
        "mirror_runs": [
            (letters[s:s + n], n,
             round(P.run_chance(letters, n), 2))
            for s, n in runs
        ],
        "mirror_numbers": (ids_of(b, pals[:12]),
                           len(pals), pal_expect),
        "reversed": [ids_of(b, list(p))
                     for p in P.reversed_pairs(rows)[:8]],
        "mirror_ends": [ids_of(b, list(p))
                        for p in P.mirror_ends(rows)],
        "letters": len(letters),
    }


def target(text, t):
    """Letters to search for, in the
    passage's alphabet, or ''."""
    b = bible()
    word = (text or "").strip().split()
    if not word:
        return ""
    p = L.word_part(b, word[0])
    if not p:
        return ""
    for tt, n, _ in p["options"]:
        if tt == t:
            return P.norm(b.entry(tt, n)[0], t)
    if p["t"] == t and p["spelling"]:
        return P.norm(p["spelling"], t)
    return ""


@st.cache_data(show_spinner=False, max_entries=48)
def hidden(text, word, max_skip):
    """ELS search: (hits, expected)."""
    b = bible()
    _, rows = rows_of(b, text)
    letters, where = P.stream(rows)
    hits = P.els(letters, word, max_skip)
    expect = P.els_chance(letters, word, max_skip)
    ids = ids_of(b, rows)
    first = [
        (start, skip, ids[where[start]])
        for start, skip in hits[:12]
    ]
    return len(hits), round(expect, 1), first


@st.cache_data(show_spinner=False, max_entries=24)
def grid(text, start, skip, size, width=None):
    """Rows of letters around a hit, so the
    word stands in a column."""
    b = bible()
    _, rows = rows_of(b, text)
    letters, _ = P.stream(rows)
    w = width or abs(skip)
    path = set(P.letters_at(letters, start, skip, size))
    lo = min(path)
    top = lo - (lo % w) - 2 * w
    out = []
    for r in range(top, max(path) + 3 * w, w):
        if r < 0 or r >= len(letters):
            continue
        line = [(letters[i], i in path)
                for i in range(r, min(r + w, len(letters)))]
        out.append(line)
    return out

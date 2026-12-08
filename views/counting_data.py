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
        "ts": sorted({r[3] for r in rows},
                     reverse=True),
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


def rows_t(text, t):
    """The passage's verses in one alphabet
    (a Whole Bible search reads the Hebrew
    and the Greek apart)."""
    b = bible()
    _, rows = rows_of(b, text)
    return b, [r for r in rows if r[3] == t]


def skip_for(letters, wanted):
    """Big passages get a smaller top skip so
    the search stays quick."""
    if letters > 300_000:
        return min(wanted, 300)
    if letters > 100_000:
        return min(wanted, 1000)
    return wanted


@st.cache_data(show_spinner=False, max_entries=24)
def scan_all(text, t, max_skip):
    """The common words, all in one pass.
    [(name, word, found, chance)]"""
    b, rows = rows_t(text, t)
    letters, _ = P.stream(rows)
    words = [(n, P.norm(w, t)) for n, w in SCAN[t]]
    hits = P.els_many(letters, [w for _, w in words],
                      max_skip)
    return [
        (n, w, len(hits[w]),
         round(P.els_chance(letters, w, max_skip), 1))
        for n, w in words
    ]


@st.cache_data(show_spinner=False, max_entries=48)
def hidden(text, t, word, max_skip):
    """One word: (found, chance, first hits
    as (start, skip, verse id))."""
    b, rows = rows_t(text, t)
    letters, where = P.stream(rows)
    hits = P.els(letters, word, max_skip)
    hits.sort(key=lambda h: abs(h[1]))
    expect = P.els_chance(letters, word, max_skip)
    ids = ids_of(b, rows)
    first = [(s_, k, ids[where[s_]])
             for s_, k in hits[:12]]
    return len(hits), round(expect, 1), first


@st.cache_data(show_spinner=False, max_entries=24)
def pair_search(text, t, w1, w2, max_skip, window):
    """Two words hidden close together:
    (close pairs, chance, closest few as
    (gap, hit1, hit2, verse id))."""
    b, rows = rows_t(text, t)
    letters, where = P.stream(rows)
    h = P.els_many(letters, [w1, w2], max_skip)
    h1, h2 = h[w1], h[w2]
    found = P.pairs(h1, len(w1), h2, len(w2), window)
    avg = [
        sum(abs(k) for _, k in hs) / max(len(hs), 1)
        * (len(w) - 1)
        for hs, w in ((h1, w1), (h2, w2))
    ]
    expect = P.pair_chance(
        len(h1), len(w1), len(h2), len(w2), window,
        len(letters), avg[0], avg[1])
    ids = ids_of(b, rows)
    top = [(g, x, y, ids[where[x[0]]])
           for g, x, y in found[:6]]
    return len(found), round(expect, 1), top


@st.cache_data(show_spinner=False, max_entries=24)
def grid(text, t, paths, width):
    """Rows of letters around one or two
    hits, laid out `width` letters to a row,
    so a word with that skip stands in a
    column. paths: ((start, skip, size),)"""
    _, rows = rows_t(text, t)
    letters, _ = P.stream(rows)
    marks = {}
    for n, (start, skip, size) in enumerate(paths):
        for i in P.letters_at(letters, start, skip,
                              size):
            marks[i] = n + 1
    lo, hi = min(marks), max(marks)
    top = lo - (lo % width) - 2 * width
    out = []
    for r in range(top, hi + 3 * width, width):
        if r < 0 or r >= len(letters):
            continue
        out.append([
            (letters[i], marks.get(i, 0))
            for i in range(r, min(r + width,
                                  len(letters)))
        ])
        if len(out) > 40:
            break
    return out

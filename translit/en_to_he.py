"""English -> Hebrew phonetic engine.

Rule-based and fully traceable. Each
English chunk keeps the Hebrew it made,
so the UI can show and edit every step.
"""

import re

from translit.sofit import apply_sofit
from translit.sofit import clean_hebrew
from translit.sofit import is_hebrew
from translit import en_to_he_rules as R
from translit import standard_rules

VOWELS = "aeiou"


def _prep(word):
    """Lowercase and drop silent letters."""
    w = word.lower()
    for pattern, repl in R.SILENT:
        w = re.sub(pattern, repl, w)
    return w


def _match(w, i, style):
    """Find the chunk starting at i.

    Returns (text, kind). kind is
    "c" consonant, "v" vowel, "x" other.
    """
    table = R.STYLE[style]
    for size in (3, 2):
        piece = w[i:i + size]
        if len(piece) < size:
            continue
        if piece in R.CLUSTERS:
            return piece, "c"
        if piece in table:
            return piece, "c"
        if piece in R.VOWEL_PAIRS:
            at_end = i + size == len(w)
            end_only = piece in R.END_ONLY_PAIRS
            after = w[i + size:i + size + 1]
            y_cons = piece in R.Y_PAIRS and after in VOWELS + "y"
            if y_cons and after:
                continue
            if at_end or not end_only:
                return piece, "v"
    ch = w[i]
    if ch in VOWELS:
        return ch, "v"
    if ch in R.SINGLE or ch in table:
        return ch, "c"
    if ch == "c":
        return ch, "c"
    return ch, "x"


def _chunks(w, style):
    out = []
    i = 0
    while i < len(w):
        piece, kind = _match(w, i, style)
        out.append((piece, kind))
        i += len(piece)
    return out


def _consonant(src, nxt, style):
    table = R.STYLE[style]
    if src in R.CLUSTERS:
        return R.CLUSTERS[src]
    if src in table:
        return table[src]
    if src == "c":
        if nxt[:1] in R.SOFT_C:
            return R.SINGLE["s"]
        return R.SINGLE["k"]
    return R.SINGLE.get(src, "")


def _vowel(src, k, n, prev_v):
    mater = R.MEDIAL.get(src, "")
    if k == 0:
        return R.INITIAL_CARRIER + mater
    if k == n - 1:
        if src == "e" and prev_v:
            return R.FINAL_E_AFTER_VOWEL
        return R.FINAL.get(src, mater)
    if prev_v:
        return R.HIATUS_CARRIER + mater
    return mater


def word_segments(word, style="hebraic"):
    """One English word -> list of
    (english_chunk, hebrew_chunk).
    Sofit is NOT applied here.
    """
    w = _prep(word)
    chunks = _chunks(w, style)
    n = len(chunks)
    out = []
    prev_v = False
    for k, (src, kind) in enumerate(chunks):
        nxt = ""
        if k + 1 < n:
            nxt = chunks[k + 1][0]
        if kind == "v":
            heb = _vowel(src, k, n, prev_v)
        elif kind == "c":
            heb = _consonant(src, nxt, style)
        else:
            heb = ""
        out.append((src, heb))
        prev_v = kind == "v"
    return standard_rules.apply(out, style)


def transliterate(text, style="hebraic"):
    """English text -> Hebrew spelling.

    Returns (hebrew, segments).
    segments is a list per word.
    """
    if style not in R.STYLE:
        raise ValueError("unknown style")
    words = re.findall(r"[A-Za-z]+", text)
    all_segs = []
    heb_words = []
    for word in words:
        segs = word_segments(word, style)
        all_segs.append(segs)
        heb = "".join(h for _, h in segs)
        if heb:
            heb_words.append(heb)
    hebrew = apply_sofit(" ".join(heb_words))
    return hebrew, all_segs


def prepare_hebrew(text, style="hebraic"):
    """Main entry point for any input.

    Hebrew input is cleaned and kept.
    English input is transliterated.
    """
    if is_hebrew(text):
        return clean_hebrew(text), []
    return transliterate(text, style)

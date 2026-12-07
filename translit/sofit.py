"""Hebrew text cleanup and sofit handling."""

import re

from translit.hebrew_letters import BASE_TO_FINAL
from translit.hebrew_letters import FINAL_TO_BASE
from translit.hebrew_letters import HEBREW_CHARS

# Vowel points and cantillation marks
# (U+0591 to U+05C7, except maqaf)
NIQQUD = re.compile(
    "[\\u0591-\\u05BD\\u05BF-\\u05C7]"
)

# Maqaf joins words: treat it as a space
MAQAF = "־"

# Hebrew words. Letters U+05D0-U+05EA.
# Geresh (U+05F3 or ') stays inside the
# word, as in צ׳ for the "ch" sound.
WORD = re.compile(
    "[\\u05D0-\\u05EA\\u05F3']+"
)


def strip_niqqud(text):
    """Remove vowel points and accents."""
    text = text.replace(MAQAF, " ")
    return NIQQUD.sub("", text)


def is_hebrew(text):
    """True if text has any Hebrew letter."""
    return any(c in HEBREW_CHARS for c in text)


def to_base(text):
    """Turn every final form into its base."""
    out = []
    for c in text:
        out.append(FINAL_TO_BASE.get(c, c))
    return "".join(out)


def _fix_word(match):
    word = to_base(match.group(0))
    spots = []
    for i, c in enumerate(word):
        if c in HEBREW_CHARS:
            spots.append(i)
    # A single letter is often an
    # abbreviation or numeral: leave it.
    if len(spots) < 2:
        return word
    i = spots[-1]
    last = BASE_TO_FINAL.get(word[i], word[i])
    return word[:i] + last + word[i + 1:]


def apply_sofit(text):
    """Use final forms at word ends only.

    Also fixes a final form typed
    by mistake in the middle of a word.
    """
    return WORD.sub(_fix_word, text)


def clean_hebrew(text):
    """Strip points, fix finals, tidy spaces."""
    text = strip_niqqud(text)
    text = apply_sofit(text)
    return " ".join(text.split())


def letters_only(text):
    """List of Hebrew letters, in order."""
    return [c for c in text if c in HEBREW_CHARS]

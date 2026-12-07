"""Small helpers for verse tokens."""

from ciphers import greek
from ciphers import hebrew


def is_word(t):
    return isinstance(t, list)


def letters(word, t):
    """Bare letters used for counting."""
    if t == "OT":
        return hebrew.letters(word)
    return greek.letters(word)


def word_value(word, t):
    if t == "OT":
        return hebrew.value(word)
    return greek.value(word)


def token_value(tok, t):
    if not is_word(tok):
        return 0
    return sum(word_value(w, t) for w in tok[3])


def verse_total(tokens, t):
    return sum(token_value(k, t) for k in tokens)


def prefix(t):
    """Strong's letter: H or G."""
    return "H" if t == "OT" else "G"


def tag(num, t):
    return f"{prefix(t)}{num}"


def lang(t):
    return "Hebrew" if t == "OT" else "Greek"

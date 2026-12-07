"""Hebrew letters as numbers (Mispar
Hechrachi, the standard method).

Final forms count the same as the plain
letter. Vowel points and accents are
removed before counting.
"""

import unicodedata

VALUES = {
    "א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5,
    "ו": 6, "ז": 7, "ח": 8, "ט": 9, "י": 10,
    "כ": 20, "ל": 30, "מ": 40, "נ": 50,
    "ס": 60, "ע": 70, "פ": 80, "צ": 90,
    "ק": 100, "ר": 200, "ש": 300, "ת": 400,
}

FINALS = {
    "ך": "כ", "ם": "מ", "ן": "נ",
    "ף": "פ", "ץ": "צ",
}

NAMES = {
    "א": "Alef", "ב": "Bet", "ג": "Gimel",
    "ד": "Dalet", "ה": "He", "ו": "Vav",
    "ז": "Zayin", "ח": "Het", "ט": "Tet",
    "י": "Yod", "כ": "Kaf", "ל": "Lamed",
    "מ": "Mem", "נ": "Nun", "ס": "Samekh",
    "ע": "Ayin", "פ": "Pe", "צ": "Tsadi",
    "ק": "Qof", "ר": "Resh", "ש": "Shin",
    "ת": "Tav",
}


def base(c):
    """Final form -> plain letter."""
    return FINALS.get(c, c)


def letters(text):
    """Only the Hebrew letters, points and
    accents removed, finals kept."""
    out = []
    for c in unicodedata.normalize("NFD", text or ""):
        if base(c) in VALUES:
            out.append(c)
    return "".join(out)


def value(text):
    """Standard total of a Hebrew text."""
    return sum(
        VALUES[base(c)] for c in letters(text)
    )


def is_hebrew(text):
    return bool(letters(text))

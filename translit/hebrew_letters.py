"""Hebrew alphabet tables.

Single source of truth for letter values.
Every cipher reads from these tables.
"""

# (letter, name, standard value)
# Listed in alphabet order, Aleph to Tav.
LETTERS = [
    ("א", "Aleph", 1),
    ("ב", "Bet", 2),
    ("ג", "Gimel", 3),
    ("ד", "Dalet", 4),
    ("ה", "He", 5),
    ("ו", "Vav", 6),
    ("ז", "Zayin", 7),
    ("ח", "Het", 8),
    ("ט", "Tet", 9),
    ("י", "Yod", 10),
    ("כ", "Kaf", 20),
    ("ל", "Lamed", 30),
    ("מ", "Mem", 40),
    ("נ", "Nun", 50),
    ("ס", "Samekh", 60),
    ("ע", "Ayin", 70),
    ("פ", "Pe", 80),
    ("צ", "Tsadi", 90),
    ("ק", "Qof", 100),
    ("ר", "Resh", 200),
    ("ש", "Shin", 300),
    ("ת", "Tav", 400),
]

ALEPH_BET = [row[0] for row in LETTERS]

NAMES = {row[0]: row[1] for row in LETTERS}

# Mispar Hechrachi: absolute value 1-400
STANDARD = {row[0]: row[2] for row in LETTERS}

# Mispar Siduri: ordinal place 1-22
ORDINAL = {}
for i, letter in enumerate(ALEPH_BET):
    ORDINAL[letter] = i + 1

# Mispar Katan: first digit of standard
# e.g. Yod 10 -> 1, Tav 400 -> 4
KATAN = {}
for letter, value in STANDARD.items():
    KATAN[letter] = int(str(value)[0])

# Final (sofit) form -> base letter
FINAL_TO_BASE = {
    "ך": "כ",
    "ם": "מ",
    "ן": "נ",
    "ף": "פ",
    "ץ": "צ",
}

BASE_TO_FINAL = {}
for final, base in FINAL_TO_BASE.items():
    BASE_TO_FINAL[base] = final

FINAL_NAMES = {
    "ך": "Kaf Sofit",
    "ם": "Mem Sofit",
    "ן": "Nun Sofit",
    "ף": "Pe Sofit",
    "ץ": "Tsadi Sofit",
}

# Mispar Gadol: finals valued 500-900
FINAL_GADOL = {
    "ך": 500,
    "ם": 600,
    "ן": 700,
    "ף": 800,
    "ץ": 900,
}

HEBREW_CHARS = set(ALEPH_BET) | set(FINAL_TO_BASE)


def letter_name(ch):
    """Name for any letter, final forms too."""
    if ch in FINAL_NAMES:
        return FINAL_NAMES[ch]
    return NAMES.get(ch, "?")

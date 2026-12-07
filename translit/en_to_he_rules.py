"""Rule tables: English sounds -> Hebrew.

Edit these tables to change spelling
habits. The engine reads them.
"""

# Silent-letter and cleanup rules.
# Run in order on each lowercase word.
SILENT = [
    (r"^kn", "n"),     # knight
    (r"^gn", "n"),     # gnome
    (r"^wr", "r"),     # write
    (r"^ps", "s"),     # psalm
    (r"^pn", "n"),     # pneuma
    (r"^wh", "w"),     # white
    (r"mb$", "m"),     # lamb
    (r"igh", "i"),     # night
    (r"(?<=[aeiou])gh(?![aeiouy])", ""),
    (r"([bdfgklmnprstvz])\1", r"\1"),
    (r"cc(?=[aou])", "c"),  # Rebecca
    (r"[ae]h$", "a"),  # Sarah, Leah
    (r"oh$", "o"),
    (r"(?<=[aeiou])h(?=[^aeiouy])", ""),
]

# Consonant clusters, same in every style
CLUSTERS = {
    "tch": "צ׳",
    "sch": "ש",
    "sh": "ש",
    "th": "ת",
    "ph": "פ",
    "kh": "ח",
    "ts": "צ",
    "tz": "צ",
    "zh": "ז׳",
    "ck": "ק",
    "qu": "קו",
    "gh": "ג",
}

# Sounds that depend on the style.
# hebraic: names from Hebrew (Rachel)
# modern: Israeli spelling of
#         foreign names (Charles)
STYLE = {
    "hebraic": {
        "ch": "ח",
        "j": "י",
        "t": "ת",
    },
    "modern": {
        "ch": "צ׳",
        "j": "ג׳",
        "t": "ט",
    },
}

# Single consonants
SINGLE = {
    "b": "ב",
    "d": "ד",
    "f": "פ",
    "g": "ג",
    "h": "ה",
    "k": "ק",
    "l": "ל",
    "m": "מ",
    "n": "נ",
    "p": "פ",
    "q": "ק",
    "r": "ר",
    "s": "ס",
    "v": "ו",
    "w": "ו",
    "x": "קס",
    "y": "י",
    "z": "ז",
}

# c is soft (ס) before these letters
SOFT_C = "eiy"

# Vowel pairs that make one sound
VOWEL_PAIRS = {
    "ee": "י",
    "ea": "י",
    "ie": "י",
    "ei": "י",
    "ey": "י",
    "ay": "י",
    "ai": "י",
    "oo": "ו",
    "ou": "ו",
    "ow": "ו",
    "oa": "ו",
    "au": "ו",
    "aw": "ו",
    "oe": "ו",   # Joe
    "ae": "י",   # Rae (end of word only)
}

# Pairs only joined at the end of a word
# (Marie yes, Daniel no)
END_ONLY_PAIRS = {"ie", "ae"}

# Pairs ending in y are vowels only when no
# vowel follows (Ray yes, Maya no)
Y_PAIRS = {"ay", "ey", "oy"}

# Inside a word: matres lectionis.
# a and e are left unwritten.
MEDIAL = {
    "a": "",
    "e": "",
    "i": "י",
    "o": "ו",
    "u": "ו",
}
MEDIAL.update(VOWEL_PAIRS)

# At the end of a word
FINAL = {
    "a": "ה",   # Sarah, Hannah
    "e": "",    # silent e (Grace)
    "i": "י",
    "o": "ו",
    "u": "ו",
    "ea": "אה",  # Leah
}

# Silent final e after a vowel is
# sounded instead (Rae, Zoe)
FINAL_E_AFTER_VOWEL = "י"

# A word starting with a vowel
# begins with Aleph
INITIAL_CARRIER = "א"

# Two vowels in a row: Aleph
# marks the break (Daniel, Raphael)
HIATUS_CARRIER = "א"

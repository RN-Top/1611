"""The 66 books of the King James Bible.

Each row: name, OSIS code, short forms.
The OSIS code names the Hebrew source
file (Open Scriptures) for the Old
Testament.
"""

BOOKS = [
    ("Genesis", "Gen", "gen ge gn"),
    ("Exodus", "Exod", "exo ex exod"),
    ("Leviticus", "Lev", "lev le lv"),
    ("Numbers", "Num", "num nu nm"),
    ("Deuteronomy", "Deut", "deut deu dt"),
    ("Joshua", "Josh", "josh jos"),
    ("Judges", "Judg", "judg jdg jg"),
    ("Ruth", "Ruth", "ru rth"),
    ("1 Samuel", "1Sam", "1sam 1sa 1sm"),
    ("2 Samuel", "2Sam", "2sam 2sa 2sm"),
    ("1 Kings", "1Kgs", "1kgs 1ki 1kings"),
    ("2 Kings", "2Kgs", "2kgs 2ki 2kings"),
    ("1 Chronicles", "1Chr", "1chr 1ch 1chron"),
    ("2 Chronicles", "2Chr", "2chr 2ch 2chron"),
    ("Ezra", "Ezra", "ezr"),
    ("Nehemiah", "Neh", "neh ne"),
    ("Esther", "Esth", "esth est es"),
    ("Job", "Job", "jb"),
    ("Psalms", "Ps", "ps psa psalm pss"),
    ("Proverbs", "Prov", "prov pro pr prv"),
    ("Ecclesiastes", "Eccl", "eccl ecc ec qoh"),
    ("Song of Solomon", "Song",
     "song sos songofsongs canticles"),
    ("Isaiah", "Isa", "isa is"),
    ("Jeremiah", "Jer", "jer je jr"),
    ("Lamentations", "Lam", "lam la"),
    ("Ezekiel", "Ezek", "ezek eze ezk"),
    ("Daniel", "Dan", "dan da dn"),
    ("Hosea", "Hos", "hos ho"),
    ("Joel", "Joel", "jl"),
    ("Amos", "Amos", "am"),
    ("Obadiah", "Obad", "obad ob"),
    ("Jonah", "Jonah", "jon jnh"),
    ("Micah", "Mic", "mic mi"),
    ("Nahum", "Nah", "nah na"),
    ("Habakkuk", "Hab", "hab hb"),
    ("Zephaniah", "Zeph", "zeph zep zp"),
    ("Haggai", "Hag", "hag hg"),
    ("Zechariah", "Zech", "zech zec zc"),
    ("Malachi", "Mal", "mal ml"),
    ("Matthew", "Matt", "matt mat mt"),
    ("Mark", "Mark", "mrk mk mr"),
    ("Luke", "Luke", "luk lk"),
    ("John", "John", "jhn jn"),
    ("Acts", "Acts", "act ac"),
    ("Romans", "Rom", "rom ro rm"),
    ("1 Corinthians", "1Cor", "1cor 1co"),
    ("2 Corinthians", "2Cor", "2cor 2co"),
    ("Galatians", "Gal", "gal ga"),
    ("Ephesians", "Eph", "eph ephes"),
    ("Philippians", "Phil", "phil php pp"),
    ("Colossians", "Col", "col co"),
    ("1 Thessalonians", "1Thess",
     "1thess 1th 1thes"),
    ("2 Thessalonians", "2Thess",
     "2thess 2th 2thes"),
    ("1 Timothy", "1Tim", "1tim 1ti 1tm"),
    ("2 Timothy", "2Tim", "2tim 2ti 2tm"),
    ("Titus", "Titus", "tit ti"),
    ("Philemon", "Phlm", "phlm phm philem"),
    ("Hebrews", "Heb", "heb he"),
    ("James", "Jas", "jas jm jam"),
    ("1 Peter", "1Pet", "1pet 1pe 1pt"),
    ("2 Peter", "2Pet", "2pet 2pe 2pt"),
    ("1 John", "1John", "1john 1jn 1jo"),
    ("2 John", "2John", "2john 2jn 2jo"),
    ("3 John", "3John", "3john 3jn 3jo"),
    ("Jude", "Jude", "jud jd"),
    ("Revelation", "Rev",
     "rev re rv revelations apocalypse"),
]

NAMES = [b[0] for b in BOOKS]
OT_COUNT = 39


def testament(book):
    """'OT' or 'NT' for a book name."""
    i = NAMES.index(book)
    return "OT" if i < OT_COUNT else "NT"


def _key(text):
    return "".join(
        c for c in text.lower() if c.isalnum()
    )


def _lookup():
    table = {}
    for name, osis, short in BOOKS:
        keys = [name, osis] + short.split()
        for k in keys:
            table[_key(k)] = name
    roman = {"1": "i", "2": "ii", "3": "iii"}
    for name in NAMES:
        num = name[0]
        if num in roman:
            rest = name[2:]
            table[_key(roman[num] + rest)] = name
            table[_key("first" * (num == "1")
                       + "second" * (num == "2")
                       + "third" * (num == "3")
                       + rest)] = name
    return table


LOOKUP = _lookup()


def find_book(text):
    """Book name for a typed name or short
    form, or None.
    """
    return LOOKUP.get(_key(text))

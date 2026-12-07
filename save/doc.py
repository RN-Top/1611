"""One reading, gathered for saving as a
picture or a text file."""

from datetime import date

from views.evidence import plain

HEADS = [
    ("literal", "The Letter"),
    ("allegorical", "The Figure"),
    ("moral", "The Walk"),
    ("anagogical", "The Hope"),
]


def _today():
    d = date.today()
    return f"{d:%B} {d.day}, {d.year}"


def who(ev):
    """What the reading was for."""
    return (ev.get("typed")
            or ev.get("headline")
            or "Your Reading")


def make_doc(r, ev, row, value):
    """r: the reading; ev: its evidence;
    row: the key verse (or None)."""
    doc = {
        "title": r.get("title") or "Your Reading",
        "for": who(ev),
        "question": ev.get("question") or "",
        "number": value,
        "date": _today(),
        "opening": r.get("opening", ""),
        "verse_ref": "",
        "verse_text": "",
        "key_word": r.get("key_word", ""),
        "sections": [],
        "counsel": r.get("counsel", ""),
        "caution": r.get("caution", ""),
    }
    if row:
        doc["verse_ref"] = f"{row[0]} {row[1]}:{row[2]}"
        doc["verse_text"] = plain(row[4])
    for key, head in HEADS:
        if r.get(key):
            doc["sections"].append((head, r[key]))
    return doc

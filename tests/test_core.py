"""Core checks. Run from the repo root:

    python -m tests.test_core
"""

from bible import lookup as L
from bible import matches as M
from bible import refs
from bible.index import Bible
from ciphers import english
from ciphers import greek
from ciphers import hebrew
from data.beast import CLAIMS
from data.books import NAMES
from data.books import find_book
from styles import render as R
from views.evidence import plain

B = Bible()


def test_letters():
    assert len(hebrew.VALUES) == 22
    assert sum(hebrew.VALUES.values()) == 1495
    assert hebrew.value("דָּוִד") == 14
    assert hebrew.value("מלך") == 90
    assert greek.value("Ἰησοῦς") == 888
    assert greek.value("χξϛ") == 666
    assert english.value("Abc") == 6


def test_books():
    assert len(NAMES) == 66
    assert find_book("1 Jn") == "1 John"
    assert find_book("Rev") == "Revelation"
    assert find_book("II Kings") == "2 Kings"
    assert refs.parse("Ps 23:1-3") == (
        "Psalms", 23, 1, 3)
    assert refs.parse("hello") is None


def test_whole_bible():
    assert len(B.verses) == 31102
    ot = [v for v in B.verses if v[3] == "OT"]
    assert len(ot) == 23145


def test_famous_totals():
    # Genesis 1:1 in Hebrew: 2701
    assert B.verse("Genesis", 1, 1)[5] == 2701
    rev = B.verse("Revelation", 13, 18)
    assert 5516 in [n for t in rev[4]
                    if isinstance(t, list)
                    for n in t[2]]


def test_text_is_kjv():
    row = B.verse("John", 3, 16)
    assert plain(row[4]) == (
        "For God so loved the world, that he"
        " gave his only begotten Son, that"
        " whosoever believeth in him should"
        " not perish, but have everlasting"
        " life."
    )
    row = B.verse("Genesis", 1, 1)
    assert plain(row[4]) == (
        "In the beginning God created the"
        " heaven and the earth."
    )


def test_lookup():
    assert L.resolve(B, "David")["value"] == 14
    assert L.resolve(B, "Jesus")["value"] == 888
    assert L.resolve(B, "Eliezer")["value"] == 318
    assert L.resolve(B, "Genesis 1:1")["value"] == 2701
    assert L.resolve(B, "153")["value"] == 153
    assert L.resolve(B, "אליעזר")["value"] == 318
    r = L.resolve(B, "Taylor")
    assert r["parts"][0]["how"].startswith("spelled")


def test_matches():
    found = M.words(B, 14)
    assert any(w["tag"] == "H1732" for w in found)
    assert B.verse("Genesis", 1, 1) in M.verses(B, 2701)


def test_claims():
    totals = []
    for _, alpha, spell, _ in CLAIMS:
        mod = hebrew if alpha == "Hebrew" else greek
        totals.append(mod.value(spell))
    assert totals == [666, 616, 666, 666, 666]


def test_render():
    row = B.verse("Psalms", 23, 1)
    html = R.verse(row)
    assert 'class="lord"' in html
    assert "sefaria.org/Psalms.23.1" in html
    assert R.sefaria_url(
        B.verse("1 Samuel", 1, 1)
    ).endswith("I_Samuel.1.1")


def test_saving():
    from save.picture import to_png
    from save.text import file_name
    from save.text import to_text
    doc = {
        "title": "Light", "for": "Erin & Rae!",
        "question": "", "number": 14,
        "date": "December 7, 2026",
        "opening": "Words.", "verse_ref": "Ruth 4:17",
        "verse_text": "And the women her"
        " neighbours gave it a name",
        "key_word": "דָּוִד (David), beloved.",
        "sections": [("The Letter", "Text.")],
        "counsel": "Go gently.", "caution": "",
    }
    for look in ("page", "matrix"):
        assert to_png(doc, look)[:4] == b"\x89PNG"
    assert "For: Erin & Rae!" in to_text(doc)
    assert file_name(doc, "png") == (
        "1611 reading - Erin Rae.png")


def test_signs_day():
    from api.signs import split_by_day
    stories = [{"date": "2026-12-08"},
               {"date": "2026-12-07T23:00"},
               {"date": "2026-12-01"}, {}]
    now, late = split_by_day(stories, "2026-12-08")
    assert len(now) == 1 and len(late) == 1


def main():
    tests = [v for k, v in globals().items()
             if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(len(tests), "tests passed")


if __name__ == "__main__":
    main()

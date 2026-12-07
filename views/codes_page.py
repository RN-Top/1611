"""The Scripture Codes tab.

Cards for number and letter patterns found
in, or read into, the Bible. Each verse is
the King James text from the data, and
every total is counted live.
"""

from html import escape

import streamlit as st

from bible import tokens as K
from bible.matches import hits_in
from ciphers import hebrew
from data import codes as C
from styles import render as R
from views.common import bible
from views.common import show
from views.evidence import plain
from views.save_bar import save_doc
from save.sheets import notes_doc

ALEF_BET = "אבגדהוזחטיכלמנסעפצקרשת"
ATBASH = dict(zip(ALEF_BET, ALEF_BET[::-1]))

# Plain lines of each card, for saving.
NOTES = []


def rec(line):
    if NOTES:
        NOTES[-1][1].append(line)


def head(title, ref, tag):
    NOTES.append((f"{title} ({tag})", []))
    show(
        f'<div class="card-title">{escape(title)}</div>'
        f'<span class="tag">{escape(tag)}</span>'
    )


def verse(b, book, c, v, value=None):
    row = b.verse(book, c, v)
    if row is None:
        return None
    hits = ()
    if value is not None:
        hits = hits_in(row[4], row[3], value)
    show(R.verse(row, hits))
    rec(f"{R.ref_of(row)}: {plain(row[4])}")
    return row


def math(word, t):
    """The letters of one word and their
    sum, written out."""
    mod = K.word_value
    pairs = []
    for ch in K.letters(word, t):
        pairs.append((ch, mod(ch, t)))
    show(f'<p class="sum">{R.orig(word, t)}</p>')
    show(R.sum_line(pairs))
    total = sum(v for _, v in pairs)
    nums = " + ".join(str(v) for _, v in pairs)
    rec(f"{word} = {nums} = {total}")
    return total


def words_of(row, num):
    """The Hebrew or Greek words in a verse
    that carry a Strong's number."""
    out = []
    for tok in row[4]:
        if K.is_word(tok) and num in tok[2]:
            out.extend(tok[3])
    return out


def meaning(paras):
    show("".join(
        f"<p>{escape(p)}</p>" for p in paras
    ))
    for p in paras:
        rec(p)


def genesis(b):
    head("In the Beginning", "Genesis 1:1",
         C.MODERN)
    row = verse(b, "Genesis", 1, 1)
    show(R.interlinear(row))
    total = row[5]
    show(f'<p class="sum">{total} = 37 × '
         f"{total // 37}</p>")
    rec(f"Hebrew total: {total} = 37 × {total // 37}")
    meaning(C.GENESIS)


def eliezer(b):
    head("Abraham's 318", "Genesis 14:14; 15:2",
         C.RABBIS)
    verse(b, "Genesis", 14, 14)
    verse(b, "Genesis", 15, 2, 318)
    math(b.entry("OT", 461)[0], "OT")
    meaning(C.ELIEZER)


def david(b):
    head("Three Times Fourteen", "Matthew 1:17",
         C.SCHOLARS)
    verse(b, "Matthew", 1, 17)
    math(b.entry("OT", 1732)[0], "OT")
    meaning(C.DAVID)


def sheshach(b):
    head("The Turned Alphabet", "Jeremiah 25:26",
         C.IN_TEXT)
    row = verse(b, "Jeremiah", 25, 26)
    word = hebrew.letters(words_of(row, 8347)[0])
    turned = "".join(
        ATBASH[hebrew.base(c)] for c in word
    )
    babel = b.entry("OT", 894)[0]
    show(
        f'<p class="sum">{R.orig(word, "OT")} →'
        f' {R.orig(turned, "OT")}'
        f' ({R.orig(babel, "OT")}, Babel)</p>'
    )
    rec(f"Atbash: {word} → {turned} ({babel}, Babel)")
    verse(b, "Jeremiah", 51, 41)
    meaning(C.SHESHACH)


def shiloh(b):
    head("Until Shiloh Come", "Genesis 49:10",
         C.RABBIS)
    row = verse(b, "Genesis", 49, 10)
    two = words_of(row, 7886) + words_of(row, 935)
    total = sum(hebrew.value(w) for w in two)
    show('<p class="sum">'
         + " + ".join(R.orig(w, "OT") for w in two)
         + f" = <b>{total}</b></p>")
    rec(" + ".join(two) + f" = {total}")
    math(b.entry("OT", 4899)[0], "OT")
    meaning(C.SHILOH)


def jesus(b):
    head("The Name Above Every Name",
         "Matthew 1:21", C.FATHERS)
    verse(b, "Matthew", 1, 21)
    math(b.entry("NT", 2424)[0], "NT")
    meaning(C.JESUS)


def fish(b):
    head("One Hundred Fifty and Three",
         "John 21:11", C.FATHERS)
    verse(b, "John", 21, 11)
    steps = list(range(1, 18))
    show(
        '<p class="sum">'
        + " + ".join(str(n) for n in steps)
        + f" = <b>{sum(steps)}</b></p>"
    )
    rec(f"1 + 2 + … + 17 = {sum(steps)}")
    meaning(C.FISH)


def run():
    b = bible()
    NOTES.clear()
    show(R.note(
        "Each card says where the idea comes"
        " from: the Bible itself, the rabbis,"
        " the early Christians, or modern"
        " readers."
    ))
    for card in (genesis, eliezer, david,
                 sheshach, shiloh, jesus, fish):
        with st.container(border=True):
            card(b)
    save_doc(notes_doc("Scripture Codes", NOTES),
             "page|codes")
    show(R.ornament())

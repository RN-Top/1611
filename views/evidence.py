"""Gathers what the reading may use. Only
things the app found and counted go in.
"""

from bible import matches as M
from bible import tokens as K
from styles import render as R


def plain(tokens):
    """The King James words of a verse,
    exactly, as plain text."""
    out = []
    for t in tokens:
        if not K.is_word(t):
            out.append(t.replace("¶", ""))
        elif t[1] != "h":
            out.append(t[0])
    return " ".join("".join(out).split())


def _verse(row):
    return {"ref": R.ref_of(row),
            "kjv": plain(row[4])}


def gather(bible, res, question=""):
    """Returns (evidence, verse_refs)."""
    value = res["value"]
    ev = {
        "typed": res["text"],
        "question": question or None,
        "number": value,
        "how_counted": [],
        "words_with_this_number": [],
        "verses": [],
    }
    for p in res["parts"]:
        ev["how_counted"].append({
            "word": p["word"], "how": p["how"],
            "spelling": p["spelling"],
            "value": p["value"],
            "strongs": K.tag(p["num"], p["t"])
            if p["num"] else None,
        })
    refs = {}
    for row in res["verses"]:
        refs[R.ref_of(row)] = row
        ev["verses"].append(_verse(row))
    for w in M.words(bible, value, limit=6):
        ev["words_with_this_number"].append({
            "word": w["shown"], "say": w["xlit"],
            "strongs": w["tag"],
            "meaning": w["meaning"],
            "kjv_renders_it": w["english"],
            "verses": w["count"],
        })
        for i in w["refs"][:1]:
            row = bible.verses[i]
            refs[R.ref_of(row)] = row
            ev["verses"].append(_verse(row))
    for row in M.verses(bible, value, limit=3):
        if R.ref_of(row) not in refs:
            refs[R.ref_of(row)] = row
            v = _verse(row)
            v["whole_verse_adds_up"] = True
            ev["verses"].append(v)
    return ev, refs

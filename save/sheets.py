"""Pages to save from every tab (not only
readings). Each builder returns a doc for
save.picture and save.text.

A doc section is (heading, body) where the
body is one paragraph or a list of lines.
"""

import re
from datetime import date

from bible import lookup as L
from bible import matches as M
from bible import tokens as K
from views.evidence import plain


def _today():
    d = date.today()
    return f"{d:%B} {d.day}, {d.year}"


def blank(title, for_="", number=None):
    return {
        "title": title, "for": for_,
        "question": "", "number": number,
        "date": _today(), "opening": "",
        "verse_ref": "", "verse_text": "",
        "key_word": "", "sections": [],
        "counsel": "", "caution": "",
    }


def ref_of(row):
    return f"{row[0]} {row[1]}:{row[2]}"


def verse_line(row):
    return f"{ref_of(row)}: {plain(row[4])}"


def short(text, n=70):
    """Cut at a word, with … when cut."""
    text = text or ""
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0] + "…"


def strip_html(text):
    return re.sub(r"<[^>]+>", "", text)


def match_sections(b, value, simple=None):
    """Words, dictionary words and verses
    that share a number."""
    out = []
    words = M.words(b, value, limit=10)
    lines = [
        f"{w['shown']} ({w['xlit']}), {w['tag']}:"
        f" {short(w['meaning'])}"
        for w in words
    ]
    if lines:
        out.append((f"Bible Words of {value}", lines))
    heads = M.headwords(b, value, limit=6)
    lines = [
        f"{h['lemma']} ({h['xlit']}), {h['tag']}:"
        f" {short(h['meaning'])}"
        for h in heads
    ]
    if lines:
        out.append(("Dictionary Words", lines))
    rows = []
    for w in words[:3]:
        if w["refs"]:
            rows.append(b.verses[w["refs"][0]])
    rows += M.verses(b, value, limit=3)
    if rows:
        out.append(("Verses",
                    [verse_line(r) for r in rows]))
    if simple:
        eng = M.simple(b, simple, limit=16)
        if eng:
            out.append((
                f"English Letters {simple} (modern)",
                ", ".join(eng),
            ))
    return out


def part_lines(res):
    lines = []
    for p in res["parts"]:
        line = f"{p['word']}: {p['how']}"
        if p["spelling"]:
            line += f", {p['spelling']}"
        if p["num"]:
            line += f" ({K.tag(p['num'], p['t'])})"
        lines.append(f"{line} = {p['value']}")
    return lines


def name_doc(b, res, simple=None):
    """A name, word, verse or number and
    what shares its number."""
    doc = blank(f"The Number of {res['text']}",
                res["text"], res["value"])
    doc["opening"] = L.method_note(res)
    if res["kind"] == "words":
        doc["sections"].append(
            ("How It Was Counted", part_lines(res))
        )
    if res["kind"] == "verse":
        doc["verse_ref"] = res["ref"]
        doc["verse_text"] = " ".join(
            plain(r[4]) for r in res["verses"]
        )
    doc["sections"] += match_sections(
        b, res["value"], simple)
    return doc


def number_doc(b, value):
    doc = blank(f"The Number {value}",
                str(value), value)
    doc["sections"] = match_sections(b, value, value)
    return doc


def pair_doc(b, a, ra, c, rc, shared):
    total = ra["value"] + rc["value"]
    doc = blank("Two Names", f"{a} and {c}", total)
    doc["opening"] = (
        f"{a}: {ra['value']}. {c}: {rc['value']}."
        f" Together: {total}."
    )
    doc["sections"].append(
        (a, part_lines(ra) or [str(ra["value"])])
    )
    doc["sections"].append(
        (c, part_lines(rc) or [str(rc["value"])])
    )
    doc["sections"].append(("What They Share", shared))
    doc["sections"] += match_sections(b, total)
    return doc


def signs_doc(b, stories, watch, topic, days):
    doc = blank("The Signs", topic or "World news",
                watch or None)
    if days:
        doc["sections"].append((
            "Numbers of the Day",
            [f"{v}: {', '.join(w)} (in {k} stories)"
             for v, w, k in days],
        ))
    for s in stories:
        lines = [s.get("summary", ""),
                 f"{s.get('source', '')},"
                 f" {s.get('region', '')},"
                 f" {s.get('date', '')}",
                 s.get("url", "")]
        for c in s["counted"]:
            mark = " ✠" if watch and c["value"] == watch \
                else ""
            lines.append(
                f"{c['word']}: {c['lemma']}"
                f" ({c['xlit']}) = {c['value']}{mark}"
            )
        for w in s["missing"]:
            lines.append(f"{w}: not in the King James")
        lines.append(f"Together: {s['total']}")
        doc["sections"].append(
            (s.get("headline", "Story"), lines)
        )
    doc["caution"] = ("People are never named or"
                      " counted. For reflection, not"
                      " prophecy.")
    return doc


def beast_doc(b, claims, chance):
    doc = blank("The Number of a Man", "666", 666)
    row = b.verse("Revelation", 13, 18)
    doc["verse_ref"] = ref_of(row)
    doc["verse_text"] = plain(row[4])
    doc["opening"] = (
        "In the Greek text the translators used,"
        " the number is written with three"
        " letters: χξϛ = 600 + 60 + 6 = 666."
    )
    doc["sections"].append(("Readings from History",
                            claims))
    doc["sections"] += match_sections(b, 666)[:2]
    doc["sections"].append(("Why So Many?", chance))
    doc["caution"] = ("The app never ties a living"
                      " person to 666.")
    return doc


def notes_doc(title, notes):
    """notes: [(heading, [lines])]"""
    doc = blank(title)
    doc["sections"] = [(h, ls) for h, ls in notes]
    return doc


def plain_list(items):
    return [strip_html(i) for i in items]

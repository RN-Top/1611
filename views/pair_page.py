"""Two Names (a mode of Any Name).

Two names side by side: each one's
number, whether they share it, what they
count to together, and a reading of the
pair.
"""

from html import escape

import streamlit as st

from bible import tokens as K
from styles import render as R
from views import number_view as NV
from views import results
from views.common import show
from views.evidence import gather
from views.reading_view import show_reading
from views.save_bar import save_doc
from save.sheets import pair_doc

NOTE = (
    "A reading of two names side by side."
    " Say what each name's words mean, what"
    " they share, and what their combined"
    " number holds. Speak of the bond kindly;"
    " never predict the future of the"
    " relationship."
)


def _spelling(res):
    out = []
    for p in res["parts"]:
        if p["spelling"]:
            out.append(R.orig(p["spelling"], p["t"]))
    return " ".join(out)


def _side(name, res):
    return (
        '<div class="pair-side">'
        f'<div class="pair-name">{escape(name)}</div>'
        f'<div class="pair-orig">{_spelling(res)}</div>'
        f'<div class="pair-num">{res["value"]}</div>'
        "</div>"
    )


def pair_card(a, ra, b, rb):
    together = ra["value"] + rb["value"]
    return (
        '<div class="pair">'
        + _side(a, ra)
        + '<div class="pair-plus">+</div>'
        + _side(b, rb)
        + "</div>"
        + R.seal(together, "Together")
    )


def shared(a, ra, b, rb):
    """Plain lines on what they share."""
    lines = []
    if ra["value"] == rb["value"]:
        lines.append(
            f"Both names count to {ra['value']}."
        )
    if ra["simple"] and ra["simple"] == rb["simple"]:
        lines.append(
            "Both count to"
            f" {ra['simple']} in English letters"
            " (a modern method)."
        )
    la = {K.letters(p["spelling"], p["t"])
          for p in ra["parts"] if p["t"]}
    lb = {K.letters(p["spelling"], p["t"])
          for p in rb["parts"] if p["t"]}
    common = sorted(set("".join(la)) & set("".join(lb)))
    if common:
        lines.append(
            "Letters both names hold: "
            + " ".join(common)
        )
    if not lines:
        lines.append(
            "They do not share a number; their"
            " meeting is in the total."
        )
    return lines


def together_res(a, ra, b, rb):
    """One result for the pair, for the
    reading."""
    return {
        "kind": "words",
        "text": f"{a} and {b}",
        "value": ra["value"] + rb["value"],
        "parts": ra["parts"] + rb["parts"],
        "verses": [],
        "simple": ra["simple"] + rb["simple"],
    }


def _box(b, label, key):
    name = st.text_input(label, key=key).strip()
    if not name:
        return "", None
    res = NV.resolve(b, name, key)
    NV.choices(b, res, key)
    return name, res


def run(b):
    show(R.note(
        "Two names side by side: what they"
        " share, and what they count to"
        " together."
    ))
    a, ra = _box(b, "First name", "pair_a")
    c, rc = _box(b, "Second name", "pair_b")
    if not (ra and rc):
        return
    if not (ra["value"] and rc["value"]):
        show(R.note("Nothing to count yet."))
        return

    show(pair_card(a, ra, c, rc))
    with st.expander("How each name was counted"):
        NV.parts_table(ra)
        NV.parts_table(rc)

    show(R.section("What They Share"))
    common = shared(a, ra, c, rc)
    for line in common:
        show(R.note(line))

    res = together_res(a, ra, c, rc)
    value = res["value"]
    show(R.section("A Reading of the Two Names"))
    ev, refs = gather(b, res, "What do these two"
                      " names share, and what do"
                      " they say together?")
    ev["note"] = NOTE
    ev["first_name"] = {"name": a,
                        "number": ra["value"]}
    ev["second_name"] = {"name": c,
                         "number": rc["value"]}
    key = f"pair|{a}|{c}|{ra['value']}|{rc['value']}"
    show_reading(ev, refs, value, key, place="pair")

    show(R.section(f"Together: {value}"))
    results.all_matches(b, value, res["simple"])
    save_doc(pair_doc(b, a, ra, c, rc, common),
             f"page|pair|{a}|{c}|{value}")
    show(R.ornament())

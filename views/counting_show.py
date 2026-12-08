"""Draws each part of the Counting tab.
Every part returns plain lines too, for
the save buttons."""

from html import escape

from bible import tokens as K
from styles import render as R
from views.common import show


def _ref(b, i):
    return R.ref_of(b.verses[i])


def _refs(b, ids):
    return ", ".join(_ref(b, i) for i in ids)


def verdict(found, expect):
    """Found compared with chance, in plain
    words."""
    if expect < 0.05:
        return ("far beyond chance" if found
                else "none, as expected")
    ratio = found / expect
    if 0.5 <= ratio <= 2:
        return "≈ chance"
    if ratio > 2:
        return "beats chance"
    return "below chance"


def counts(a):
    st = a["stats"]
    found7, expect7 = a["sevens"]
    rows, lines = [], []
    for k, v in st.items():
        mark = " ✠" if v and v % 7 == 0 else ""
        rows.append([escape(k), f"{v:,}{mark}"])
        lines.append(f"{k}: {v:,}{mark}")
    show(R.table(["Count", "Number"], rows, num_col=1))
    note = (
        f"✠ marks multiples of 7. {len(found7)} of"
        f" {len(st)} counts are multiples of 7;"
        f" chance alone gives about {expect7:.1f}."
    )
    show(R.note(note))
    lines.append(note)
    for k, fs in a["facts"].items():
        line = f"{k} {st[k]:,}: " + "; ".join(fs)
        show(f"<p>{escape(line)}</p>")
        lines.append(line)
    return lines


def twins(b, a):
    lines = []
    if not a["twins"]:
        line = "No two verses here share a total."
        show(R.note(line))
        lines.append(line)
    for v, ids in a["twins"]:
        line = f"{v}: {_refs(b, ids)}"
        show(f"<p><b>{v}</b> · {escape(_refs(b, ids))}</p>")
        lines.append(line)
    line = (f"Pairs expected by chance: about"
            f" {a['twin_chance']:.1f}.")
    show(R.note(line))
    return lines + [line]


def first_letters(b, a):
    t = a["t"]
    firsts = "".join(f for _, f, _ in a["edges"])
    lasts = "".join(z for _, _, z in a["edges"])
    lines = [f"First letters: {firsts[:300]}",
             f"Last letters: {lasts[:300]}"]
    show("<p><b>First letters of each verse</b><br>"
         + R.orig(firsts[:300], t) + "</p>")
    show("<p><b>Last letters of each verse</b><br>"
         + R.orig(lasts[:300], t) + "</p>")
    run, at = a["acrostic"]
    if run >= 5:
        line = (f"An alphabet poem: {run} of 22 Hebrew"
                f" letters in order, from {_ref(b, at)}.")
        show(R.dropcap(line))
        lines.append(line)
    elif t == "OT":
        line = ("No alphabet poem here (verses whose"
                " first letters run alef, bet, gimel…).")
        show(R.note(line))
        lines.append(line)
    return lines


def mirrors(b, a):
    t = a["t"]
    lines = []
    words = a["mirror_words"]
    if words:
        show("<p><b>Words that read the same both"
             " ways</b></p>")
        rows = [[R.orig(w, t), str(k)] for w, k in words]
        show(R.table(["Word", "Times"], rows, num_col=1))
        lines.append("Mirror words: " + ", ".join(
            f"{w} ×{k}" for w, k in words))
    for text, n, chance in a["mirror_runs"][:3]:
        line = (f"Mirror stretch of {n} letters:"
                f" {text} (chance gives about"
                f" {chance} this long)")
        show("<p>" + f"<b>{n} letters</b>: "
             + R.orig(text, t)
             + f'<br><span class="small">chance gives'
             f" about {chance} stretches this long"
             "</span></p>")
        lines.append(line)
    ids, n, expect = a["mirror_numbers"]
    line = (f"{n} verse totals read the same both"
            f" ways; chance gives about {expect:.1f}.")
    show(R.note(line))
    lines.append(line)
    for i in ids[:8]:
        show(f"<p>{escape(_ref(b, i))}:"
             f" <b>{b.verses[i][5]}</b></p>")
        lines.append(f"{_ref(b, i)}: {b.verses[i][5]}")
    for x, y in a["reversed"]:
        line = (f"{_ref(b, x)} ({b.verses[x][5]}) and"
                f" {_ref(b, y)} ({b.verses[y][5]})"
                " mirror each other")
        show(f"<p>{escape(line)}</p>")
        lines.append(line)
    for x, y in a["mirror_ends"]:
        line = (f"Mirror ends: {_ref(b, x)} and"
                f" {_ref(b, y)}, the same distance"
                " from each end, share or mirror a"
                f" total ({b.verses[x][5]},"
                f" {b.verses[y][5]})")
        show(f"<p>{escape(line)}</p>")
        lines.append(line)
    return lines


def repeated(b, a):
    rows, lines = [], []
    for t, n, k in a["repeated"]:
        e = b.entry(t, n)
        mark = " ✠" if k % 7 == 0 else ""
        rows.append([R.orig(e[0], t),
                     escape(e[1]), K.tag(n, t),
                     f"{k}{mark}"])
        lines.append(f"{e[0]} ({e[1]}, {K.tag(n, t)}):"
                     f" {k}{mark}")
    show(R.table(["Word", "Say", "Strong's", "Times"],
                 rows, num_col=3))
    return lines


def grid_html(lines, t):
    cls = "he" if t == "OT" else "gr"
    rtl = ' dir="rtl"' if t == "OT" else ""
    out = [f'<table class="grid {cls}"{rtl}>']
    for line in lines:
        out.append("<tr>" + "".join(
            f'<td class="{("", "on", "on2")[on]}">'
            f"{escape(c)}</td>"
            for c, on in line) + "</tr>")
    return "".join(out) + "</table>"

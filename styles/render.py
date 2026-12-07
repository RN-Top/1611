"""Small HTML pieces for the 1611 page.
No Streamlit here, so tests can run
without it.
"""

import re
from html import escape

from bible import tokens as K
from bible.matches import hits_in

LORD = re.compile(r"\b(Lord|God|Jah|Jehovah)\b")


def title():
    return (
        '<p class="kj-title">'
        '<span class="red">T</span>he 1611'
        " Oracle</p>"
        '<p class="kj-sub">The King James Bible,'
        " counted in its Hebrew &amp; Greek</p>"
        '<hr class="kj-rule">'
    )


def ornament():
    return '<div class="ornament">❦ ✠ ❦</div>'


def section(name):
    return f'<div class="section-head">{escape(name)}</div>'


def note(text):
    return f'<p class="note">{escape(text)}</p>'


def dropcap(text):
    return f'<p class="dropcap">{escape(text)}</p>'


def seal(value, how=""):
    out = (
        '<div class="seal">'
        f'<div class="seal-num">{value}</div>'
    )
    if how:
        out += f'<div class="seal-how">{escape(how)}</div>'
    return out + "</div>"


def orig(word, t):
    """A Hebrew or Greek word in its font."""
    cls = "he" if t == "OT" else "gr"
    return f'<bdi class="{cls}">{escape(word)}</bdi>'


def _token(tok, hit):
    if not K.is_word(tok):
        text = escape(tok)
        return text.replace(
            "¶", '<span class="pilcrow">¶</span>'
        )
    text, flag = tok[0], tok[1]
    if flag == "h" or not text:
        return ""
    html = escape(text)
    if flag == "i":
        html = f'<span class="added">{html}</span>'
    elif flag == "d":
        html = LORD.sub(
            r'<span class="lord">\1</span>', html
        )
    elif flag == "t":
        html = f'<span class="ptitle">{html}</span>'
    if hit:
        html = f'<span class="hit">{html}</span>'
    return html


def verse_text(tokens, hits=()):
    """The King James words, exactly as in
    the data, with italics and LORD."""
    return "".join(
        _token(k, i in hits)
        for i, k in enumerate(tokens)
    ).strip()


def ref_of(row):
    return f"{row[0]} {row[1]}:{row[2]}"


def sefaria_url(row):
    book = row[0]
    book = re.sub(r"^1 ", "I ", book)
    book = re.sub(r"^2 ", "II ", book)
    book = book.replace(
        "Song of Solomon", "Song of Songs"
    )
    book = book.replace(" ", "_")
    return (
        f"https://www.sefaria.org/{book}"
        f".{row[1]}.{row[2]}"
    )


def verse(row, hits=(), show_ref=True,
          link=True):
    """One verse: red reference and verse
    number, then the text."""
    head = ""
    if show_ref:
        head = f'<div class="vref">{escape(ref_of(row))}'
        if link and row[3] == "OT":
            head += (
                f' · <a href="{sefaria_url(row)}"'
                ' target="_blank">Hebrew on'
                " Sefaria</a>"
            )
        head += "</div>"
    body = verse_text(row[4], hits)
    return (
        f"{head}<p class=\"verse\">"
        f'<span class="vnum">{row[2]}</span>'
        f"{body}</p>"
    )


def passage(rows, hits_value=None):
    """Several verses in a row, one heading."""
    if not rows:
        return ""
    first = rows[0]
    last = rows[-1][2]
    ref = f"{first[0]} {first[1]}:{first[2]}"
    if last != first[2]:
        ref += f"-{last}"
    parts = [f'<div class="vref">{escape(ref)}</div>',
             '<p class="verse">']
    for row in rows:
        hits = ()
        if hits_value is not None:
            hits = hits_in(row[4], row[3], hits_value)
        parts.append(
            f'<span class="vnum">{row[2]}</span>'
            f"{verse_text(row[4], hits)} "
        )
    parts.append("</p>")
    return "".join(parts)


def interlinear(row):
    """English words, the original words
    behind them, and their numbers."""
    t = row[3]
    lines = [
        '<table class="kj"><tr><th>King James</th>'
        f"<th>{K.lang(t)}</th><th>Strong's</th>"
        '<th style="text-align:right">Value</th></tr>'
    ]
    for tok in row[4]:
        if not K.is_word(tok) or not tok[3]:
            continue
        eng = escape(tok[0]) if tok[0] else (
            '<span class="small">(no English'
            " word)</span>"
        )
        if tok[1] == "i":
            eng = f'<span class="added">{eng}</span>'
        words = " ".join(orig(w, t) for w in tok[3])
        tags = " ".join(K.tag(n, t) for n in tok[2])
        val = K.token_value(tok, t)
        lines.append(
            f"<tr><td>{eng}</td><td>{words}</td>"
            f'<td class="small">{tags}</td>'
            f'<td class="num">{val}</td></tr>'
        )
    lines.append(
        '<tr><td colspan="3"><b>Total</b></td>'
        f'<td class="num"><b>{row[5]}</b></td>'
        "</tr></table>"
    )
    return "".join(lines)


def sum_line(pairs):
    """[(letter, value), ...] -> '1 + 2 = 3'."""
    nums = " + ".join(str(v) for _, v in pairs)
    total = sum(v for _, v in pairs)
    return (
        f'<p class="sum">{escape(nums)}'
        f" = <b>{total}</b></p>"
    )


def table(head, rows, num_col=None):
    """Plain table. Cells are HTML already."""
    th = "".join(f"<th>{escape(h)}</th>" for h in head)
    body = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            cls = ' class="num"' if i == num_col else ""
            cells.append(f"<td{cls}>{c}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (
        f'<table class="kj"><tr>{th}</tr>'
        + "".join(body) + "</table>"
    )

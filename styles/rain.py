"""The falling code for Matrix mode.

Columns of Hebrew and Greek letters and
digits slide down the screen. Pure HTML
and CSS (see matrix.css): no script.
"""

import random

LETTERS = (
    "אבגדהוזחטיכלמנסעפצקרשת"
    "αβγδεζηθικλμνξοπρστυφχψω"
    "0123456789"
)


def rain_html(columns=28, length=26, seed=1611):
    """The same pattern on every run, so
    the screen does not jump."""
    rnd = random.Random(seed)
    spans = []
    for i in range(columns):
        text = "".join(
            rnd.choice(LETTERS) for _ in range(length)
        )
        left = round(i * 100 / columns + rnd.random(), 2)
        dur = round(rnd.uniform(7, 16), 1)
        delay = round(-rnd.uniform(0, dur), 1)
        spans.append(
            f'<span style="left:{left}%;'
            f"animation-duration:{dur}s;"
            f'animation-delay:{delay}s">'
            f"{text}</span>"
        )
    return '<div class="rain">' + "".join(spans) + "</div>"

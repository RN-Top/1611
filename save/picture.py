"""A reading as a picture (PNG) to keep or
share. Two looks: the cream 1611 page or
Matrix (black and green).

Pictures are drawn without a text-shaping
library, so Hebrew words are turned around
by hand (letters only, no vowel points).
"""

import io
import unicodedata
from pathlib import Path

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

FONTS = Path(__file__).resolve().parents[1] / "assets" / "fonts"
W = 1080
M = 96

LOOKS = {
    "page": {"bg": (246, 238, 219), "ink": (28, 23, 18),
             "soft": (74, 63, 51), "red": (161, 38, 27)},
    "matrix": {"bg": (0, 0, 0), "ink": (51, 255, 102),
               "soft": (31, 175, 74), "red": (182, 255, 200)},
}

_CACHE = {}


def font(kind, size):
    names = {"body": "EBGaramond.ttf",
             "italic": "EBGaramond-Italic.ttf",
             "hebrew": "FrankRuhlLibre.ttf"}
    key = (kind, size)
    if key not in _CACHE:
        _CACHE[key] = ImageFont.truetype(
            str(FONTS / names[kind]), size,
            layout_engine=ImageFont.Layout.BASIC,
        )
    return _CACHE[key]


def is_hebrew(word):
    return any("א" <= c <= "ת" for c in word)


def he_visual(word):
    """Hebrew letters only, right to left
    turned into left to right order.
    Punctuation before or after the word
    stays where it is."""
    keep = [c for c in unicodedata.normalize("NFD", word)
            if unicodedata.category(c) != "Mn"]
    text = "".join(keep)
    start = 0
    while start < len(text) and not is_hebrew(text[start]):
        start += 1
    end = len(text)
    while end > start and not is_hebrew(text[end - 1]):
        end -= 1
    core = text[start:end][::-1]
    return text[:start] + core + text[end:]


class Page:
    """Writes lines down the page. With no
    draw object it only measures."""

    def __init__(self, draw, look):
        self.d = draw
        self.c = LOOKS[look]
        self.y = 70

    def _words(self, text, kind, size):
        out = []
        for w in text.split():
            if is_hebrew(w):
                f = font("hebrew", size)
                w = he_visual(w)
                he = True
            else:
                f = font(kind, size)
                he = False
            out.append([w, f, f.getlength(w), he])
        return out

    def _lines(self, words, width, space):
        lines, line, used = [], [], 0
        for w in words:
            extra = w[2] + (space if line else 0)
            if line and used + extra > width:
                lines.append(line)
                line, used = [], 0
                extra = w[2]
            line.append(w)
            used += extra
        if line:
            lines.append(line)
        return [self._order(ln) for ln in lines]

    @staticmethod
    def _order(line):
        """Runs of Hebrew words read right to
        left."""
        out, run = [], []
        for w in line:
            if w[3]:
                run.append(w)
            else:
                out += run[::-1] + [w]
                run = []
        return out + run[::-1]

    def text(self, text, size=32, kind="body",
             color="ink", center=False, after=18):
        if not text:
            return
        space = font(kind, size).getlength(" ")
        width = W - 2 * M
        words = self._words(text, kind, size)
        step = int(size * 1.38)
        for line in self._lines(words, width, space):
            total = sum(w[2] for w in line)
            total += space * (len(line) - 1)
            x = (W - total) / 2 if center else M
            if self.d:
                for w, f, wd, _ in line:
                    self.d.text((x, self.y), w, font=f,
                                fill=self.c[color])
                    x += wd + space
            self.y += step
        self.y += after

    def rule(self, after=26):
        if self.d:
            c = self.c["soft"]
            self.d.line([(M, self.y), (W - M, self.y)],
                        fill=c, width=2)
            self.d.line([(M, self.y + 6),
                         (W - M, self.y + 6)],
                        fill=c, width=1)
        self.y += 6 + after

    def seal(self, number):
        r = 78
        cx, cy = W // 2, self.y + r
        if self.d:
            c = self.c["red"]
            self.d.ellipse([cx - r - 30, cy - r,
                            cx + r + 30, cy + r],
                           outline=c, width=4)
            self.d.ellipse([cx - r - 22, cy - r + 8,
                            cx + r + 22, cy + r - 8],
                           outline=c, width=1)
            f = font("body", 74)
            self.d.text((cx, cy), str(number), font=f,
                        fill=c, anchor="mm")
        self.y += 2 * r + 30


def _write(pg, doc):
    pg.text("THE 1611 ORACLE", 34, color="red",
            center=True, after=8)
    pg.rule()
    pg.text(doc["title"], 56, center=True, after=10)
    if doc["for"]:
        pg.text(f"For: {doc['for']}", 28, "italic",
                "soft", center=True, after=0)
    if doc["question"]:
        pg.text(doc["question"], 28, "italic", "soft",
                center=True, after=0)
    pg.text(doc["date"], 26, "italic", "soft",
            center=True, after=26)
    if doc["number"] is not None:
        pg.seal(doc["number"])
    pg.text(doc["opening"], 34, after=28)
    if doc["verse_text"]:
        pg.text(doc["verse_ref"], 30, color="red",
                center=True, after=4)
        pg.text(doc["verse_text"], 34, "italic",
                center=True, after=24)
    pg.text(doc["key_word"], 30, "italic", "soft",
            center=True, after=30)
    for head, body in doc["sections"]:
        pg.text(head.upper(), 34, color="red",
                center=True, after=4)
        if isinstance(body, list):
            for line in body:
                pg.text(line, 30, after=8)
            pg.y += 18
        else:
            pg.text(body, 32, after=26)
    if doc["counsel"]:
        pg.text("COUNSEL", 34, color="red",
                center=True, after=4)
        pg.text(doc["counsel"], 32, after=26)
    pg.text(doc["caution"], 28, "italic", "soft",
            center=True, after=20)
    pg.rule(after=14)
    pg.text("For reflection, not prophecy.", 26,
            "italic", "soft", center=True, after=50)


def _frame(d, h, c):
    d.rectangle([24, 24, W - 24, h - 24],
                outline=c["ink"], width=3)
    d.rectangle([36, 36, W - 36, h - 36],
                outline=c["ink"], width=1)


def to_png(doc, look="page"):
    """PNG bytes of the whole reading."""
    probe = Page(None, look)
    _write(probe, doc)
    h = probe.y + 40
    c = LOOKS[look]
    img = Image.new("RGB", (W, h), c["bg"])
    d = ImageDraw.Draw(img)
    _frame(d, h, c)
    _write(Page(d, look), doc)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()

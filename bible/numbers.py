"""The numbers written in the King James
text ("threescore and six", "an hundred
and fifty and three") read as numbers.

Then: which Hebrew and Greek words reach
each number, and verses that state a
number and also hold a word worth it.
"""

import re
from collections import defaultdict

from bible import tokens as K

SMALL = {
    "two": 2, "twain": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80,
    "ninety": 90, "threescore": 60,
    "fourscore": 80, "one": 1,
}
BIG = {"hundred": 100, "thousand": 1000}
JOIN = {"and"}
LEAD = {"a", "an"}
WORD = re.compile(r"[A-Za-z]+")


def _is_num(w):
    return w in SMALL or w in BIG or w == "score"


def _joins(last, v, cur):
    """May 'and' join the next number word?
    Yes for 'threescore and six' or 'two
    and twenty'; no for 'two and two'."""
    if last is None or last >= 100:
        return True
    if last >= 10:
        return v < last and v < 10 or (
            v < last and last % 10 == 0)
    return v >= 20 and v % 10 == 0 and cur % 100 < 10


def phrases(text):
    """[(value, phrase), ...] for every
    number written out in the text."""
    words = [(m.group(0).lower(), m.start(), m.end())
             for m in WORD.finditer(text)]
    out = []
    i = 0
    while i < len(words):
        w = words[i][0]
        nxt = words[i + 1][0] if i + 1 < len(words) else ""
        if not (_is_num(w) or (w in LEAD and nxt in BIG)):
            i += 1
            continue
        start = words[i][1]
        total, cur, end = 0, 0, words[i][2]
        last, j = None, i
        while j < len(words):
            w = words[j][0]
            nxt = words[j + 1][0] if j + 1 < len(words) else ""
            if w in SMALL:
                if last is not None and last < 100 \
                        and words[j - 1][0] not in JOIN \
                        and not (last >= 20 and SMALL[w] < 10
                                 and last % 10 == 0):
                    break
                cur += SMALL[w]
                last = SMALL[w]
            elif w == "score":
                cur = max(cur, 1) * 20
                last = 100
            elif w in BIG:
                if w == "hundred":
                    cur = max(cur, 1) * 100
                else:
                    total += max(cur, 1) * 1000
                    cur = 0
                last = 100
            elif w in LEAD and nxt in BIG and last is None:
                pass
            elif w in JOIN and nxt in SMALL and \
                    _joins(last, SMALL[nxt], cur):
                pass
            elif w in JOIN and last == 100 and (
                    nxt in LEAD or nxt in SMALL):
                pass
            else:
                break
            if w not in JOIN and w not in LEAD:
                end = words[j][2]
            j += 1
        value = total + cur
        if value >= 2:
            out.append((value, text[start:end]))
        i = max(j, i + 1)
    return out


def english(row):
    """The King James words of a verse."""
    parts = []
    for t in row[4]:
        if not K.is_word(t):
            parts.append(t.replace("¶", ""))
        elif t[1] != "h":
            parts.append(t[0])
    return " ".join("".join(parts).split())


class Numbers:
    """Every written number in the Bible."""

    def __init__(self, b):
        self.at = defaultdict(list)
        self.count = 0
        for i, row in enumerate(b.verses):
            for value, phrase in phrases(english(row)):
                self.at[value].append((i, phrase))
                self.count += 1

    def top(self, n=24):
        """Most often written numbers."""
        found = sorted(self.at.items(),
                       key=lambda x: -len(x[1]))
        return [(v, len(x)) for v, x in found[:n]]

    def all(self):
        return sorted(self.at)


def names(b, value, limit=12):
    """Proper names (as the King James spells
    them, with a capital) whose Hebrew or
    Greek word counts to value."""
    out = []
    for t, n in b.by_lemma.get(value, []):
        e = b.entry(t, n)
        kjv = e[3] or ""
        if kjv[:1].isupper():
            out.append((t, n, e))
    out.sort(key=lambda x: -b.uses[(x[0], x[1])])
    return out[:limit]


def self_counting(b, nums):
    """Verses that state a number and hold a
    word worth exactly that number.
    Returns (found, expected by chance)."""
    total_words = 0
    by_value = defaultdict(int)
    for row in b.verses:
        for w in row[6]:
            by_value[K.word_value(w, row[3])] += 1
            total_words += 1
    found, expect = [], 0.0
    for value, places in nums.at.items():
        p = by_value.get(value, 0) / total_words
        for i, phrase in places:
            row = b.verses[i]
            n = len(row[6])
            expect += 1 - (1 - p) ** n
            hits = [w for w in row[6]
                    if K.word_value(w, row[3]) == value]
            if hits:
                found.append((i, value, phrase, hits))
    return found, expect

"""The whole King James Bible, counted.

Built once when the app starts (a few
seconds), then kept in memory. Every
number here is computed by the app from
the Hebrew and Greek letters.
"""

import re
from collections import Counter
from collections import defaultdict

from bible import load
from bible import tokens as K
from ciphers import english
from data.books import NAMES
from data.books import testament

# Small words that do not name anything.
STOP = set(
    "a an and as at be but by for from he her"
    " him his i in is it me my of on or our"
    " shall that the thee their them then"
    " there they thou thy to unto upon us was"
    " we were which who with ye you".split()
)

# Strong's numbers for the Hebrew object
# marker and the Greek article "the";
# they never name a thing.
SKIP = {("OT", 853), ("OT", 854), ("NT", 3588)}


class Form:
    """One spelling of a Hebrew or Greek
    word, as it stands in the text."""

    __slots__ = ("t", "shown", "value", "nums",
                 "refs", "english")

    def __init__(self, t, shown, value):
        self.t = t
        self.shown = shown
        self.value = value
        self.nums = Counter()
        self.refs = []
        self.english = Counter()


class Bible:
    def __init__(self):
        self.verses = []
        self.where = {}
        self.by_total = defaultdict(list)
        self.forms = {}
        self.by_value = defaultdict(list)
        self.lex = {}
        self.lemma_value = {}
        self.by_lemma = defaultdict(list)
        self.uses = Counter()
        self.first = {}
        self.english = defaultdict(Counter)
        self.vocab = Counter()
        self.by_simple = defaultdict(list)
        for t in ("OT", "NT"):
            self._read(t)
            self._lemmas(t)
        self._finish()

    # ----- building -----

    def _read(self, t):
        books = load.testament(t)
        for book in NAMES:
            if testament(book) != t:
                continue
            for c, v, toks, orig in books[book]:
                i = len(self.verses)
                total = K.verse_total(toks, t)
                self.verses.append(
                    (book, c, v, t, toks, total, orig)
                )
                self.where[(book, c, v)] = i
                self.by_total[total].append(i)
                for tok in toks:
                    if K.is_word(tok):
                        self._word(tok, t, i)

    def _word(self, tok, t, i):
        text, _, nums, words = tok
        for w in words:
            bare = K.letters(w, t)
            if not bare:
                continue
            key = (t, bare)
            f = self.forms.get(key)
            if f is None:
                f = Form(t, w, K.word_value(w, t))
                self.forms[key] = f
            if not f.refs or f.refs[-1] != i:
                f.refs.append(i)
            for n in nums:
                f.nums[n] += 1
            if text:
                f.english[text.lower()] += 1
        for n in nums:
            self.uses[(t, n)] += 1
            self.first.setdefault((t, n), i)
        found = re.findall(r"[a-z]+", text.lower())
        for e in found:
            self.vocab[e] += 1
            if e in STOP:
                continue
            for n in nums:
                if (t, n) not in SKIP:
                    self.english[e][(t, n)] += 1

    def _lemmas(self, t):
        self.lex[t] = load.strongs(t)
        for n, entry in self.lex[t].items():
            val = K.word_value(entry[0], t)
            self.lemma_value[(t, n)] = val
            self.by_lemma[val].append((t, n))

    def _finish(self):
        for key, f in self.forms.items():
            self.by_value[f.value].append(key)
        for e in self.vocab:
            self.by_simple[english.value(e)].append(e)

    # ----- reading -----

    def verse(self, book, c, v):
        i = self.where.get((book, c, v))
        if i is None:
            return None
        return self.verses[i]

    def entry(self, t, n):
        """Strong's entry or a blank one."""
        return self.lex[t].get(n, ["", "", "", ""])

    def options(self, word, limit=6):
        """(t, n, count) for an English word:
        the Hebrew and Greek words the King
        James translators rendered with it,
        most frequent first."""
        found = self.english.get(word.lower())
        if not found:
            return []
        top = found.most_common(limit)
        best = top[0][1]
        keep = max(2, best // 10)
        return [
            (t, n, k) for (t, n), k in top
            if k >= keep or k == best
        ]

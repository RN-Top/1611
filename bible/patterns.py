"""Number patterns and hidden words in a
passage. All counting is done here, by the
app. Every search also says how often the
same thing would turn up by chance.
"""

import math
from collections import Counter
from collections import defaultdict

from bible import tokens as K
from ciphers import greek
from ciphers import hebrew

ALEF_BET = "אבגדהוזחטיכלמנסעפצקרשת"

# ---------- letters ----------


def norm(word, t):
    """Bare letters, finals made plain, so a
    letter search sees one alphabet."""
    if t == "OT":
        return "".join(hebrew.base(c)
                       for c in hebrew.letters(word))
    return "".join(greek.base(c)
                   for c in greek.letters(word))


def stream(rows):
    """All letters of the passage in order,
    and the verse each letter is in."""
    letters, where = [], []
    for i, r in enumerate(rows):
        for w in r[6]:
            s = norm(w, r[3])
            letters.append(s)
            where.extend([i] * len(s))
    return "".join(letters), where

# ---------- counts ----------


def stats(rows):
    t = rows[0][3]
    words = [w for r in rows for w in r[6]]
    text, _ = stream(rows)
    english = 0
    for r in rows:
        for tok in r[4]:
            if K.is_word(tok) and tok[1] != "h":
                english += len(tok[0].split())
    vocab = {norm(w, t) for w in words}
    return {
        "Verses": len(rows),
        "Words": len(words),
        "Different words": len(vocab),
        "Letters": len(text),
        "Number total": sum(r[5] for r in rows),
        "English words": english,
    }


def factors(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def facts(n):
    """Plain facts about a whole number."""
    if n < 1:
        return []
    out = []
    fs = factors(n)
    if len(fs) == 1:
        out.append("a prime number")
    elif fs:
        out.append(" × ".join(str(f) for f in fs))
    r = math.isqrt(n)
    if r * r == n:
        out.append(f"a square ({r} × {r})")
    k = (math.isqrt(8 * n + 1) - 1) // 2
    if k * (k + 1) // 2 == n:
        out.append(f"triangular (1 + 2 + … + {k})")
    if str(n) == str(n)[::-1] and n > 9:
        out.append("reads the same both ways")
    for m in (7, 12, 37, 40):
        if n % m == 0:
            out.append(f"a multiple of {m}")
    out.append(f"digits add to {sum(map(int, str(n)))}")
    return out


def sevens(st):
    """Which counts are multiples of 7, and
    how many you'd expect by chance."""
    found = [k for k, v in st.items()
             if v and v % 7 == 0]
    expect = len(st) / 7
    return found, expect

# ---------- verses ----------


def twins(rows):
    """Groups of verses with the same total."""
    by = defaultdict(list)
    for r in rows:
        by[r[5]].append(r)
    return sorted(
        [(v, rs) for v, rs in by.items()
         if len(rs) > 1],
        key=lambda x: -len(x[1]),
    )


def twin_chance(rows):
    """Expected number of matching pairs if
    totals were spread like this passage's
    totals (rough birthday estimate)."""
    n = len(rows)
    if n < 2:
        return 0.0
    vals = [r[5] for r in rows]
    spread = max(vals) - min(vals) + 1
    return n * (n - 1) / 2 / max(spread, 1)


def edges(rows):
    """First and last letter of each verse."""
    out = []
    for r in rows:
        s = "".join(norm(w, r[3]) for w in r[6])
        if s:
            out.append((r, s[0], s[-1]))
    return out


def acrostic(rows):
    """The longest run of verses whose first
    letters walk through the Hebrew alphabet
    from alef (a letter may repeat, as in
    Psalm 119). Returns (letters, first row).
    """
    if not rows or rows[0][3] != "OT":
        return 0, None
    best, best_at = 0, None
    run, at, last = 0, None, -1
    for r, f, _ in edges(rows):
        pos = ALEF_BET.find(f)
        if run and pos == last + 1:
            run += 1
            last = pos
        elif run and pos == last:
            continue
        elif pos == 0:
            run, at, last = 1, r, 0
        else:
            run, at, last = 0, None, -1
        if run > best:
            best, best_at = run, at
    return best, best_at


def repeated(rows, top=10):
    """Most used Strong's words in the
    passage: [(t, num, count)]."""
    c = Counter()
    for r in rows:
        for tok in r[4]:
            if K.is_word(tok):
                for n in tok[2]:
                    c[(r[3], n)] += 1
    return [(t, n, k) for (t, n), k in
            c.most_common(top)]

# ---------- hidden words (letter skips) ----------


def els(text, word, max_skip, min_skip=2):
    """Every place a word appears reading
    every n-th letter, forwards or
    backwards. Returns [(start, skip)];
    a negative skip means backwards."""
    hits = []
    L = len(word)
    if L < 2 or not text:
        return hits
    back = word[::-1]
    pairs = [(word, 1)]
    if back != word:
        pairs.append((back, -1))
    top = min(max_skip, (len(text) - 1) // (L - 1))
    for d in range(min_skip, top + 1):
        for r in range(d):
            line = text[r::d]
            for target, sign in pairs:
                k = line.find(target)
                while k >= 0:
                    start = r + k * d
                    if sign < 0:
                        start += (L - 1) * d
                    hits.append((start, sign * d))
                    k = line.find(target, k + 1)
    return hits


def els_chance(text, word, max_skip, min_skip=2):
    """How many times the word would turn up
    in random letters with the same letter
    mix: the fair yardstick."""
    n = len(text)
    L = len(word)
    if L < 2 or not n:
        return 0.0
    freq = Counter(text)
    p = 1.0
    for ch in word:
        p *= freq.get(ch, 0) / n
    top = min(max_skip, (n - 1) // (L - 1))
    places = sum(max(0, n - (L - 1) * d)
                 for d in range(min_skip, top + 1))
    ways = 1 if word == word[::-1] else 2
    return places * p * ways


def letters_at(text, start, skip, L):
    return [start + i * skip for i in range(L)]

# ---------- mirrors ----------


def is_pal(s):
    return len(s) > 1 and s == s[::-1]


def mirror_words(rows, min_len=3):
    """Words that read the same both ways:
    Counter of {letters: count}."""
    c = Counter()
    for r in rows:
        for w in r[6]:
            s = norm(w, r[3])
            if len(s) >= min_len and is_pal(s):
                c[s] += 1
    return c.most_common()


def mirror_runs(text, min_len=7, top=5):
    """The longest stretches of letters that
    read the same both ways (spaces between
    words ignored): [(start, length)]."""
    found = []
    n = len(text)
    for centre in range(2 * n - 1):
        lo = centre // 2
        hi = lo + centre % 2
        while lo >= 0 and hi < n and text[lo] == text[hi]:
            lo -= 1
            hi += 1
        size = hi - lo - 1
        if size >= min_len:
            found.append((lo + 1, size))
    found.sort(key=lambda x: -x[1])
    out, used = [], set()
    for start, size in found:
        if start in used:
            continue
        used.update(range(start, start + size))
        out.append((start, size))
        if len(out) == top:
            break
    return out


def run_chance(text, size):
    """Expected number of mirror stretches of
    at least this length in random letters
    with the same mix."""
    n = len(text)
    if not n:
        return 0.0
    freq = Counter(text)
    q = sum((k / n) ** 2 for k in freq.values())
    half = size // 2
    return n * (q ** half)


def mirror_numbers(rows):
    """Verse totals that are palindromes,
    and how many are expected by chance."""
    pals, expect = [], 0.0
    for r in rows:
        s = str(r[5])
        if r[5] < 10:
            continue
        expect += 10 ** -(len(s) // 2)
        if is_pal(s):
            pals.append(r)
    return pals, expect


def reversed_pairs(rows):
    """Pairs of verses whose totals are each
    other's digits reversed (123 and 321)."""
    by = defaultdict(list)
    for r in rows:
        by[r[5]].append(r)
    out, seen = [], set()
    for v in by:
        w = int(str(v)[::-1])
        if w != v and w in by and (w, v) not in seen:
            if str(v)[-1] != "0":
                seen.add((v, w))
                out.append((by[v][0], by[w][0]))
    return out


def mirror_ends(rows):
    """Verses the same distance from the
    start and the end whose totals match or
    mirror."""
    out = []
    n = len(rows)
    for i in range(n // 2):
        a, z = rows[i], rows[n - 1 - i]
        if a[5] == z[5] or str(a[5]) == str(z[5])[::-1]:
            out.append((a, z))
    return out


def els_many(text, words, max_skip, min_skip=2):
    """Like els() for several words at once,
    cutting the letters only once per skip.
    {word: [(start, skip)]}"""
    out = {w: [] for w in words}
    words = [w for w in words if len(w) >= 2]
    if not text or not words:
        return out
    short = min(len(w) for w in words)
    top = min(max_skip, (len(text) - 1) // (short - 1))
    jobs = []
    for w in words:
        jobs.append((w, w, 1, len(w)))
        if w[::-1] != w:
            jobs.append((w, w[::-1], -1, len(w)))
    for d in range(min_skip, top + 1):
        for r in range(d):
            line = text[r::d]
            for w, target, sign, L in jobs:
                k = line.find(target)
                while k >= 0:
                    start = r + k * d
                    if sign < 0:
                        start += (L - 1) * d
                    out[w].append((start, sign * d))
                    k = line.find(target, k + 1)
    return out


def span(hit, L):
    start, skip = hit
    end = start + (L - 1) * skip
    return min(start, end), max(start, end)


def pairs(hits1, L1, hits2, L2, window):
    """Hits of two words whose letters lie
    within `window` letters of each other.
    Returns [(gap, hit1, hit2)], closest
    first."""
    import bisect
    spans2 = sorted((span(h, L2), h) for h in hits2)
    lows = [s[0][0] for s in spans2]
    out = []
    for h1 in hits1:
        a, z = span(h1, L1)
        lo = bisect.bisect_left(lows, a - window - 20000)
        for (b0, b1), h2 in spans2[lo:]:
            if b0 > z + window:
                break
            gap = max(0, b0 - z, a - b1)
            if gap <= window:
                out.append((gap, h1, h2))
    out.sort(key=lambda x: (x[0], abs(x[1][1])))
    return out


def pair_chance(n1, L1, n2, L2, window, size,
                avg1, avg2):
    """Rough number of close pairs expected
    if the two words were placed at random:
    n1 * n2 * reach / size."""
    if not size:
        return 0.0
    reach = 2 * window + avg1 + avg2
    return n1 * n2 * min(reach, size) / size

"""What in the King James Bible shares a
number."""

from bible import tokens as K


def _gloss(bible, t, n):
    e = bible.entry(t, n)
    return {
        "num": n, "tag": K.tag(n, t),
        "lemma": e[0], "xlit": e[1],
        "meaning": e[2], "kjv": e[3],
    }


def words(bible, value, limit=12):
    """Hebrew and Greek words, as spelled in
    the text, that count to value. Most
    used first."""
    keys = bible.by_value.get(value, [])
    forms = [bible.forms[k] for k in keys]
    forms.sort(key=lambda f: -len(f.refs))
    out = []
    for f in forms[:limit]:
        n = f.nums.most_common(1)
        num = n[0][0] if n else 0
        row = _gloss(bible, f.t, num)
        row.update(
            t=f.t, shown=f.shown, value=f.value,
            count=len(f.refs), refs=f.refs[:3],
            english=[e for e, _ in
                     f.english.most_common(3)],
        )
        out.append(row)
    return out


def headwords(bible, value, limit=12):
    """Strong's dictionary words that count
    to value."""
    keys = bible.by_lemma.get(value, [])
    keys = sorted(keys, key=lambda k: -bible.uses[k])
    out = []
    for t, n in keys[:limit]:
        row = _gloss(bible, t, n)
        row.update(t=t, uses=bible.uses[(t, n)])
        out.append(row)
    return out


def verses(bible, value, limit=8):
    """Whole verses whose words add up to
    value."""
    ids = bible.by_total.get(value, [])
    return [bible.verses[i] for i in ids[:limit]]


def verse_count(bible, value):
    return len(bible.by_total.get(value, []))


def simple(bible, value, limit=24):
    """King James English words that count
    to value with A=1 (modern method)."""
    found = bible.by_simple.get(value, [])
    found = sorted(found, key=lambda e: -bible.vocab[e])
    return found[:limit]


def hits_in(tokens, t, value):
    """Positions of tokens in a verse whose
    word counts to value."""
    out = set()
    for i, tok in enumerate(tokens):
        if not K.is_word(tok):
            continue
        for w in tok[3]:
            if K.word_value(w, t) == value:
                out.add(i)
    return out

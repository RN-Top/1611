"""Standard spelling rules for names.

Applied after the sound-by-sound pass, so
every name follows the same conventions.

Modern style follows the Academy of the
Hebrew Language's practice for foreign
names (full spelling):
1. V or W inside a word is written וו
   (one ו after a vav already written).
2. The "ay" sound (ay, ai, ei, ey) is יי.
3. V at the end of a word is ב (Steve).
4. A silent final e makes the vowel before
   it long: Steve סטיב, Grace גרייס,
   Mike מייק, Rose רוז.

Hebraic style, for names that come from
Hebrew, writes every V as ב (Yaakov,
Rivka), as Hebrew itself does.
"""

DIPHTHONGS = {"ay", "ai", "ei", "ey", "ae"}


def _is_vowel(src):
    return src[:1] in "aeiou"


def _last_sounded(segs):
    """Index of the last chunk that has
    Hebrew letters (skips silent final e).
    """
    for k in range(len(segs) - 1, -1, -1):
        if segs[k][1]:
            return k
    return -1


# Long vowels before a silent final e
LONG_MODERN = {"a": "יי", "e": "י", "i": "יי",
               "o": "ו", "u": "ו"}
LONG_HEBRAIC = {"a": "", "e": "י", "i": "י",
                "o": "ו", "u": "ו"}


def _silent_e(out, style):
    """Kate, Steve, Mike, Rose, June."""
    if len(out) < 3:
        return
    end, cons, vow = out[-1], out[-2], out[-3]
    if end != ("e", "") or _is_vowel(cons[0]):
        return
    if vow[0] not in "aeiou" or len(vow[0]) != 1:
        return
    table = LONG_MODERN if style == "modern" else LONG_HEBRAIC
    lead = "א" if len(out) == 3 else ""
    out[-3] = (vow[0], lead + table[vow[0]])


def apply(segs, style):
    """segs: [(english, hebrew), ...]"""
    out = list(segs)
    _silent_e(out, style)
    last = _last_sounded(out)
    for k, (src, heb) in enumerate(out):
        if src == "v" and style == "hebraic":
            out[k] = (src, "ב")
            continue
        if src in ("v", "w") and style == "modern":
            if k == last and src == "v":
                out[k] = (src, "ב")
            elif 0 < k < last:
                before = out[k - 1][1]
                out[k] = (
                    src, "ו" if before.endswith("ו") else "וו"
                )
            continue
        if style != "modern":
            continue
        if src in DIPHTHONGS:
            lead = "א" if k == 0 else ""
            out[k] = (src, lead + "יי")
    return out

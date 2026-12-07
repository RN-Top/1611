"""English letters as numbers: a MODERN
method, not a traditional one.

A=1, B=2 ... Z=26 ("simple English").
No ancient or rabbinic writer used it:
English did not exist when gematria and
isopsephy began. The app always labels
it as modern.
"""

ORDER = "abcdefghijklmnopqrstuvwxyz"
VALUES = {c: i + 1 for i, c in enumerate(ORDER)}

LABEL = "English A=1 (modern method)"


def letters(text):
    return "".join(
        c for c in (text or "").lower()
        if c in VALUES
    )


def value(text):
    return sum(VALUES[c] for c in letters(text))


def steps(text):
    """[(letter, value), ...] for showing
    the sum."""
    return [(c.upper(), VALUES[c])
            for c in letters(text)]

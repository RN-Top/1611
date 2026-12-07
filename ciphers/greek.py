"""Greek letters as numbers (isopsephy,
the Milesian system used in New Testament
times).

Accents and breathings are removed.
Final sigma counts as sigma. The old
letters stigma, koppa and sampi keep
their number values.
"""

import unicodedata

VALUES = {
    "α": 1, "β": 2, "γ": 3, "δ": 4, "ε": 5,
    "ϛ": 6, "ζ": 7, "η": 8, "θ": 9,
    "ι": 10, "κ": 20, "λ": 30, "μ": 40,
    "ν": 50, "ξ": 60, "ο": 70, "π": 80,
    "ϟ": 90, "ρ": 100, "σ": 200, "τ": 300,
    "υ": 400, "φ": 500, "χ": 600, "ψ": 700,
    "ω": 800, "ϡ": 900,
}

SAME = {"ς": "σ", "ϲ": "σ", "ϙ": "ϟ"}

NAMES = {
    "α": "alpha", "β": "beta", "γ": "gamma",
    "δ": "delta", "ε": "epsilon",
    "ϛ": "stigma", "ζ": "zeta", "η": "eta",
    "θ": "theta", "ι": "iota", "κ": "kappa",
    "λ": "lambda", "μ": "mu", "ν": "nu",
    "ξ": "xi", "ο": "omicron", "π": "pi",
    "ϟ": "koppa", "ρ": "rho", "σ": "sigma",
    "τ": "tau", "υ": "upsilon", "φ": "phi",
    "χ": "chi", "ψ": "psi", "ω": "omega",
    "ϡ": "sampi",
}


def base(c):
    c = c.lower()
    return SAME.get(c, c)


def letters(text):
    """Only the Greek letters, lower case,
    accents removed."""
    out = []
    norm = unicodedata.normalize("NFD", text or "")
    for c in norm:
        if base(c) in VALUES:
            out.append(c.lower())
    return "".join(out)


def value(text):
    """Isopsephy total of a Greek text."""
    return sum(
        VALUES[base(c)] for c in letters(text)
    )


def is_greek(text):
    return bool(letters(text))

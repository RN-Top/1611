"""Builds the data files in data/bible
and data/strongs. Run once on a computer
(not needed on the live app):

    python tools/build_data.py SRC

SRC is a folder holding three public
git repositories:
  SRC/sm  scrollmapper/bible_databases
          (sources/en/KJV/KJV-osis.json,
          the CrossWire KJV with Strong's)
  SRC/mh  openscriptures/morphhb
          (wlc/*.xml, the Hebrew Bible)
  SRC/st  openscriptures/strongs
          (Strong's dictionaries)

Old Testament: each Hebrew word of the
Westminster Leningrad Codex is tied to
the King James words that carry its
Strong's number.
New Testament: the Greek words come with
the KJV file itself (Textus Receptus).
"""

import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.books import BOOKS  # noqa: E402

OUT = ROOT / "data"
NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

# ---------- King James text ----------


def _nums(lemma):
    """'strong:H0853 strong:H01254' -> [853, 1254]"""
    found = re.findall(r"strong:[HG]0*(\d+)", lemma or "")
    return [int(n) for n in found]


def _tr(lemma):
    """Greek words of the Textus Receptus."""
    return re.findall(r"lemma\.TR:(\S+)", lemma or "")


def _text(el):
    return "".join(el.itertext())


def kjv_tokens(raw):
    """One verse of OSIS -> tokens.
    A token is plain text (a str) or
    [text, flag, nums, words, src].
    flag: '' plain, 'i' added word (italic),
    'd' divine name (LORD), 't' title.
    """
    root = ET.fromstring(
        "<r>" + raw.replace("&", "&amp;") + "</r>"
    )
    out = []

    def add_text(s):
        if not s:
            return
        if out and isinstance(out[-1], str):
            out[-1] += s
        else:
            out.append(s)

    def walk(el, flag):
        tag = el.tag
        if tag == "note":
            add_text(el.tail)
            return
        if tag == "milestone":
            if el.get("marker") == "¶":
                add_text("¶ ")
            add_text(el.tail)
            return
        if tag == "w":
            text = _text(el)
            f = flag
            if el.find("divineName") is not None:
                f = f or "d"
            src = el.get("src", "")
            out.append([
                text, f, _nums(el.get("lemma")),
                _tr(el.get("lemma")), src,
            ])
            add_text(el.tail)
            return
        new = flag
        if tag == "transChange":
            new = "i"
            # Added words: printed in italics
            if el.text:
                out.append([el.text, "i", [], [], ""])
            for child in el:
                walk(child, new)
            add_text(el.tail)
            return
        elif tag == "title":
            new = "t"
        add_text(el.text if tag != "r" else el.text)
        for child in el:
            walk(child, new)
        if tag != "r":
            add_text(el.tail)

    walk(root, "")
    return out


def load_kjv(src):
    path = src / "sm/sources/en/KJV/KJV-osis.json"
    data = json.loads(path.read_text("utf-8"))
    books = {}
    for (name, osis, _), b in zip(BOOKS, data["books"]):
        rows = []
        for ch in b["chapters"]:
            for v in ch["verses"]:
                rows.append([
                    ch["chapter"], v["verse"],
                    kjv_tokens(v["text"]),
                ])
        books[name] = rows
    return books

# ---------- Hebrew Bible ----------


def _main_num(lemma):
    """'c/d/776' -> 776, '1254 a' -> 1254"""
    best = None
    for part in (lemma or "").split("/"):
        m = re.match(r"\s*(\d+)", part)
        if m:
            best = int(m.group(1))
    return best


def load_wlc(src, osis):
    """{(chapter, verse) in KJV numbering:
    [(word, num), ...]}"""
    path = src / f"mh/wlc/{osis}.xml"
    tree = ET.parse(path)
    out = defaultdict(list)
    for v in tree.iter(NS + "verse"):
        _, c, n = v.get("osisID").split(".")
        ref = (int(c), int(n))
        for note in v.findall(NS + "note"):
            t = (note.text or "").strip()
            if t.startswith("KJV:"):
                p = t[4:].split(".")
                ref = (int(p[1]), int(re.match(
                    r"\d+", p[2]).group()))
        for w in v.findall(NS + "w"):
            word = _text(w).replace("/", "")
            out[ref].append(
                (word, _main_num(w.get("lemma")))
            )
    return out


def align_ot(tokens, hebrew):
    """Gives each Hebrew word to the first
    KJV token that carries its number.
    Words no token carries are added as
    hidden tokens, so the verse total
    still counts them.
    """
    slots = []
    for t in tokens:
        if isinstance(t, list):
            t[3] = []
            for n in t[2]:
                slots.append([n, t])
    hidden = []
    for word, num in hebrew:
        home = None
        for s in slots:
            if s[0] == num and s[1] is not None:
                home = s[1]
                s[1] = None
                break
        if home is None:
            hidden.append(["", "h", [num or 0], [word], ""])
        else:
            home[3].append(word)
    return tokens + hidden


def nt_dedupe(tokens):
    """A Greek word split over two English
    words (src="22" twice) counts once."""
    seen = set()
    for t in tokens:
        if not isinstance(t, list):
            continue
        srcs = t[4].split()
        if srcs and all(s in seen for s in srcs):
            t[3] = []
        seen.update(srcs)
        if t[0] == "":
            t[1] = "h"
        if 5516 in t[2] and t[3]:
            # chi xi stigma = 666; the last
            # letter is stigma, not sigma
            t[3] = ["χξϛ"]
    return tokens

def nt_order(tokens):
    """The Greek words in the order of the
    Greek text (by their src numbers)."""
    placed, loose = {}, []
    for t in tokens:
        if not isinstance(t, list) or not t[3]:
            continue
        srcs = [int(x) for x in t[4].split()
                if x.isdigit()]
        if len(srcs) == len(t[3]):
            for n, w in zip(srcs, t[3]):
                placed.setdefault(n, w)
        else:
            loose.extend(t[3])
    return [placed[n] for n in sorted(placed)] + loose


# ---------- Strong's dictionaries ----------


def _js_json(path):
    text = path.read_text("utf-8")
    start = text.index("{")
    end = text.rindex("}")
    return json.loads(text[start:end + 1])


def _short(s, n=170):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    s = s.replace("{", "").replace("}", "")
    if len(s) > n:
        s = s[:n].rsplit(" ", 1)[0] + "…"
    return s


def load_strongs(src, lang):
    if lang == "H":
        p = src / "st/hebrew/strongs-hebrew-dictionary.js"
    else:
        p = src / "st/greek/strongs-greek-dictionary.js"
    raw = _js_json(p)
    out = {}
    for key, e in raw.items():
        num = int(key[1:])
        out[num] = [
            e.get("lemma", ""),
            e.get("xlit") or e.get("translit", ""),
            _short(e.get("strongs_def")),
            _short(e.get("kjv_def")),
        ]
    return out

# ---------- Write ----------


def pack(rows):
    """Drops the src field to save space."""
    for r in rows:
        r[2] = [
            t if isinstance(t, str) else t[:4]
            for t in r[2]
        ]
    return rows


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(
        obj, ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    with gzip.open(path, "wb", compresslevel=9) as f:
        f.write(raw)
    print(path.name, len(raw) // 1024, "KB raw")


def main(src):
    src = Path(src)
    books = load_kjv(src)
    ot, nt = {}, {}
    missing = 0
    for i, (name, osis, _) in enumerate(BOOKS):
        rows = books[name]
        if i < 39:
            heb = load_wlc(src, osis)
            for r in rows:
                words = heb.get((r[0], r[1]), [])
                if not words:
                    missing += 1
                r[2] = align_ot(r[2], words)
                # the Hebrew words in their own order
                r.append([w for w, _ in words])
            ot[name] = pack(rows)
        else:
            for r in rows:
                r[2] = nt_dedupe(r[2])
                r.append(nt_order(r[2]))
            nt[name] = pack(rows)
    print("OT verses with no Hebrew:", missing)
    write(OUT / "bible/ot.json.gz", ot)
    write(OUT / "bible/nt.json.gz", nt)
    write(OUT / "strongs/hebrew.json.gz",
          load_strongs(src, "H"))
    write(OUT / "strongs/greek.json.gz",
          load_strongs(src, "G"))


if __name__ == "__main__":
    main(sys.argv[1])

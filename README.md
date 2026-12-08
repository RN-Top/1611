# The 1611 Oracle

A sister app to the
[Gematria Oracle](https://gemantria.streamlit.app)
([RN-Top/Gemantria](https://github.com/RN-Top/Gemantria)).

Type a name, a word or a verse. The app finds
its number, shows you the King James verses
that share it, and writes a short reading.

The English you see is always the King James
Version, word for word. But the numbers come
from the real Hebrew (Old Testament) and Greek
(New Testament) words behind each English word,
linked by their Strong's numbers. An English
letter count (A=1, B=2 …) is shown as an extra,
clearly marked as a modern method.

It is a tool for study and reflection, not
fortune-telling. The app does all the math
itself, every verse comes from the King James
text in this repository, and it says plainly
when a match is the kind chance makes. It never
ties a living person to 666 or the beast.

## What is gematria?

Hebrew and Greek had no separate digits. Their
letters doubled as numbers: in Hebrew, א (alef)
is 1, ב (bet) 2, up to י (yod) 10, then tens to
ק (qof) 100 and hundreds to ת (tav) 400. In
Greek, α (alpha) is 1 and ω (omega) 800. So
every word is also a number, and two words with
the same number were thought to share
something.

- **The name.** "Gematria" most likely comes
  from the Greek *geometria* (measuring). The
  Greek practice is called *isopsephy* ("equal
  pebbles").
- **The ancient world.** Counting a word's
  letters was common in Greek and Roman times:
  a wall in Pompeii reads "I love her whose
  number is 545."
- **The rabbis.** The Talmud (Nedarim 32a)
  notes that Abraham took 318 men to rescue Lot
  (Genesis 14:14) and that his steward Eliezer's
  name also counts to 318. The Mishnah (Pirkei
  Avot 3:18) calls such counting a "dessert of
  wisdom": sweet, but not the main meal.
- **The New Testament.** Revelation 13:18 asks
  the reader to "count the number of the beast"
  (666): the same practice, in Greek.
- **The early Christians.** An early Christian
  part of the Sibylline Oracles turns the name
  Jesus (Ἰησοῦς = 888) into a number riddle, and
  Irenaeus (around 180 AD) discussed names that
  count to 666 while warning against guessing.
- **Four senses.** Christian readers from the
  early church to the Reformation read
  scripture in four senses: the literal, the
  allegorical, the moral and the anagogical
  (the hope to come). The app's readings walk
  through all four, the way the Gematria
  Oracle walks through the Jewish Pardes.

## The King James Bible

- **1604.** At the Hampton Court Conference,
  King James I of England agreed to a new
  translation of the Bible for the Church of
  England.
- **The translators.** About 47 scholars, in
  six companies meeting at Westminster, Oxford
  and Cambridge, each took a share of the
  books. Their drafts were then reviewed
  together.
- **Their sources.** They worked from the
  Hebrew Masoretic text (as printed in the
  Rabbinic Bibles of Daniel Bomberg in Venice)
  and the Greek New Testament in the printed
  editions of Erasmus, Stephanus and Beza, the
  text later called the *Textus Receptus*.
  Their rules told them to follow the Bishops'
  Bible where they could, and they drew
  heavily on earlier English work, above all
  William Tyndale's, as well as the Coverdale
  and Geneva Bibles.
- **1611.** The first edition was printed in
  London by Robert Barker, the King's Printer,
  in a large black-letter type. Words the
  translators added for sense were set in a
  lighter type, which is why they appear in
  *italics* in later printings, and in this
  app.
- **1769.** Benjamin Blayney of Oxford
  produced the standard edition, with modern
  spelling and corrected printing errors. This
  is the King James almost everyone reads
  today, and the text this app shows. The
  translation is the same as 1611; the spelling
  is newer ("sonne" became "son").
- **Strong's numbers.** In 1890 James Strong
  published his *Exhaustive Concordance*, which
  gives every Hebrew and Greek word of the Bible
  a number and lists every place the King James
  uses it. Those numbers are how this app ties
  each English word to the original word behind
  it.

## Using the app

1. Open **Your Reading** and type a name, a
   word, or a verse such as `John 3:16`. Add a
   question if you like.
2. See the number and how it was made. If an
   English word stands for more than one Hebrew
   or Greek word, choose which one.
3. Tap **Open the Book** for the reading.
4. Under every reading, and at the bottom of
   every tab, tap **Save as picture** (PNG, in
   the look you are using) or **Save as
   text**.
5. Unfold **What Shares Your Number** for the
   Bible words, dictionary words and whole
   verses with the same number.

## The tabs

| Tab | What it does | Main file |
|---|---|---|
| Your Reading | Name, word or verse → number → reading in the four senses | `views/reading_page.py` |
| Any Name | Name to number, number to words and verses, or Two Names side by side with a reading | `views/name_page.py`, `views/pair_page.py` |
| Bible Numbers | Every number the King James writes out, in all 66 books: where it is written, the names and words that count to it, a reading, and verses that count themselves | `views/numbers_page.py`, `bible/numbers.py` |
| Counting | Any verse, chapter, book, or group (Torah, Gospels, Prophets, Old or New Testament, Whole Bible): word and letter counts, sevens, twin verses, mirrors (palindrome words, letters and numbers), alphabet poems, hidden words by letter skips, and two words hidden close together, each set beside what chance would give | `views/counting_page.py`, `bible/patterns.py` |
| 666 | Revelation 13:18 and its Greek letters, readings from history, the Bible words of 666, why so many things reach it | `views/beast_page.py` |
| Signs | Today's news by theme: key words counted through the King James, a verse for each word, Numbers of the Day, and readings for stories that reach your number | `views/signs_page.py`, `views/signs_count.py` |
| Scripture Codes | Famous number and letter patterns, each marked with where the idea comes from | `views/codes_page.py` |
| How It Works | Instructions, methods, limits, sources | `views/about_page.py` |

## How the counting works

- **Old Testament:** each Hebrew word of the
  Westminster Leningrad Codex is counted as it
  is spelled (letters only, vowel points left
  out; final letters count like plain ones).
- **New Testament:** each Greek word of the
  Textus Receptus is counted (isopsephy).
- **A typed English word:** the Hebrew or Greek
  word the King James translators rendered
  with it, in its dictionary form (Strong's
  headword).
- **Other names:** spelled in Hebrew letters
  the modern Israeli way (the same rules as the
  Gematria Oracle).
- **A verse:** the sum of all its original
  words, including small ones the English
  leaves out. Genesis 1:1 counts to 2701.

## Folders

```
app.py           the page: title and eight tabs
ciphers/         Hebrew, Greek and English letter values
bible/           loading, counting and searching the Bible
translit/        English → Hebrew spelling (from the Gematria Oracle)
api/             the Claude API: readings and news search
data/            book names, card texts, and the packed data
  bible/         King James + Hebrew/Greek words (ot, nt)
  strongs/       Strong's Hebrew and Greek dictionaries
views/           one file per tab, plus shared pieces
styles/          Matrix mode, the 1611 page look (CSS), HTML pieces
save/            a reading as a picture (PNG) or text file
assets/fonts/    fonts for the pictures (SIL Open Font License)
tests/           checks for the numbers, the text and every tab
tools/           rebuilds the packed data from the sources
.streamlit/      theme (always light)
```

## Settings (Streamlit secrets)

```
ANTHROPIC_API_KEY = "sk-ant-..."
```

Needed for readings and the Signs news search
(up to 6 web searches a run). Optional:
`ANTHROPIC_MODEL`. Never put the key in GitHub.

## Run and test

```
pip install -r requirements.txt
streamlit run app.py
python -m tests.test_core
python -m tests.test_pages
```

## Sources and licenses

- **King James Version** (1769 text): public
  domain (in the United Kingdom the Crown holds
  printing rights).
- **King James words tied to Strong's numbers**
  and the Greek words of the Textus Receptus:
  the CrossWire Bible Society KJV module (Old
  Testament tags from The Bible Foundation, New
  Testament from CrossWire's KJV2003 project),
  via github.com/scrollmapper/bible_databases.
  Distributed under the GNU GPL.
- **Hebrew Bible:** the Westminster Leningrad
  Codex (public domain), with Strong's links
  from the Open Scriptures Hebrew Bible,
  github.com/openscriptures/morphhb (CC BY 4.0).
- **Strong's dictionaries** (1890, public
  domain), digital edition by Open Scriptures,
  github.com/openscriptures/strongs (CC BY-SA).
- **Hebrew of each verse:** linked to
  [Sefaria](https://www.sefaria.org).

`tools/build_data.py` rebuilds `data/bible` and
`data/strongs` from those three repositories.

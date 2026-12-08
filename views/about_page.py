"""The How It Works tab: instructions,
methods, sources and honest limits."""

from styles import render as R
from views.common import show
from views.save_bar import save_doc
from save.sheets import notes_doc
from save.sheets import plain_list

USE = [
    ("Your Reading", "Type a name, a word, or a"
     " verse (like John 3:16). Add a question if"
     " you like. The app finds the number and"
     " what shares it, then tap Open the Book for"
     " a reading. Under every reading, and at"
     " the bottom of every tab, you can save"
     " the page as a picture or a text file."),
    ("Any Name", "Name to number, number to"
     " words, or Two Names: two names side by"
     " side, what they share, what they count"
     " to together, and a reading of the"
     " pair."),
    ("Bible Numbers", "Every number the King"
     " James writes out, in all 66 books (\"six"
     " hundred threescore and six\", \"an hundred"
     " and fifty and three\"). Pick a famous"
     " number, any number, or a book. See every"
     " verse that writes it, the Bible names and"
     " words that count to it (the way 666 leads"
     " to Nero), and a reading. At the bottom:"
     " verses that state a number and hold a"
     " word worth it, set beside chance."),
    ("Counting", "Type a verse, chapter, book,"
     " or a group: Torah, Gospels, Prophets, Old"
     " Testament, New Testament, or Whole Bible."
     " You can also look for two words hidden"
     " close together. The app counts its words and"
     " letters, tests the sevens, finds twin"
     " verses, mirrors (words and numbers that"
     " read the same both ways), alphabet poems,"
     " and hidden words spelled by every n-th"
     " letter. Every find is set beside what"
     " chance alone would give."),
    ("666", "Revelation 13:18, the Greek letters"
     " behind it, and what history made of it."),
    ("Signs", "Only today's news (by the date"
     " on your phone or computer), searched"
     " across every region of the world and"
     " every kind of story. Pick a theme or"
     " topic. The app"
     " counts each story's key words the King"
     " James way, shows the verse for each word,"
     " finds the Numbers of the Day, and marks"
     " stories that reach your number, with a"
     " reading for each. Uses web searches on"
     " the owner's API key."),
    ("Scripture Codes", "Famous number and letter"
     " patterns, each marked with where the idea"
     " comes from."),
]

HOW = [
    "<b>The words.</b> Every English word of"
    " the King James is tied to the Hebrew or"
    " Greek word behind it by its Strong's"
    " number, the numbering James Strong gave"
    " every original word in his concordance"
    " of 1890.",
    "<b>Old Testament.</b> The app counts the"
    " Hebrew words as they are spelled in the"
    " Westminster Leningrad Codex, letters"
    " only (vowel points left out), the way"
    " gematria has always been counted. Alef"
    " is 1, Bet 2 … Tav 400. Final letters"
    " count the same as their plain forms.",
    "<b>New Testament.</b> The app counts the"
    " Greek words of the Textus Receptus, the"
    " Greek text the King James translators"
    " worked from. Alpha is 1 … omega 800"
    " (isopsephy).",
    "<b>Names and words.</b> If you type an"
    " English word the King James uses, the"
    " app counts the Hebrew or Greek word the"
    " translators rendered with it, in its"
    " dictionary form (Strong's headword). If"
    " it has more than one, you can choose."
    " Other names are spelled in Hebrew"
    " letters the modern Israeli way.",
    "<b>Verses.</b> A verse counts as the sum"
    " of all its original words, including"
    " small words the English leaves out.",
    "<b>English letters.</b> A=1 … Z=26 is"
    " shown as an extra. It is a modern"
    " method: no ancient writer counted"
    " English.",
    "<b>The reading.</b> Claude writes it from"
    " what the app found, using the four"
    " senses of scripture: the letter, the"
    " figure, the walk, and the hope. The app"
    " does all the math; the AI never counts."
    " Verses are always shown from the app's"
    " own King James text, word for word.",
]

LIMITS = [
    "Readings are for reflection, not"
    " prophecy.",
    "Many numbers match by chance. A match is"
    " a reason to read a verse, not proof of"
    " anything.",
    "The app never ties a living person to"
    " 666 or the beast.",
    "Hidden-word searches find almost any"
    " short word in a long passage. That is why"
    " the Counting tab always shows what chance"
    " would give.",
    "The King James text here is the 1769"
    " Oxford edition, the one printed today;"
    " the 1611 first edition used older"
    " spellings.",
    "Some Hebrew words are linked to the"
    " nearest English word by number, so a"
    " small word may sit beside its"
    " neighbor. Verse totals always count"
    " every word.",
]

SOURCES = [
    "King James Version (1769 text) with"
    " Strong's numbers: the CrossWire Bible"
    " Society KJV module, via"
    " github.com/scrollmapper/bible_databases.",
    "Hebrew Bible: Westminster Leningrad"
    " Codex (public domain) with Strong's"
    " links from the Open Scriptures Hebrew"
    " Bible, github.com/openscriptures/morphhb.",
    "Strong's Hebrew and Greek dictionaries"
    " (1890, public domain), digital edition"
    " from github.com/openscriptures/strongs.",
    "Hebrew of each Old Testament verse:"
    " linked to Sefaria (sefaria.org).",
]


def _list(items):
    return "<ul>" + "".join(
        f"<li>{i}</li>" for i in items
    ) + "</ul>"


def run():
    show(R.section("How to Use It"))
    show(_list([f"<b>{a}.</b> {b}" for a, b in USE]))
    show(R.section("How the Counting Works"))
    for p in HOW:
        show(f"<p>{p}</p>")
    show(R.section("Honest Limits"))
    show(_list(LIMITS))
    show(R.section("Sources"))
    show(_list(SOURCES))
    show(R.note(
        "A sister to the Gematria Oracle"
        " (gemantria.streamlit.app)."
    ))
    save_doc(notes_doc("How It Works", [
        ("How to Use It",
         [f"{a}. {b}" for a, b in USE]),
        ("How the Counting Works", plain_list(HOW)),
        ("Honest Limits", LIMITS),
        ("Sources", SOURCES),
    ]), "page|about")
    show(R.ornament())

"""Runs every tab with a stand-in for
Streamlit. Run from the repo root:

    python -m tests.test_pages
"""

import importlib
import sys

from tests import fake_st


def fresh(secrets=None, press=()):
    """New fake Streamlit; reload the views
    so they use it."""
    st = fake_st.make(secrets, press)
    for name in list(sys.modules):
        if name.startswith(("views", "styles.loader")):
            del sys.modules[name]
    return st


def run_tab(module, st):
    mod = importlib.import_module(module)
    mod.run()
    return "".join(st.shown)


def test_app_loads():
    st = fresh()
    importlib.import_module("app")
    html = "".join(st.shown)
    assert "1611" in html
    del sys.modules["app"]


def test_reading_words():
    st = fresh()
    st.session_state["phrase"] = "David"
    html = run_tab("views.reading_page", st)
    assert 'class="seal-num">14<' in html
    assert "ANTHROPIC_API_KEY" in html


def test_reading_verse():
    st = fresh()
    st.session_state["phrase"] = "Genesis 1:1"
    html = run_tab("views.reading_page", st)
    assert ">2701<" in html
    assert "In the beginning" in html


def test_reading_choice():
    st = fresh()
    st.session_state["phrase"] = "love"
    html = run_tab("views.reading_page", st)
    assert "G26" in html and "H157" in html


def test_reading_666_note():
    st = fresh()
    st.session_state["phrase"] = "666"
    html = run_tab("views.reading_page", st)
    assert "says nothing about any person" in html


def test_any_name():
    st = fresh()
    st.session_state["any_name"] = "Erin Rae"
    html = run_tab("views.name_page", st)
    assert "seal-num" in html
    st = fresh()
    st.session_state["any_way"] = "Number to words"
    html = run_tab("views.name_page", st)
    assert "יהוה" in html or "H3068" in html


def test_two_names():
    st = fresh()
    st.session_state["any_way"] = "Two names"
    st.session_state["pair_a"] = "David"
    st.session_state["pair_b"] = "Ruth"
    html = run_tab("views.name_page", st)
    assert 'class="pair-num">14<' in html
    assert "Together" in html
    assert "ANTHROPIC_API_KEY" in html


def test_signs():
    st = fresh(secrets={"ANTHROPIC_API_KEY": "x"},
               press={"signs_go"})
    st.session_state["signs_watch"] = 14
    import views.signs_page as SP
    story = {"headline": "Storm at sea",
             "url": "https://x.org/a",
             "source": "X", "date": "today",
             "summary": "A storm.",
             "key_words": ["storm", "sea",
                           "David", "zzz"]}
    two = dict(story, url="https://x.org/b",
               key_words=["sea", "bread"])
    day = SP.today().isoformat()
    story["date"] = day
    two["date"] = day
    SP.find_news = lambda *a, **k: (
        [dict(story), dict(two)], [])
    SP.run()
    html = "".join(st.shown)
    assert "Numbers of the Day" in html
    assert "Signs of 14" in html
    assert "not in the King James" in html
    assert "in 2 stories" in html
    assert "[download:Save as picture]" in html


def test_save_everywhere():
    """Every tab ends with save buttons,
    and every picture is a real PNG."""
    cases = [
        ("views.reading_page", {"phrase": "David"}),
        ("views.reading_page",
         {"phrase": "John 3:16"}),
        ("views.name_page", {"any_name": "Ruth"}),
        ("views.name_page",
         {"any_way": "Number to words"}),
        ("views.name_page",
         {"any_way": "Two names",
          "pair_a": "Erin", "pair_b": "David"}),
        ("views.beast_page", {}),
        ("views.codes_page", {}),
        ("views.about_page", {}),
    ]
    for mod, state in cases:
        st = fresh()
        st.session_state.update(state)
        html = run_tab(mod, st)
        assert "[download:Save as picture]" in html, mod
        assert "[download:Save as text]" in html, mod
        png = st.saved[0][1]
        assert png[:4] == b"\x89PNG", mod
        assert st.saved[1][1], mod


def test_counting():
    for passage in ("Genesis 1", "Psalm 119",
                    "John 1:1-14"):
        st = fresh()
        st.session_state["count_text"] = passage
        st.session_state["count_skip"] = 200
        st.session_state["count_word"] = "light"
        html = run_tab("views.counting_page", st)
        assert "Twin Verses" in html, passage
        assert "Mirrors" in html, passage
        assert "Hidden Words" in html, passage
        assert "chance" in html, passage
        assert "[download:Save as picture]" in html
    st = fresh()
    st.session_state["count_text"] = "Psalm 119"
    html = run_tab("views.counting_page", st)
    assert "22 of 22 Hebrew" in html
    st = fresh()
    st.session_state.update(
        count_text="Torah", count_skip=50,
        count_w1="Messiah", count_w2="David",
        count_word="shalom")
    html = run_tab("views.counting_page", st)
    assert "close pairs" in html
    assert "Torah" in html
    st = fresh()
    st.session_state.update(
        count_text="Whole Bible", count_skip=20)
    html = run_tab("views.counting_page", st)
    assert "Old Testament (Hebrew)" in html
    assert "New Testament (Greek)" in html
    st = fresh()
    st.session_state["count_text"] = "Nowhere 9"
    html = run_tab("views.counting_page", st)
    assert "not found" in html


def test_bible_numbers():
    st = fresh()
    html = run_tab("views.numbers_page", st)
    assert "hit\">threescore<" in html
    assert "Verses That Count Themselves" in html
    assert "[download:Save as picture]" in html
    st = fresh()
    st.session_state["num_way"] = "By book"
    st.session_state["num_book"] = "John"
    html = run_tab("views.numbers_page", st)
    assert "Names That Count to It" in html
    st = fresh()
    st.session_state["num_way"] = "All numbers"
    st.session_state["num_all"] = 153
    html = run_tab("views.numbers_page", st)
    assert "hit\">fifty<" in html


def test_other_tabs():
    for mod in ("views.beast_page",
                "views.codes_page",
                "views.signs_page",
                "views.about_page"):
        st = fresh()
        html = run_tab(mod, st)
        assert len(html) > 100, mod
    st = fresh()
    html = run_tab("views.beast_page", st)
    assert "χξϛ" in html
    st = fresh()
    html = run_tab("views.codes_page", st)
    for n in ("2701", "318", "358", "888",
              "153", "בבל"):
        assert n in html, n


def test_reading_with_fake_api():
    """The key verse is drawn from the app's
    own text, whatever the AI sends."""
    import api.interpret as I
    st = fresh(secrets={"ANTHROPIC_API_KEY": "x"},
               press={"read_open"})
    fake = {
        "title": "T", "opening": "Hello.",
        "key_ref": "Not a real verse 9:99",
        "literal": "a", "allegorical": "b",
        "moral": "c", "anagogical": "d",
        "counsel": "e",
    }
    real = I.reading
    import views.reading_view as RV
    RV.reading = lambda *a, **k: I.clean(dict(fake))
    st.session_state["phrase"] = "David"
    try:
        RV_html = run_tab("views.reading_page", st)
    finally:
        I.reading = real
    assert "The Letter" in RV_html
    assert "[download:Save as picture]" in RV_html
    assert "[download:Save as text]" in RV_html
    png = st.saved[0][1]
    assert png[:4] == b"\x89PNG"
    text = st.saved[1][1].decode("utf-8")
    assert "For: David" in text


def main():
    tests = [v for k, v in globals().items()
             if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(len(tests), "page tests passed")


if __name__ == "__main__":
    main()

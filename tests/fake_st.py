"""A tiny stand-in for Streamlit, so the
tabs can be run in tests without a
browser. It records what would be shown.
"""

import sys
import types
from contextlib import contextmanager


# cached results, kept across fake runs
KEPT = {}


class State(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e

    def __setattr__(self, k, v):
        self[k] = v


def make(secrets=None, press=()):
    st = types.ModuleType("streamlit")
    st.shown = []
    st.session_state = State()
    st.secrets = secrets or {}
    st.query_params = {}
    st.context = types.SimpleNamespace(
        timezone="America/New_York")

    def markdown(html, **_):
        st.shown.append(html)

    def _value(key, default):
        if key and key in st.session_state:
            return st.session_state[key]
        if key:
            st.session_state[key] = default
        return default

    def text_input(label, key=None, **_):
        return _value(key, "")

    def number_input(label, key=None, value=0, **_):
        return _value(key, value)

    def toggle(label, value=False, key=None, **_):
        return _value(key, value)

    def radio(label, options, key=None, **_):
        return _value(key, options[0])

    def selectbox(label, options, key=None, **kw):
        fmt = kw.get("format_func")
        if fmt:
            for o in options:
                st.shown.append(str(fmt(o)))
        return _value(key, options[0])

    def button(label, key=None, **_):
        return key in press

    @contextmanager
    def box(*a, **k):
        yield st

    def tabs(names):
        return [box() for _ in names]

    def cache_resource(**_):
        def wrap(f):
            def inner(*a):
                key = (f.__module__, f.__name__, a)
                if key not in KEPT:
                    KEPT[key] = f(*a)
                return KEPT[key]
            return inner
        return wrap

    st.markdown = markdown
    st.text_input = text_input
    st.number_input = number_input
    st.radio = radio
    st.toggle = toggle
    st.selectbox = selectbox
    st.button = button
    def columns(n):
        k = n if isinstance(n, int) else len(n)
        return [box() for _ in range(k)]

    def download_button(label, data=None, **_):
        st.shown.append(f"[download:{label}]")
        st.saved.append((label, data, _))
        return False

    def cache_data(**_):
        return lambda f: f

    st.saved = []
    st.columns = columns
    st.download_button = download_button
    st.cache_data = cache_data
    st.expander = box
    st.container = box
    st.spinner = box
    st.tabs = tabs
    st.cache_resource = cache_resource
    st.error = markdown
    st.set_page_config = lambda **k: None
    sys.modules["streamlit"] = st
    return st

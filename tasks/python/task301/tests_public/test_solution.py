import pytest

from src.solution import render_inline


def test_italic_and_bold_basic():
    assert render_inline("*i* and **b**") == "<em>i</em> and <strong>b</strong>"


def test_nested_bold_and_italic():
    assert render_inline("***x***") == "<strong><em>x</em></strong>"
    assert render_inline("**a *b* c**") == "<strong>a <em>b</em> c</strong>"


def test_unmatched_markers_stay_literal():
    assert render_inline("a ** b") == "a ** b"
    assert render_inline("`open") == "`open"
    assert render_inline("[x](y") == "[x](y"
    assert render_inline("[x] (y)") == "[x] (y)"


def test_text_escaping_outside_code():
    assert render_inline("1 < 2 & 3 > 0") == "1 &lt; 2 &amp; 3 &gt; 0"


def test_empty_string_and_plain_text():
    assert render_inline("") == ""
    assert render_inline("plain words") == "plain words"


def test_innermost_single_star_closes_first():
    assert render_inline("**a *b** c*") == "**a <em>b</em><em> c</em>"
    assert render_inline("*a **b* c**") == "<em>a </em><em>b</em> c**"


def test_many_unmatched_brackets_render_in_linear_time():
    import time
    text = "[" * 200000
    started = time.perf_counter()
    assert render_inline(text) == text
    assert time.perf_counter() - started < 1.0
    text = "[a](" * 50000
    started = time.perf_counter()
    assert render_inline(text) == text
    assert time.perf_counter() - started < 1.0
    assert render_inline("[d](/e?x=[1])") == "[d](/e?x=[1])"

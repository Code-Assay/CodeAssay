from src.solution import render_inline


def test_rule07_asterisks_after_an_open_single_marker_close_it_first():
    """Rule 7: if the innermost open marker is '*', the position is read as a single '*' that closes it"""
    assert render_inline("**p *q***") == "<strong>p <em>q</em></strong>"
    assert render_inline("*one**two*") == "<em>one</em><em>two</em>"
    assert render_inline("*a**") == "<em>a</em>*"


def test_rule09_single_asterisks_give_em():
    """Rule 9: em for '*')"""
    assert render_inline("say *hi* now") == "say <em>hi</em> now"
    assert render_inline("*one* *two*") == "<em>one</em> <em>two</em>"


def test_rule13_square_bracket_in_the_url_gives_no_link():
    """Rule 13: and no square bracket in the url"""
    assert render_inline("[go](a[0])") == "[go](a[0])"
    assert render_inline("[go](a]b)") == "[go](a]b)"


def test_rule18_ordinary_text_is_escaped():
    """Rule 18: every other & < > in ordinary text is escaped"""
    assert render_inline("if a<b && b>c") == "if a&lt;b &amp;&amp; b&gt;c"
    assert render_inline("<br> & more") == "&lt;br&gt; &amp; more"


def test_rule20_empty_string_returns_empty_string():
    """Rule 20: an empty string returns ''"""
    assert render_inline("") == ""

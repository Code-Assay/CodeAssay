import pytest

from src.solution import depth_profile, split_outside


def test_worked_examples():
    assert split_outside('f(a, b), "c, d", [e, {f, g}]') == ["f(a, b)", '"c, d"', "[e, {f, g}]"]
    assert depth_profile("a(b)") == [0, 1, 1, 0]


def test_mismatched_and_unclosed_brackets_raise():
    with pytest.raises(ValueError):
        split_outside("(a]")
    with pytest.raises(ValueError):
        split_outside("a)")
    with pytest.raises(ValueError):
        split_outside("(a")
    with pytest.raises(ValueError):
        depth_profile("[a)")


def test_quotes_hide_separators_and_brackets():
    assert split_outside("'(,', \"),\"") == ["'(,'", '"),"']
    assert split_outside("'a\\'b,c', d") == ["'a\\'b,c'", "d"]


def test_multi_character_separator():
    assert split_outside("a::b(c::d)::e", sep="::") == ["a", "b(c::d)", "e"]


def test_custom_brackets_and_quotes():
    assert split_outside("<a,b>,c", brackets="<>") == ["<a,b>", "c"]
    assert split_outside("`a,b`,c", quotes="`") == ["`a,b`", "c"]


def test_nested_separators_kept_inside():
    assert split_outside("f(g(a, b), c), h") == ["f(g(a, b), c)", "h"]


def test_escaped_quote_at_end_leaves_quote_unterminated():
    with pytest.raises(ValueError):
        split_outside("'a\\'")
    with pytest.raises(ValueError):
        split_outside('a, "b\\"')

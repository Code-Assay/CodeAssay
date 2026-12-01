import pytest

from src.solution import expand_braces, glob_expand


def test_no_braces_and_literal_group():
    assert expand_braces("plain.txt") == ["plain.txt"]
    assert expand_braces("{abc}") == ["{abc}"]
    assert expand_braces("") == [""]


def test_multiple_groups_combine_left_to_right():
    assert expand_braces("{a,b}{1,2}") == ["a1", "a2", "b1", "b2"]
    assert expand_braces("{a,b}-{1,2}-{x,y}")[:3] == ["a-1-x", "a-1-y", "a-2-x"]
    assert len(expand_braces("{a,b}-{1,2}-{x,y}")) == 8


def test_empty_alternative_and_duplicates_kept():
    assert expand_braces("a{,b}") == ["a", "ab"]
    assert expand_braces("{x,x}") == ["x", "x"]


def test_range_like_text_that_is_not_a_range():
    assert expand_braces("{a..b}") == ["{a..b}"]
    assert expand_braces("{1..2..3}") == ["{1..2..3}"]
    assert expand_braces("{abc}{1,2}") == ["{abc}1", "{abc}2"]


def test_glob_distinct_results_and_missing_root(tmp_path):
    (tmp_path / "a.py").write_text("x")
    assert glob_expand(str(tmp_path), "{*.py,a.*}") == ["a.py"]
    assert glob_expand(str(tmp_path), "nothing") == []
    with pytest.raises(FileNotFoundError):
        glob_expand(str(tmp_path / "missing"), "*")


def test_alternatives_after_a_nested_group_are_still_split():
    assert expand_braces("{a,{b,c},d}") == ["a", "b", "c", "d"]
    assert expand_braces("{a,{b,{c,d}},e}") == ["a", "b", "c", "d", "e"]


def test_range_grammar_is_ascii_digits_with_optional_minus():
    assert expand_braces("{01..03}") == ["1", "2", "3"]
    assert expand_braces("{-02..0}") == ["-2", "-1", "0"]
    assert expand_braces("{+1..3}") == ["{+1..3}"]
    assert expand_braces("{\u0661..\u0663}") == ["{\u0661..\u0663}"]

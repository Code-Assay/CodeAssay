import pytest

from src.solution import expand_braces, glob_expand


def test_rule09_non_ascii_digits_do_not_make_a_range():
    """Rule 9: followed by ASCII digits"""
    fullwidth = "{\uff11..\uff13}"
    assert expand_braces(fullwidth) == [fullwidth]
    devanagari = "{\u0968..\u096a}"
    assert expand_braces(devanagari) == [devanagari]
    mixed = "{1..\uff13}"
    assert expand_braces(mixed) == [mixed]


def test_rule10_leading_zeros_of_a_range_are_dropped():
    """Rule 10: leading zeros are not preserved, so '{01..03}' gives ['1', '2', '3']"""
    assert expand_braces("{007..009}") == ["7", "8", "9"]
    assert expand_braces("v{08..10}") == ["v8", "v9", "v10"]
    assert expand_braces("{9..011}") == ["9", "10", "11"]


def test_rule11_body_with_a_plus_sign_is_kept_literally():
    """Rule 11: a body like '{+1..3}' is not a range and is kept literally"""
    assert expand_braces("{+2..+4}") == ["{+2..+4}"]
    assert expand_braces("n{1..+3}") == ["n{1..+3}"]
    assert expand_braces("{+5..7}.log") == ["{+5..7}.log"]


def test_rule12_empty_alternative_gives_an_empty_piece():
    """Rule 12: An empty alternative is allowed ('a{,b}' gives ['a', 'ab'])"""
    assert expand_braces("file{.bak,}") == ["file.bak", "file"]
    assert expand_braces("{,pre}fix") == ["fix", "prefix"]
    assert expand_braces("{a,,b}") == ["a", "", "b"]


def test_rule16_repeated_results_are_kept():
    """Rule 16: and duplicates"""
    assert expand_braces("{a,b,a}") == ["a", "b", "a"]
    assert expand_braces("{ab,a{b,c}}") == ["ab", "ab", "ac"]
    assert expand_braces("k{1,1}{0..1}") == ["k10", "k11", "k10", "k11"]


def test_rule18_path_matched_by_several_patterns_is_listed_once(tmp_path):
    """Rule 18: of distinct relative paths"""
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "todo.md").write_text("x")
    (tmp_path / "readme.md").write_text("x")
    assert glob_expand(str(tmp_path), "{*.md,notes/*,*o*}") == ["notes", "notes/todo.md", "readme.md"]
    assert glob_expand(str(tmp_path), "readme.{md,md}") == ["readme.md"]


def test_rule27_missing_root_raises_file_not_found_error(tmp_path):
    """Rule 27: a missing root raises FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        glob_expand(str(tmp_path / "no" / "such" / "dir"), "{a,b}/*.txt")
    (tmp_path / "present").mkdir()
    with pytest.raises(FileNotFoundError):
        glob_expand(str(tmp_path / "absent"), "present")

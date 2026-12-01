import pytest

from src.solution import matches, parse_etags, should_send_304


def test_worked_examples():
    assert parse_etags('W/"a", "b"') == [(True, "a"), (False, "b")]
    assert matches('W/"a"', '"a"', strong=False) is True
    assert matches('W/"a"', '"a"', strong=True) is False
    assert should_send_304("*", '"x"') is True


def test_unquoted_tag_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags("abc")
    with pytest.raises(ValueError):
        parse_etags('"abc')


def test_star_never_matches_missing_representation():
    assert matches("*", None, strong=False) is False
    assert matches('"a"', None, strong=False) is False


def test_weak_comparison_ignores_weakness_on_both_sides():
    assert matches('"a"', 'W/"a"', strong=False) is True
    assert matches('W/"a"', 'W/"a"', strong=False) is True
    assert matches('W/"a"', 'W/"a"', strong=True) is False


def test_list_matches_any_member():
    assert matches('"x", "y", W/"z"', '"z"', strong=False) is True
    assert matches('"x", "y"', '"z"', strong=False) is False


def test_should_send_304_without_header_is_false():
    assert should_send_304(None, '"a"') is False
    assert should_send_304('"a"', '"a"') is True
    assert should_send_304('"b"', '"a"') is False


def test_empty_opaque_tag_is_valid():
    assert parse_etags('""') == [(False, "")]
    assert matches('""', '""', strong=True) is True


def test_strong_match_found_after_a_weak_tag_with_same_opaque():
    assert matches('W/"a", "a"', '"a"', strong=True) is True
    assert should_send_304('W/"a"', '"a"') is True


def test_quoted_star_is_an_ordinary_tag_not_the_wildcard():
    assert matches('"*"', '"x"', strong=False) is False
    assert matches('"*"', '"*"', strong=True) is True
    assert should_send_304('"*"', '"x"') is False

import pytest

from src.solution import matches, parse_etags, should_send_304


def test_strong_comparison_requires_both_strong():
    assert matches('"a"', '"a"', strong=True) is True
    assert matches('"a"', 'W/"a"', strong=True) is False


def test_star_parses_to_single_marker():
    assert parse_etags("*") == [(False, "*")]
    assert parse_etags(" * ") == [(False, "*")]


def test_star_mixed_with_tags_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags('*, "a"')


def test_empty_header_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags("")
    with pytest.raises(ValueError):
        parse_etags("   ")


def test_bad_prefix_and_inner_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_etags('w/"a"')
    with pytest.raises(ValueError):
        parse_etags('"a"b"')


def test_opaque_comparison_is_case_sensitive():
    assert matches('"A"', '"a"', strong=False) is False


def test_stray_quotes_inside_or_around_a_tag_are_malformed():
    for bad in ('"""', '"a""', '"', 123):
        with pytest.raises(ValueError):
            parse_etags(bad)


def test_comma_inside_quotes_is_part_of_the_tag():
    assert parse_etags('"a,b"') == [(False, "a,b")]
    assert parse_etags('W/"a,b", "c"') == [(True, "a,b"), (False, "c")]
    assert matches('"a,b"', '"a,b"', strong=True) is True

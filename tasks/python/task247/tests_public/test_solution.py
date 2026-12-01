import pytest

from src.solution import find_rel, parse_link

PAGES = '<https://x/?page=2>; rel="next", <https://x/?page=9>; rel="last"'


def test_two_links_are_split_on_commas():
    links = parse_link(PAGES)
    assert [l["url"] for l in links] == ["https://x/?page=2", "https://x/?page=9"]
    assert links[0]["rel"] == ["next"]


def test_empty_header_returns_empty_list():
    assert parse_link("") == []
    assert parse_link("   ") == []


def test_unbalanced_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_link('<https://x/a>; title="oops')


def test_empty_parameter_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_link("<https://x/a>; =value")


def test_find_rel_is_case_insensitive_and_returns_none_when_absent():
    assert find_rel(PAGES, "NEXT") == "https://x/?page=2"
    assert find_rel(PAGES, "prev") is None


def test_link_without_rel_is_skipped_by_find_rel():
    assert find_rel('<https://x/a>; title="t", <https://x/b>; rel="up"', "up") == "https://x/b"


def test_text_after_closing_bracket_and_missing_opening_bracket_raise():
    with pytest.raises(ValueError):
        parse_link("<https://x/a>junk; rel=next")
    with pytest.raises(ValueError):
        parse_link("https://x/a>; rel=next")

import pytest

from src.solution import choose, parse_accept


def test_rule05_entries_come_in_header_order():
    """Rule 5: in header order"""
    result = parse_accept("image/png;q=0.3,text/css,audio/ogg;q=0.7")
    assert [entry[0] for entry in result] == ["image/png", "text/css", "audio/ogg"]


def test_rule08_media_type_without_exactly_one_slash_raises_value_error():
    """Rule 8: which must contain exactly one '/' (ValueError otherwise)"""
    for header in ("json", "*", "image//png;q=0.5", "text/css, audio"):
        with pytest.raises(ValueError):
            parse_accept(header)


def test_rule12_parameter_value_keeps_its_letter_case():
    """Rule 12: and the value kept as is"""
    assert parse_accept("text/html;charset=UTF-8") == [("text/html", 1.0, {"charset": "UTF-8"})]
    assert parse_accept("application/json;profile=Compact;q=0.4") == [("application/json", 0.4, {"profile": "Compact"})]


def test_rule19_empty_header_returns_empty_list():
    """Rule 19: An empty header returns []"""
    assert parse_accept("") == []


def test_rule24_entry_with_other_parameters_still_matches():
    """Rule 24: other parameters do not affect matching"""
    assert choose("text/html;level=1", ["text/html"]) == "text/html"
    assert choose("image/*;quality=high;q=0.6, text/*;q=0.2", ["text/plain", "image/webp"]) == "image/webp"
    assert choose("*/*;version=2", ["a/b"]) == "a/b"


def test_rule26_highest_q_among_entries_of_equal_specificity():
    """Rule 26: taking the highest q among them"""
    assert choose("image/png;q=0.1, image/png;q=0.8, text/css;q=0.5", ["text/css", "image/png"]) == "image/png"
    assert choose("image/png;q=0.8, image/png;q=0.1, text/css;q=0.5", ["text/css", "image/png"]) == "image/png"
    assert choose("*/*;q=0, */*;q=0.4", ["a/b"]) == "a/b"


def test_rule30_higher_q_wins_between_types_of_equal_specificity():
    """Rule 30: then the highest q"""
    assert choose("text/css;q=0.3, image/png;q=0.7", ["text/css", "image/png"]) == "image/png"
    assert choose("text/*;q=0.4, image/*;q=0.9", ["text/plain", "image/gif", "text/css"]) == "image/gif"


def test_rule31_earliest_available_type_wins_a_full_tie():
    """Rule 31: then the earliest position in available"""
    assert choose("image/png;q=0.7, text/css;q=0.7", ["text/css", "image/png"]) == "text/css"
    assert choose("image/png;q=0.7, text/css;q=0.7", ["image/png", "text/css"]) == "image/png"
    assert choose("*/*;q=0.2", ["x/one", "x/two", "x/three"]) == "x/one"

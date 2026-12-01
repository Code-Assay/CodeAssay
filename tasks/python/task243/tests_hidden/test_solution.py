import pytest

from src.solution import is_fresh, parse_cache_control


def test_worked_example_public_max_age():
    d = parse_cache_control("public, max-age=60")
    assert d == {"public": True, "max-age": 60}
    assert is_fresh(d, 59) is True
    assert is_fresh(d, 60) is False


def test_missing_or_bad_integer_value_raises_value_error():
    with pytest.raises(ValueError):
        parse_cache_control("max-age")
    with pytest.raises(ValueError):
        parse_cache_control("max-age=abc")
    with pytest.raises(ValueError):
        parse_cache_control("s-maxage=-1")


def test_first_duplicate_wins():
    assert parse_cache_control("max-age=5, max-age=50") == {"max-age": 5}


def test_no_store_and_no_cache_are_never_fresh():
    assert is_fresh({"max-age": 100, "no-store": True}, 0) is False
    assert is_fresh({"max-age": 100, "no-cache": True}, 0) is False


def test_no_lifetime_is_not_fresh():
    assert is_fresh({"public": True}, 0) is False
    assert is_fresh({}, 0) is False


def test_flag_directive_with_value_is_still_true():
    assert parse_cache_control('private="x"') == {"private": True}


def test_shared_without_s_maxage_falls_back_to_max_age():
    assert is_fresh({"max-age": 30}, 29, shared=True) is True


def test_shared_defaults_to_false_and_bool_age_rejected():
    d = parse_cache_control("max-age=10, s-maxage=100")
    assert is_fresh(d, 50) is False
    with pytest.raises(ValueError):
        is_fresh(d, True)

import pytest

from src.solution import is_fresh, parse_cache_control


def test_worked_example_public_max_age():
    d = parse_cache_control("public, max-age=60")
    assert d == {"public": True, "max-age": 60}
    assert is_fresh(d, 59) is True
    assert is_fresh(d, 60) is False


def test_names_are_lowercased_and_quotes_removed():
    d = parse_cache_control('Max-Age="120", No-Cache')
    assert d == {"max-age": 120, "no-cache": True}


def test_missing_or_bad_integer_value_raises_value_error():
    with pytest.raises(ValueError):
        parse_cache_control("max-age")
    with pytest.raises(ValueError):
        parse_cache_control("max-age=abc")
    with pytest.raises(ValueError):
        parse_cache_control("s-maxage=-1")


def test_s_maxage_used_only_for_shared_caches():
    d = parse_cache_control("max-age=10, s-maxage=100")
    assert is_fresh(d, 50, shared=True) is True
    assert is_fresh(d, 50, shared=False) is False
    assert is_fresh(d, 100, shared=True) is False


def test_first_duplicate_wins():
    assert parse_cache_control("max-age=5, max-age=50") == {"max-age": 5}


def test_negative_age_raises_value_error():
    with pytest.raises(ValueError):
        is_fresh({"max-age": 10}, -1)


def test_no_store_and_no_cache_are_never_fresh():
    assert is_fresh({"max-age": 100, "no-store": True}, 0) is False
    assert is_fresh({"max-age": 100, "no-cache": True}, 0) is False


def test_unknown_directives_keep_raw_value_or_true():
    d = parse_cache_control("ext-flag, ext-value=abc, stale-if-error=7")
    assert d == {"ext-flag": True, "ext-value": "abc", "stale-if-error": "7"}


def test_no_lifetime_is_not_fresh():
    assert is_fresh({"public": True}, 0) is False
    assert is_fresh({}, 0) is False


def test_empty_items_and_blank_header():
    assert parse_cache_control("") == {}
    assert parse_cache_control("  ,, max-age=1 ,") == {"max-age": 1}


def test_flag_directive_with_value_is_still_true():
    assert parse_cache_control('private="x"') == {"private": True}


def test_age_zero_with_max_age_zero_is_stale():
    assert is_fresh({"max-age": 0}, 0) is False
    assert is_fresh({"max-age": 1}, 0) is True


def test_shared_without_s_maxage_falls_back_to_max_age():
    assert is_fresh({"max-age": 30}, 29, shared=True) is True


def test_empty_quoted_value_and_directives_after_a_duplicate():
    assert parse_cache_control('ext=""') == {"ext": ""}
    assert parse_cache_control("max-age=5, max-age=50, public") == {"max-age": 5, "public": True}


def test_shared_defaults_to_false_and_bool_age_rejected():
    d = parse_cache_control("max-age=10, s-maxage=100")
    assert is_fresh(d, 50) is False
    with pytest.raises(ValueError):
        is_fresh(d, True)


def test_non_int_age_raises_value_error():
    d = parse_cache_control("max-age=10")
    with pytest.raises(ValueError):
        is_fresh(d, 1.5)
    with pytest.raises(ValueError):
        is_fresh(d, "5")

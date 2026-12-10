import pytest

from src.solution import is_fresh, parse_cache_control


def test_rule03_directive_names_are_lowercased():
    """Rule 3: and lowercases each directive name"""
    assert parse_cache_control("NO-STORE, X-Custom") == {"no-store": True, "x-custom": True}
    assert parse_cache_control("S-MaxAge=30") == {"s-maxage": 30}


def test_rule04_double_quotes_around_a_value_are_removed():
    """Rule 4: value may be wrapped in double quotes, which are removed"""
    assert parse_cache_control('s-maxage="45"') == {"s-maxage": 45}
    assert parse_cache_control('public, max-age="0"') == {"public": True, "max-age": 0}


def test_rule07_stale_while_revalidate_is_an_integer_directive():
    """Rule 7: and stale-while-revalidate"""
    d = parse_cache_control("stale-while-revalidate=30")
    assert d == {"stale-while-revalidate": 30}
    assert isinstance(d["stale-while-revalidate"], int)
    with pytest.raises(ValueError):
        parse_cache_control("stale-while-revalidate")


def test_rule11_no_cache_with_a_value_is_true():
    """Rule 11: The directives no-cache [...] are stored as True whether or not a value is present"""
    assert parse_cache_control("no-cache=set-cookie") == {"no-cache": True}
    assert parse_cache_control('no-cache="a"') == {"no-cache": True}


def test_rule12_no_store_with_a_value_is_true():
    """Rule 12: no-store"""
    assert parse_cache_control("no-store=1") == {"no-store": True}
    assert parse_cache_control('no-store="yes"') == {"no-store": True}


def test_rule13_must_revalidate_with_a_value_is_true():
    """Rule 13: must-revalidate"""
    assert parse_cache_control("must-revalidate=yes") == {"must-revalidate": True}
    assert parse_cache_control("must-revalidate") == {"must-revalidate": True}


def test_rule15_public_with_a_value_is_true():
    """Rule 15: public"""
    assert parse_cache_control("public=all") == {"public": True}
    assert parse_cache_control('public="1"') == {"public": True}


def test_rule16_immutable_with_a_value_is_true():
    """Rule 16: and immutable"""
    assert parse_cache_control("immutable=0") == {"immutable": True}
    assert parse_cache_control("immutable") == {"immutable": True}


def test_rule17_other_directive_without_a_value_is_true():
    """Rule 17: Any other directive is stored as True when it has no value"""
    assert parse_cache_control("proxy-revalidate") == {"proxy-revalidate": True}
    assert parse_cache_control("no-transform, x-thing") == {"no-transform": True, "x-thing": True}


def test_rule18_other_directive_with_a_value_keeps_the_string():
    """Rule 18: and as its raw string value otherwise"""
    assert parse_cache_control("x-policy=keep") == {"x-policy": "keep"}
    assert parse_cache_control("max-stale=300") == {"max-stale": "300"}


def test_rule20_empty_items_between_commas_are_ignored():
    """Rule 20: Empty items produced by consecutive commas are ignored"""
    assert parse_cache_control("no-store,,private") == {"no-store": True, "private": True}
    assert parse_cache_control("max-age=3,,,public") == {"max-age": 3, "public": True}
    assert parse_cache_control("   ") == {}


def test_rule23_shared_cache_takes_s_maxage():
    """Rule 23: otherwise it selects the lifetime as s-maxage when shared is True"""
    assert is_fresh({"max-age": 5, "s-maxage": 60}, 30, shared=True) is True
    assert is_fresh({"max-age": 60, "s-maxage": 5}, 30, shared=True) is False
    assert is_fresh({"s-maxage": 20}, 10, shared=True) is True


def test_rule28_age_that_is_not_an_int_raises_value_error():
    """Rule 28: age_seconds must be an int [...] otherwise ValueError"""
    with pytest.raises(ValueError):
        is_fresh({"max-age": 30}, 7.25)
    with pytest.raises(ValueError):
        is_fresh({"max-age": 30}, None)


def test_rule30_negative_age_raises_value_error():
    """Rule 30: age_seconds < 0 raises ValueError"""
    with pytest.raises(ValueError):
        is_fresh({"max-age": 300}, -5)
    with pytest.raises(ValueError):
        is_fresh({"max-age": 0}, -100)

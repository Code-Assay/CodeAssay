import pytest

from src.solution import Router


def h(*args):
    return "h"


def m(*args):
    return "m"


def test_rule01_add_returns_none():
    """Rule 1: add(method: str, pattern: str, handler) -> None"""
    router = Router()
    assert router.add("GET", "/reports", h) is None
    assert router.add("POST", "/reports/{rid:int}", m) is None


def test_rule04_pattern_without_leading_slash_raises_value_error():
    """Rule 4: after checking that it starts with '/' [...] a pattern that does not start with '/' [...] all raise ValueError"""
    router = Router()
    for bad in ("reports", "reports/{rid}", "{rid}/reports", "x/"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_rule06_patterns_with_empty_last_segment_are_valid():
    """Rule 6: except that the last segment may be empty to express a trailing slash, so '/' and '/users/' are valid"""
    router = Router()
    router.add("GET", "/", h)
    router.add("GET", "/users/", m)
    router.add("GET", "/reports/{year:int}/", h)


def test_rule08_name_parameter_does_not_capture_an_empty_segment():
    """Rule 8: exactly one non-empty path segment"""
    router = Router()
    router.add("GET", "/tags/{tag}", h)
    assert router.match("GET", "/tags/") is None
    other = Router()
    other.add("GET", "/{a}/{b}", m)
    assert other.match("GET", "/x/") is None


def test_rule11_path_parameter_captures_rest_with_slashes():
    """Rule 11: '{name:path}' captures the rest of the path including any slashes"""
    router = Router()
    router.add("GET", "/assets/{file:path}", h)
    assert router.match("GET", "/assets/img/logo/a.png") == (h, {"file": "img/logo/a.png"})
    assert router.match("GET", "/assets/readme") == (h, {"file": "readme"})


def test_rule12_path_parameter_needs_a_non_empty_rest():
    """Rule 12: which must be non-empty"""
    router = Router()
    router.add("GET", "/dl/{p:path}", h)
    assert router.match("GET", "/dl/") is None
    other = Router()
    other.add("GET", "/{everything:path}", m)
    assert other.match("GET", "/") is None


def test_rule13_path_parameter_before_the_last_segment_raises_value_error():
    """Rule 13: and is only valid as the last segment"""
    router = Router()
    for bad in ("/a/{rest:path}/b", "/{rest:path}/{id:int}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_rule14_name_with_other_characters_raises_value_error():
    """Rule 14: a name is letters, digits, and underscores"""
    router = Router()
    for bad in ("/{a-b}", "/items/{item.id}", "/{user name}", "/{id!:int}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_rule17_unknown_converter_raises_value_error():
    """Rule 17: an unknown converter [...] all raise ValueError"""
    router = Router()
    for bad in ("/{v:uuid}", "/items/{id:integer}", "/{v:bool}/x"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_rule18_parameter_name_used_twice_raises_value_error():
    """Rule 18: a parameter name used twice in one pattern [...] all raise ValueError"""
    router = Router()
    for bad in ("/{a}/x/{a}", "/{id:int}/{id}", "/{p}/{p:path}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_rule19_empty_pattern_raises_value_error():
    """Rule 19: an empty pattern [...] all raise ValueError"""
    router = Router()
    with pytest.raises(ValueError):
        router.add("POST", "", m)


def test_rule22_path_with_another_number_of_segments_does_not_match():
    """Rule 22: match splits path on '/' the same way and compares segment by segment"""
    router = Router()
    router.add("GET", "/a/{x}", h)
    router.add("GET", "/docs", m)
    assert router.match("GET", "/a/b/c") is None
    assert router.match("GET", "/docs/intro") is None
    assert router.match("GET", "/a") is None


def test_rule24_trailing_slash_makes_a_different_path():
    """Rule 24: a trailing slash is significant, so '/a' and '/a/' are different paths"""
    router = Router()
    router.add("GET", "/docs", h)
    router.add("GET", "/api/v1/", m)
    assert router.match("GET", "/docs/") is None
    assert router.match("GET", "/api/v1") is None


def test_rule27_empty_last_segment_counts_as_static():
    """Rule 27: (counting the empty last segment of a trailing slash as static)"""
    router = Router()
    router.add("GET", "/files/{rest:path}", h)
    router.add("GET", "/{kind}/list/", m)
    assert router.match("GET", "/files/list/") == (m, {"kind": "files"})
    other = Router()
    other.add("GET", "/{everything:path}", h)
    other.add("GET", "/{name}/", m)
    assert other.match("GET", "/x/") == (m, {"name": "x"})


def test_rule28_first_registered_wins_among_equal_counts():
    """Rule 28: among equal counts the one registered first wins"""
    router = Router()
    router.add("GET", "/{kind}/list", h)
    router.add("GET", "/files/{name}", m)
    assert router.match("GET", "/files/list") == (h, {"kind": "files"})
    other = Router()
    other.add("GET", "/files/{name}", m)
    other.add("GET", "/{kind}/list", h)
    assert other.match("GET", "/files/list") == (m, {"name": "list"})
    third = Router()
    third.add("GET", "/{n:int}", h)
    third.add("GET", "/{s}", m)
    assert third.match("GET", "/7") == (h, {"n": 7})

import pytest

from src.solution import Router


def h(*args):
    return "h"


def m(*args):
    return "m"


def test_example_from_description():
    router = Router()
    router.add("GET", "/users/{id:int}", h)
    router.add("GET", "/users/me", m)
    assert router.match("GET", "/users/me") == (m, {})
    assert router.match("GET", "/users/42") == (h, {"id": 42})
    assert router.match("GET", "/users/x") is None


def test_str_and_path_converters_capture_values():
    router = Router()
    router.add("GET", "/files/{name}", h)
    router.add("GET", "/static/{rest:path}", m)
    assert router.match("GET", "/files/a.txt") == (h, {"name": "a.txt"})
    assert router.match("GET", "/files/a/b") is None
    assert router.match("GET", "/static/css/site.css") == (m, {"rest": "css/site.css"})
    assert router.match("GET", "/static/x") == (m, {"rest": "x"})


def test_duplicate_registration_raises_value_error():
    router = Router()
    router.add("GET", "/a", h)
    router.add("POST", "/a", h)
    with pytest.raises(ValueError):
        router.add("GET", "/a", m)


def test_trailing_slash_is_significant():
    router = Router()
    router.add("GET", "/a", h)
    router.add("GET", "/b/", m)
    assert router.match("GET", "/a/") is None
    assert router.match("GET", "/b") is None
    assert router.match("GET", "/b/") == (m, {})
    assert router.match("GET", "/a") == (h, {})


def test_malformed_patterns_raise_value_error():
    router = Router()
    for bad in ("/a//b", "/{x", "/x}", "/{}", "/a{x}", "/{x:}", "/{1x}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)


def test_registration_order_breaks_ties():
    router = Router()
    router.add("GET", "/{a}/x", h)
    router.add("GET", "/y/{b}", m)
    assert router.match("GET", "/y/x") == (h, {"a": "y"})
    other = Router()
    other.add("GET", "/y/{b}", m)
    other.add("GET", "/{a}/x", h)
    assert other.match("GET", "/y/x") == (m, {"b": "x"})


def test_allowed_methods_is_sorted_and_distinct():
    router = Router()
    router.add("POST", "/items/{id:int}", h)
    router.add("GET", "/items/{id:int}", h)
    router.add("GET", "/items/{name}", m)
    router.add("DELETE", "/other", h)
    assert router.allowed_methods("/items/5") == ["GET", "POST"]
    assert router.allowed_methods("/items/abc") == ["GET"]
    assert router.allowed_methods("/nothing") == []


def test_path_converter_must_be_last_and_needs_content():
    router = Router()
    with pytest.raises(ValueError):
        router.add("GET", "/{p:path}/x", h)
    router.add("GET", "/files/{p:path}", h)
    assert router.match("GET", "/files/") is None
    assert router.match("GET", "/files") is None
    assert router.match("GET", "/files/a/") == (h, {"p": "a/"})


def test_int_converter_accepts_only_digits():
    router = Router()
    router.add("GET", "/n/{v:int}", h)
    assert router.match("GET", "/n/007") == (h, {"v": 7})
    assert router.match("GET", "/n/0") == (h, {"v": 0})
    assert router.match("GET", "/n/-1") is None
    assert router.match("GET", "/n/1.5") is None
    assert router.match("GET", "/n/") is None


def test_root_pattern_and_paths_without_leading_slash():
    router = Router()
    router.add("GET", "/", h)
    assert router.match("GET", "/") == (h, {})
    assert router.match("GET", "") is None
    assert router.match("GET", "/x") is None
    assert router.allowed_methods("") == []


def test_unregistered_method_and_case_sensitivity():
    router = Router()
    router.add("GET", "/a", h)
    assert router.match("POST", "/a") is None
    assert router.match("get", "/a") is None
    router.add("get", "/a", m)
    assert router.match("get", "/a") == (m, {})
    assert router.allowed_methods("/a") == ["GET", "get"]


def test_invalid_pattern_shapes_raise_value_error():
    router = Router()
    for bad in ("a", "", "/{x:float}", "/{x}/{x}", "users/{id}", "/{x:INT}", "/{x:str}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)
    assert router.allowed_methods("/a") == []


def test_more_static_segments_win_regardless_of_order():
    router = Router()
    router.add("GET", "/{a}/{b}", h)
    router.add("GET", "/x/{b}", m)
    router.add("GET", "/x/y", print)
    assert router.match("GET", "/x/y") == (print, {})
    assert router.match("GET", "/x/z") == (m, {"b": "z"})
    assert router.match("GET", "/q/z") == (h, {"a": "q", "b": "z"})


def test_multiple_parameters_with_mixed_converters():
    router = Router()
    router.add("PUT", "/u/{uid:int}/p/{slug}/{rest:path}", h)
    assert router.match("PUT", "/u/12/p/hello/a/b/c") == (h, {"uid": 12, "slug": "hello", "rest": "a/b/c"})
    assert router.match("PUT", "/u/12/p/hello") is None
    assert router.match("PUT", "/u/x/p/hello/a") is None

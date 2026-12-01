import pytest

from src.solution import Router


def h(*args):
    return "h"


def m(*args):
    return "m"


def test_str_and_path_converters_capture_values():
    router = Router()
    router.add("GET", "/files/{name}", h)
    router.add("GET", "/static/{rest:path}", m)
    assert router.match("GET", "/files/a.txt") == (h, {"name": "a.txt"})
    assert router.match("GET", "/files/a/b") is None
    assert router.match("GET", "/static/css/site.css") == (m, {"rest": "css/site.css"})
    assert router.match("GET", "/static/x") == (m, {"rest": "x"})


def test_trailing_slash_is_significant():
    router = Router()
    router.add("GET", "/a", h)
    router.add("GET", "/b/", m)
    assert router.match("GET", "/a/") is None
    assert router.match("GET", "/b") is None
    assert router.match("GET", "/b/") == (m, {})
    assert router.match("GET", "/a") == (h, {})


def test_registration_order_breaks_ties():
    router = Router()
    router.add("GET", "/{a}/x", h)
    router.add("GET", "/y/{b}", m)
    assert router.match("GET", "/y/x") == (h, {"a": "y"})
    other = Router()
    other.add("GET", "/y/{b}", m)
    other.add("GET", "/{a}/x", h)
    assert other.match("GET", "/y/x") == (m, {"b": "x"})


def test_path_converter_must_be_last_and_needs_content():
    router = Router()
    with pytest.raises(ValueError):
        router.add("GET", "/{p:path}/x", h)
    router.add("GET", "/files/{p:path}", h)
    assert router.match("GET", "/files/") is None
    assert router.match("GET", "/files") is None
    assert router.match("GET", "/files/a/") == (h, {"p": "a/"})


def test_root_pattern_and_paths_without_leading_slash():
    router = Router()
    router.add("GET", "/", h)
    assert router.match("GET", "/") == (h, {})
    assert router.match("GET", "") is None
    assert router.match("GET", "/x") is None
    assert router.allowed_methods("") == []


def test_invalid_pattern_shapes_raise_value_error():
    router = Router()
    for bad in ("a", "", "/{x:float}", "/{x}/{x}", "users/{id}", "/{x:INT}", "/{x:str}"):
        with pytest.raises(ValueError):
            router.add("GET", bad, h)
    assert router.allowed_methods("/a") == []


def test_multiple_parameters_with_mixed_converters():
    router = Router()
    router.add("PUT", "/u/{uid:int}/p/{slug}/{rest:path}", h)
    assert router.match("PUT", "/u/12/p/hello/a/b/c") == (h, {"uid": 12, "slug": "hello", "rest": "a/b/c"})
    assert router.match("PUT", "/u/12/p/hello") is None
    assert router.match("PUT", "/u/x/p/hello/a") is None

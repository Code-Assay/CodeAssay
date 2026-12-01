# task384: Simple Router with Path Parameters

## Description

Implement class Router with methods add(method: str, pattern: str, handler) -> None, match(method: str, path: str) -> tuple[object, dict] | None, and allowed_methods(path: str) -> list[str]. A pattern is split on '/' into segments after checking that it starts with '/': the first segment (before the leading '/') is always empty; every other segment must be non-empty except that the last segment may be empty to express a trailing slash, so '/' and '/users/' are valid and '/a//b' is not. A segment written as '{name}' captures exactly one non-empty path segment as a str; '{name:int}' captures a segment made only of digits and converts it with int; '{name:path}' captures the rest of the path including any slashes, which must be non-empty, and is only valid as the last segment; a name is letters, digits, and underscores starting with a letter or underscore. Any other segment containing '{' or '}' is malformed, an unknown converter, a parameter name used twice in one pattern, a pattern that does not start with '/', an empty pattern, or an empty segment all raise ValueError; a second add with the same method and pattern raises ValueError. Methods are compared case-sensitively as given. match splits path on '/' the same way and compares segment by segment: a static segment must equal the path segment exactly, and a trailing slash is significant, so '/a' and '/a/' are different paths. Among the patterns registered for the method that match the path, the one with the most static segments (counting the empty last segment of a trailing slash as static) wins, and among equal counts the one registered first wins; the result is (handler, captured values by name), or None when nothing matches. allowed_methods returns the sorted list of distinct methods that have at least one pattern matching the path. Example: after add('GET', '/users/{id:int}', h) and add('GET', '/users/me', m), match('GET', '/users/me') == (m, {}), match('GET', '/users/42') == (h, {'id': 42}), and match('GET', '/users/x') is None.

## Reference solution (src/solution.py)

```python
import re

_PARAM = re.compile(r"^\{([A-Za-z_][A-Za-z0-9_]*)(?::([A-Za-z0-9_]+))?\}$")


def _compile(pattern: str) -> list[tuple[str, str | None]]:
    if not isinstance(pattern, str) or not pattern.startswith("/"):
        raise ValueError(f"pattern must start with '/': {pattern!r}")
    raw = pattern.split("/")[1:]
    parts: list[tuple[str, str | None]] = []
    names: set[str] = set()
    for index, segment in enumerate(raw):
        if segment == "":
            if index != len(raw) - 1:
                raise ValueError(f"empty segment in {pattern!r}")
            parts.append(("static", ""))
        elif "{" in segment or "}" in segment:
            found = _PARAM.match(segment)
            if not found:
                raise ValueError(f"malformed parameter segment: {segment!r}")
            name, converter = found.group(1), found.group(2) or "str"
            if found.group(2) is not None and converter not in ("int", "path"):
                raise ValueError(f"unknown converter: {converter!r}")
            if name in names:
                raise ValueError(f"duplicate parameter name: {name!r}")
            if converter == "path" and index != len(raw) - 1:
                raise ValueError("a path parameter must be the last segment")
            names.add(name)
            parts.append((converter, name))
        else:
            parts.append(("static", segment))
    return parts


def _match_parts(parts: list[tuple[str, str | None]], segments: list[str]) -> dict | None:
    captured: dict = {}
    for index, (kind, value) in enumerate(parts):
        if kind == "path":
            rest = "/".join(segments[index:])
            if not rest:
                return None
            captured[value] = rest
            return captured
        if index >= len(segments):
            return None
        segment = segments[index]
        if kind == "static":
            if segment != value:
                return None
        elif kind == "int":
            if not (segment.isascii() and segment.isdigit()):
                return None
            captured[value] = int(segment)
        elif segment == "":
            return None
        else:
            captured[value] = segment
    return captured if len(segments) == len(parts) else None


class Router:
    def __init__(self) -> None:
        self._routes: list[tuple[str, str, list, int, object]] = []

    def add(self, method: str, pattern: str, handler) -> None:
        parts = _compile(pattern)
        if any(m == method and p == pattern for m, p, _, _, _ in self._routes):
            raise ValueError(f"duplicate route: {method} {pattern}")
        static_count = sum(1 for kind, _ in parts if kind == "static")
        self._routes.append((method, pattern, parts, static_count, handler))

    def _matches(self, path: str):
        if not path.startswith("/"):
            return []
        segments = path.split("/")[1:]
        for method, _, parts, static_count, handler in self._routes:
            captured = _match_parts(parts, segments)
            if captured is not None:
                yield method, static_count, handler, captured

    def match(self, method: str, path: str) -> tuple[object, dict] | None:
        best = None
        for found_method, static_count, handler, captured in self._matches(path):
            if found_method == method and (best is None or static_count > best[0]):
                best = (static_count, (handler, captured))
        return best[1] if best else None

    def allowed_methods(self, path: str) -> list[str]:
        return sorted({method for method, _, _, _ in self._matches(path)})
```

## Full test suite (tests/test_solution.py)

```python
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
```

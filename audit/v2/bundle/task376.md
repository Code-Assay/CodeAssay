# task376: URL Join and Resolve

## Description

Implement resolve(base: str, reference: str) -> str, the RFC 3986 reference resolution algorithm, without using urllib. Both strings are split into five parts with the RFC 3986 appendix B pattern: an optional scheme (the text before the first ':' when it comes before any '/', '?', or '#'), an optional authority (the text after a leading '//' up to the next '/', '?', or '#'), a path, an optional query (after '?'), and an optional fragment (after '#'). Resolution follows RFC 3986 section 5.2.2 with the strict rule that a reference with a scheme is absolute even when its scheme equals the base scheme. When the reference has a scheme it replaces everything, and its path has dot segments removed. Otherwise the scheme is taken from the base. When the reference has an authority (it starts with '//') the authority, path with dot segments removed, and query come from the reference. Otherwise the authority comes from the base and: an empty reference path keeps the base path and keeps the base query unless the reference has a query; a reference path starting with '/' replaces the base path; any other reference path is merged with the base path (when the base has an authority and an empty path the result is '/' plus the reference path, otherwise the base path up to and including its last '/' followed by the reference path) and dot segments are removed with the remove_dot_segments algorithm of section 5.2.4, in which '..' at the root is dropped; in these cases the query comes from the reference. The fragment always comes from the reference, so an empty reference returns the base without its fragment. The result is recomposed as scheme ':' then '//' authority when present, then the path, then '?' query when present, then '#' fragment when present; a present but empty query or fragment keeps its '?' or '#'. A base without a scheme raises ValueError. An argument that is not a str raises TypeError. Example: resolve('http://a/b/c/d;p?q', '../g') == 'http://a/b/g', resolve('http://a/b/c/d;p?q', 'g?y') == 'http://a/b/c/g?y', resolve('http://a/b/c/d;p?q', '//g') == 'http://g', and resolve('http://a/b/c/d;p?q', '?y') == 'http://a/b/c/d;p?y'.

## Reference solution (src/solution.py)

```python
import re

_URI = re.compile(r"^(?:([^:/?#]+):)?(?://([^/?#]*))?([^?#]*)(?:\?([^#]*))?(?:#(.*))?$", re.S)


def _split(text: str) -> tuple[str | None, str | None, str, str | None, str | None]:
    if not isinstance(text, str):
        raise TypeError("expected a str")
    match = _URI.match(text)
    scheme, authority, path, query, fragment = match.groups()
    return scheme, authority, path, query, fragment


def _remove_dot_segments(path: str) -> str:
    out: list[str] = []
    while path:
        if path.startswith("../"):
            path = path[3:]
        elif path.startswith("./"):
            path = path[2:]
        elif path.startswith("/./"):
            path = path[2:]
        elif path == "/.":
            path = "/"
        elif path.startswith("/../"):
            path = path[3:]
            if out:
                out.pop()
        elif path == "/..":
            path = "/"
            if out:
                out.pop()
        elif path in (".", ".."):
            path = ""
        else:
            end = path.find("/", 1)
            if end < 0:
                end = len(path)
            out.append(path[:end])
            path = path[end:]
    return "".join(out)


def _merge(base_authority: str | None, base_path: str, ref_path: str) -> str:
    if base_authority is not None and base_path == "":
        return "/" + ref_path
    return base_path[: base_path.rfind("/") + 1] + ref_path


def resolve(base: str, reference: str) -> str:
    b_scheme, b_auth, b_path, b_query, _ = _split(base)
    r_scheme, r_auth, r_path, r_query, r_frag = _split(reference)
    if b_scheme is None:
        raise ValueError("base URI must have a scheme")
    if r_scheme is not None:
        scheme, auth, path, query = r_scheme, r_auth, _remove_dot_segments(r_path), r_query
    elif r_auth is not None:
        scheme, auth, path, query = b_scheme, r_auth, _remove_dot_segments(r_path), r_query
    elif r_path == "":
        scheme, auth, path = b_scheme, b_auth, b_path
        query = r_query if r_query is not None else b_query
    elif r_path.startswith("/"):
        scheme, auth, path, query = b_scheme, b_auth, _remove_dot_segments(r_path), r_query
    else:
        merged = _merge(b_auth, b_path, r_path)
        scheme, auth, path, query = b_scheme, b_auth, _remove_dot_segments(merged), r_query
    result = scheme + ":"
    if auth is not None:
        result += "//" + auth
    result += path
    if query is not None:
        result += "?" + query
    if r_frag is not None:
        result += "#" + r_frag
    return result
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import resolve

BASE = "http://a/b/c/d;p?q"


def test_example_from_description():
    assert resolve(BASE, "../g") == "http://a/b/g"
    assert resolve(BASE, "g?y") == "http://a/b/c/g?y"
    assert resolve(BASE, "//g") == "http://g"
    assert resolve(BASE, "?y") == "http://a/b/c/d;p?y"


def test_relative_path_is_merged_with_base_directory():
    assert resolve(BASE, "g") == "http://a/b/c/g"
    assert resolve(BASE, "./g") == "http://a/b/c/g"
    assert resolve(BASE, "g/") == "http://a/b/c/g/"
    assert resolve(BASE, "g/h/../i") == "http://a/b/c/g/i"


def test_base_without_scheme_raises_value_error():
    with pytest.raises(ValueError):
        resolve("/b/c/d", "g")
    with pytest.raises(ValueError):
        resolve("//a/b", "g")


def test_empty_reference_and_fragment_only():
    assert resolve(BASE, "") == "http://a/b/c/d;p?q"
    assert resolve(BASE, "#s") == "http://a/b/c/d;p?q#s"
    assert resolve("http://a/b#old", "") == "http://a/b"
    assert resolve("http://a/b#old", "#") == "http://a/b#"


def test_non_str_arguments_raise_type_error():
    with pytest.raises(TypeError):
        resolve(None, "g")
    with pytest.raises(TypeError):
        resolve(BASE, b"g")


def test_absolute_path_and_climbing_above_root():
    assert resolve(BASE, "/g") == "http://a/g"
    assert resolve(BASE, "../../g") == "http://a/g"
    assert resolve(BASE, "../../../g") == "http://a/g"
    assert resolve(BASE, "/./g") == "http://a/g"
    assert resolve(BASE, "/../g") == "http://a/g"


def test_absolute_reference_replaces_everything():
    assert resolve(BASE, "https://x/y?z#f") == "https://x/y?z#f"
    assert resolve(BASE, "http:g") == "http:g"
    assert resolve(BASE, "mailto:joe@x") == "mailto:joe@x"


def test_empty_and_relative_base_raise_value_error():
    with pytest.raises(ValueError):
        resolve("", "g")
    with pytest.raises(ValueError):
        resolve("a/b/c", "g")


def test_params_and_query_and_fragment_on_last_segment():
    assert resolve(BASE, "g;x?y#s") == "http://a/b/c/g;x?y#s"
    assert resolve(BASE, ";x") == "http://a/b/c/;x"
    assert resolve(BASE, "g;x=1/./y") == "http://a/b/c/g;x=1/y"
    assert resolve(BASE, "g?y#s") == "http://a/b/c/g?y#s"


def test_single_and_double_dot_references():
    assert resolve(BASE, ".") == "http://a/b/c/"
    assert resolve(BASE, "./") == "http://a/b/c/"
    assert resolve(BASE, "..") == "http://a/b/"
    assert resolve(BASE, "../") == "http://a/b/"
    assert resolve(BASE, "../..") == "http://a/"


def test_base_with_authority_and_empty_path_gets_a_slash():
    assert resolve("http://h", "g") == "http://h/g"
    assert resolve("http://h?q", "") == "http://h?q"
    assert resolve("http://h", "?x") == "http://h?x"


def test_dot_segments_are_removed_from_absolute_references():
    assert resolve(BASE, "http://x/a/./b/../c") == "http://x/a/c"
    assert resolve(BASE, "//g/a/../b") == "http://g/b"


def test_fragment_content_is_kept_verbatim():
    assert resolve(BASE, "g#s/../x") == "http://a/b/c/g#s/../x"
    assert resolve(BASE, "g#s/./x") == "http://a/b/c/g#s/./x"
    assert resolve(BASE, "#a?b") == "http://a/b/c/d;p?q#a?b"


def test_network_path_and_query_with_fragment():
    assert resolve(BASE, "//g/x?q#f") == "http://g/x?q#f"
    assert resolve(BASE, "?y#s") == "http://a/b/c/d;p?y#s"
    assert resolve(BASE, "?") == "http://a/b/c/d;p?"
    assert resolve("https://a/b/c?x", "//g") == "https://g"


def test_dot_segments_in_rootless_and_root_paths():
    assert resolve("foo:bar", "../x") == "foo:x"
    assert resolve("foo:bar", "./x") == "foo:x"
    assert resolve("foo:bar", ".") == "foo:"
    assert resolve("foo:bar", "..") == "foo:"
    assert resolve("http://a", "/..") == "http://a/"
    assert resolve("http://a/b", "/../c") == "http://a/c"
    assert resolve("http://a/b/c", "/.") == "http://a/"


def test_empty_segment_before_dot_dot_is_removed_by_the_algorithm():
    assert resolve("http://h/x", "/a//../b") == "http://h/a/b"
    assert resolve("http://h/x", "/a//b") == "http://h/a//b"
```

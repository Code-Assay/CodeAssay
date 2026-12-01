import pytest

from src.solution import resolve

BASE = "http://a/b/c/d;p?q"


def test_example_from_description():
    assert resolve(BASE, "../g") == "http://a/b/g"
    assert resolve(BASE, "g?y") == "http://a/b/c/g?y"
    assert resolve(BASE, "//g") == "http://g"
    assert resolve(BASE, "?y") == "http://a/b/c/d;p?y"


def test_base_without_scheme_raises_value_error():
    with pytest.raises(ValueError):
        resolve("/b/c/d", "g")
    with pytest.raises(ValueError):
        resolve("//a/b", "g")


def test_non_str_arguments_raise_type_error():
    with pytest.raises(TypeError):
        resolve(None, "g")
    with pytest.raises(TypeError):
        resolve(BASE, b"g")


def test_absolute_reference_replaces_everything():
    assert resolve(BASE, "https://x/y?z#f") == "https://x/y?z#f"
    assert resolve(BASE, "http:g") == "http:g"
    assert resolve(BASE, "mailto:joe@x") == "mailto:joe@x"


def test_params_and_query_and_fragment_on_last_segment():
    assert resolve(BASE, "g;x?y#s") == "http://a/b/c/g;x?y#s"
    assert resolve(BASE, ";x") == "http://a/b/c/;x"
    assert resolve(BASE, "g;x=1/./y") == "http://a/b/c/g;x=1/y"
    assert resolve(BASE, "g?y#s") == "http://a/b/c/g?y#s"


def test_base_with_authority_and_empty_path_gets_a_slash():
    assert resolve("http://h", "g") == "http://h/g"
    assert resolve("http://h?q", "") == "http://h?q"
    assert resolve("http://h", "?x") == "http://h?x"


def test_fragment_content_is_kept_verbatim():
    assert resolve(BASE, "g#s/../x") == "http://a/b/c/g#s/../x"
    assert resolve(BASE, "g#s/./x") == "http://a/b/c/g#s/./x"
    assert resolve(BASE, "#a?b") == "http://a/b/c/d;p?q#a?b"


def test_dot_segments_in_rootless_and_root_paths():
    assert resolve("foo:bar", "../x") == "foo:x"
    assert resolve("foo:bar", "./x") == "foo:x"
    assert resolve("foo:bar", ".") == "foo:"
    assert resolve("foo:bar", "..") == "foo:"
    assert resolve("http://a", "/..") == "http://a/"
    assert resolve("http://a/b", "/../c") == "http://a/c"
    assert resolve("http://a/b/c", "/.") == "http://a/"

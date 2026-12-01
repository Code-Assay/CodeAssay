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

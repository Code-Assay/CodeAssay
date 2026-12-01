import pytest

from src.solution import resolve

BASE = "http://a/b/c/d;p?q"


def test_relative_path_is_merged_with_base_directory():
    assert resolve(BASE, "g") == "http://a/b/c/g"
    assert resolve(BASE, "./g") == "http://a/b/c/g"
    assert resolve(BASE, "g/") == "http://a/b/c/g/"
    assert resolve(BASE, "g/h/../i") == "http://a/b/c/g/i"


def test_empty_reference_and_fragment_only():
    assert resolve(BASE, "") == "http://a/b/c/d;p?q"
    assert resolve(BASE, "#s") == "http://a/b/c/d;p?q#s"
    assert resolve("http://a/b#old", "") == "http://a/b"
    assert resolve("http://a/b#old", "#") == "http://a/b#"


def test_absolute_path_and_climbing_above_root():
    assert resolve(BASE, "/g") == "http://a/g"
    assert resolve(BASE, "../../g") == "http://a/g"
    assert resolve(BASE, "../../../g") == "http://a/g"
    assert resolve(BASE, "/./g") == "http://a/g"
    assert resolve(BASE, "/../g") == "http://a/g"


def test_empty_and_relative_base_raise_value_error():
    with pytest.raises(ValueError):
        resolve("", "g")
    with pytest.raises(ValueError):
        resolve("a/b/c", "g")


def test_single_and_double_dot_references():
    assert resolve(BASE, ".") == "http://a/b/c/"
    assert resolve(BASE, "./") == "http://a/b/c/"
    assert resolve(BASE, "..") == "http://a/b/"
    assert resolve(BASE, "../") == "http://a/b/"
    assert resolve(BASE, "../..") == "http://a/"


def test_dot_segments_are_removed_from_absolute_references():
    assert resolve(BASE, "http://x/a/./b/../c") == "http://x/a/c"
    assert resolve(BASE, "//g/a/../b") == "http://g/b"


def test_network_path_and_query_with_fragment():
    assert resolve(BASE, "//g/x?q#f") == "http://g/x?q#f"
    assert resolve(BASE, "?y#s") == "http://a/b/c/d;p?y#s"
    assert resolve(BASE, "?") == "http://a/b/c/d;p?"
    assert resolve("https://a/b/c?x", "//g") == "https://g"


def test_empty_segment_before_dot_dot_is_removed_by_the_algorithm():
    assert resolve("http://h/x", "/a//../b") == "http://h/a/b"
    assert resolve("http://h/x", "/a//b") == "http://h/a//b"

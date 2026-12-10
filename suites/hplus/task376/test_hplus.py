from src.solution import resolve

BASE = "http://a/b/c/d;p?q"


def test_rule01_result_is_a_str():
    """Rule 01: resolve(base: str, reference: str) -> str"""
    assert isinstance(resolve("http://h/x/y", "z"), str)
    assert isinstance(resolve("http://h/x/y", "s:t"), str)


def test_rule02_colon_after_slash_is_not_a_scheme():
    """Rule 02: an optional scheme (the text before the first ':' when it comes before any '/'"""
    assert resolve(BASE, "x/y:z") == "http://a/b/c/x/y:z"
    assert resolve(BASE, "//h:8080/x") == "http://h:8080/x"


def test_rule03_colon_after_question_mark_is_not_a_scheme():
    """Rule 03: when it comes before any [...] '?'"""
    assert resolve(BASE, "?a:b") == "http://a/b/c/d;p?a:b"
    assert resolve(BASE, "g?t=1:2") == "http://a/b/c/g?t=1:2"


def test_rule04_colon_after_hash_is_not_a_scheme():
    """Rule 04: when it comes before any [...] or '#')"""
    assert resolve(BASE, "#x:y") == "http://a/b/c/d;p?q#x:y"
    assert resolve(BASE, "g#t:1") == "http://a/b/c/g#t:1"


def test_rule06_authority_ends_at_question_mark():
    """Rule 06: up to the next [...] '?'"""
    assert resolve("http://h?k=v", "g") == "http://h/g"
    assert resolve("ftp://host?x=1", "/p") == "ftp://host/p"


def test_rule07_authority_ends_at_hash():
    """Rule 07: up to the next [...] or '#')"""
    assert resolve("http://h#old", "g") == "http://h/g"
    assert resolve("http://h#old", "") == "http://h"


def test_rule13_dot_segments_removed_when_reference_has_a_scheme():
    """Rule 13: and its path has dot segments removed"""
    assert resolve(BASE, "https://h/x/../y/./z") == "https://h/y/z"
    assert resolve(BASE, "ftp://h/a/b/../../c") == "ftp://h/c"


def test_rule17_dot_segments_removed_when_reference_has_an_authority():
    """Rule 17: path with dot segments removed"""
    assert resolve(BASE, "//h/x/./y/../z") == "http://h/x/z"
    assert resolve("https://a/b", "//h/./k") == "https://h/k"


def test_rule24_empty_base_path_without_authority_gets_no_slash():
    """Rule 24: when the base has an authority"""
    assert resolve("foo:", "g") == "foo:g"
    assert resolve("foo:?q", "x/y") == "foo:x/y"


def test_rule30_fragment_of_the_base_is_never_kept():
    """Rule 30: The fragment always comes from the reference"""
    assert resolve("http://h/p?q#old", "x") == "http://h/x"
    assert resolve("http://h/p#old", "?k") == "http://h/p?k"


def test_rule34_empty_query_keeps_its_question_mark():
    """Rule 34: a present but empty query [...] keeps its '?'"""
    assert resolve(BASE, "g?") == "http://a/b/c/g?"
    assert resolve("http://h/p?", "") == "http://h/p?"


def test_rule35_empty_fragment_keeps_its_hash():
    """Rule 35: a present but empty [...] or fragment keeps its [...] or '#'"""
    assert resolve(BASE, "g#") == "http://a/b/c/g#"
    assert resolve(BASE, "?y#") == "http://a/b/c/d;p?y#"

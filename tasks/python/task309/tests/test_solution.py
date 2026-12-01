import pytest

from src.solution import closest, osa_distance, similarity


def test_worked_examples():
    assert osa_distance("kitten", "sitting") == 3
    assert osa_distance("abcd", "acbd") == 1
    assert osa_distance("ca", "abc") == 3
    assert similarity("kitten", "sitting") == 0.5714
    assert closest("helo", ["hello", "help", "halo", "world"], 1) == ["hello", "help", "halo"]


def test_identical_and_empty_strings():
    assert osa_distance("abc", "abc") == 0
    assert osa_distance("", "abc") == 3
    assert osa_distance("abc", "") == 3
    assert osa_distance("", "") == 0


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        osa_distance("a", 1)
    with pytest.raises(TypeError):
        osa_distance(None, "a")


def test_transposition_counts_as_one():
    assert osa_distance("ab", "ba") == 1
    assert osa_distance("abcdef", "abdcef") == 1
    assert osa_distance("abcdef", "abdcfe") == 2


def test_similarity_edges():
    assert similarity("", "") == 1.0
    assert similarity("a", "") == 0.0
    assert similarity("abc", "abc") == 1.0
    assert similarity("ab", "ba") == 0.5


def test_negative_or_bool_max_distance_raises():
    with pytest.raises(ValueError):
        closest("a", ["a"], -1)
    with pytest.raises(ValueError):
        closest("a", ["a"], True)


def test_symmetry_and_osa_restriction_can_break_the_triangle_inequality():
    assert osa_distance("ca", "ac") == 1 and osa_distance("ac", "abc") == 1
    assert osa_distance("ca", "abc") == 3


def test_symmetry_and_triangle_inequality_on_the_sample_vocabulary():
    words = ["cat", "act", "tack", "", "ta", "ctaa"]
    for x in words:
        for y in words:
            assert osa_distance(x, y) == osa_distance(y, x)
            for z in words:
                assert osa_distance(x, z) <= osa_distance(x, y) + osa_distance(y, z)


def test_closest_orders_by_distance_then_position_and_keeps_duplicates():
    assert closest("abc", ["abd", "abc", "xbc", "abc", "zzz"], 1) == ["abc", "abc", "abd", "xbc"]
    assert closest("abc", ["zzz"], 0) == []
    assert closest("abc", [], 5) == []


def test_substitution_insertion_deletion_boundaries():
    assert osa_distance("abc", "abd") == 1
    assert osa_distance("abc", "abcd") == 1
    assert osa_distance("abcd", "abc") == 1
    assert osa_distance("abc", "xyz") == 3


def test_restricted_edit_examples():
    assert osa_distance("ca", "abc") == 3
    assert osa_distance("abc", "ca") == 3


def test_unicode_characters():
    assert osa_distance("café", "cafe") == 1
    assert osa_distance("naïve", "naive") == 1


def test_max_distance_zero_returns_exact_matches_only():
    assert closest("x", ["x", "y", "x"], 0) == ["x", "x"]


def test_sequence_input_is_rejected_and_repeated_characters_do_not_transpose():
    with pytest.raises(TypeError):
        osa_distance("ab", ["a", "b"])
    with pytest.raises(TypeError):
        osa_distance(["a", "b"], "ab")
    assert osa_distance("xxx", "x") == 2
    assert osa_distance("x", "xxx") == 2
    assert osa_distance("abab", "ab") == 2


def test_every_entry_point_validates_types_even_on_empty_input():
    with pytest.raises(TypeError):
        similarity([], [])
    with pytest.raises(TypeError):
        closest(None, [], 1)
    with pytest.raises(TypeError):
        closest("a", ["a", 3], 1)


def test_type_errors_come_before_max_distance_errors():
    with pytest.raises(TypeError):
        closest(None, [], True)

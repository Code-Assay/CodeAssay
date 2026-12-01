import pytest

from src.solution import closest, osa_distance, similarity


def test_worked_examples():
    assert osa_distance("kitten", "sitting") == 3
    assert osa_distance("abcd", "acbd") == 1
    assert osa_distance("ca", "abc") == 3
    assert similarity("kitten", "sitting") == 0.5714
    assert closest("helo", ["hello", "help", "halo", "world"], 1) == ["hello", "help", "halo"]


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        osa_distance("a", 1)
    with pytest.raises(TypeError):
        osa_distance(None, "a")


def test_similarity_edges():
    assert similarity("", "") == 1.0
    assert similarity("a", "") == 0.0
    assert similarity("abc", "abc") == 1.0
    assert similarity("ab", "ba") == 0.5


def test_symmetry_and_osa_restriction_can_break_the_triangle_inequality():
    assert osa_distance("ca", "ac") == 1 and osa_distance("ac", "abc") == 1
    assert osa_distance("ca", "abc") == 3


def test_closest_orders_by_distance_then_position_and_keeps_duplicates():
    assert closest("abc", ["abd", "abc", "xbc", "abc", "zzz"], 1) == ["abc", "abc", "abd", "xbc"]
    assert closest("abc", ["zzz"], 0) == []
    assert closest("abc", [], 5) == []


def test_restricted_edit_examples():
    assert osa_distance("ca", "abc") == 3
    assert osa_distance("abc", "ca") == 3


def test_max_distance_zero_returns_exact_matches_only():
    assert closest("x", ["x", "y", "x"], 0) == ["x", "x"]


def test_every_entry_point_validates_types_even_on_empty_input():
    with pytest.raises(TypeError):
        similarity([], [])
    with pytest.raises(TypeError):
        closest(None, [], 1)
    with pytest.raises(TypeError):
        closest("a", ["a", 3], 1)

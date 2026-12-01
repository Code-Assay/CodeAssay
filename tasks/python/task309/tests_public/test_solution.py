import pytest

from src.solution import closest, osa_distance, similarity


def test_identical_and_empty_strings():
    assert osa_distance("abc", "abc") == 0
    assert osa_distance("", "abc") == 3
    assert osa_distance("abc", "") == 3
    assert osa_distance("", "") == 0


def test_transposition_counts_as_one():
    assert osa_distance("ab", "ba") == 1
    assert osa_distance("abcdef", "abdcef") == 1
    assert osa_distance("abcdef", "abdcfe") == 2


def test_negative_or_bool_max_distance_raises():
    with pytest.raises(ValueError):
        closest("a", ["a"], -1)
    with pytest.raises(ValueError):
        closest("a", ["a"], True)


def test_symmetry_and_triangle_inequality_on_the_sample_vocabulary():
    words = ["cat", "act", "tack", "", "ta", "ctaa"]
    for x in words:
        for y in words:
            assert osa_distance(x, y) == osa_distance(y, x)
            for z in words:
                assert osa_distance(x, z) <= osa_distance(x, y) + osa_distance(y, z)


def test_substitution_insertion_deletion_boundaries():
    assert osa_distance("abc", "abd") == 1
    assert osa_distance("abc", "abcd") == 1
    assert osa_distance("abcd", "abc") == 1
    assert osa_distance("abc", "xyz") == 3


def test_unicode_characters():
    assert osa_distance("café", "cafe") == 1
    assert osa_distance("naïve", "naive") == 1


def test_sequence_input_is_rejected_and_repeated_characters_do_not_transpose():
    with pytest.raises(TypeError):
        osa_distance("ab", ["a", "b"])
    with pytest.raises(TypeError):
        osa_distance(["a", "b"], "ab")
    assert osa_distance("xxx", "x") == 2
    assert osa_distance("x", "xxx") == 2
    assert osa_distance("abab", "ab") == 2


def test_type_errors_come_before_max_distance_errors():
    with pytest.raises(TypeError):
        closest(None, [], True)

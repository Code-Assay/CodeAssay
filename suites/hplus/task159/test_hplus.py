import pytest

from src.solution import cosine_similarity


def test_rule04_whole_results_are_floats():
    """Rule 4: The return value is always a float"""
    assert isinstance(cosine_similarity([2, 0], [5, 0]), float)
    assert isinstance(cosine_similarity([0, 3], [0, -4]), float)
    assert isinstance(cosine_similarity([2, 0], [0, 7]), float)


def test_rule05_different_lengths_raise_value_error():
    """Rule 5: Raise ValueError if the vectors have different lengths"""
    with pytest.raises(ValueError):
        cosine_similarity([1, 2], [1, 2, 3])
    with pytest.raises(ValueError):
        cosine_similarity([4.0, 5.0, 6.0, 7.0], [4.0])


def test_rule07_zero_magnitude_vector_raises_value_error():
    """Rule 7: or if either vector has zero magnitude (all-zero vector)"""
    with pytest.raises(ValueError):
        cosine_similarity([3, 4], [0, 0])
    with pytest.raises(ValueError):
        cosine_similarity([0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
    with pytest.raises(ValueError):
        cosine_similarity([0], [5])

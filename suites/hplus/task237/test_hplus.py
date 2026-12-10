import pytest

from src.solution import generate_chain


def test_rule04_seed_that_is_not_bytes_raises_type_error():
    """Rule 4: It raises TypeError if seed is not bytes or bytearray"""
    with pytest.raises(TypeError):
        generate_chain("text seed", 2)
    with pytest.raises(TypeError):
        generate_chain(12345, 2)
    with pytest.raises(TypeError):
        generate_chain([1, 2, 3], 1)


def test_rule05_n_below_one_raises_value_error():
    """Rule 5: and ValueError if n < 1"""
    with pytest.raises(ValueError):
        generate_chain(b"pepper", 0)
    with pytest.raises(ValueError):
        generate_chain(b"pepper", -1)
    with pytest.raises(ValueError):
        generate_chain(bytearray(b"pepper"), -50)

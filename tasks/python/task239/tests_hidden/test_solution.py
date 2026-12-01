import random

import pytest

from src.solution import check_policy, generate_password


class FirstAndReverse:
    """Deterministic stand-in: choice returns the first element, shuffle reverses."""

    def choice(self, seq):
        return seq[0]

    def shuffle(self, items):
        items.reverse()


def test_worked_example_with_stub_rng():
    assert generate_password(6, ("lower", "digit"), FirstAndReverse()) == "aaaa0a"
    assert check_policy("aaaa0a", ("lower", "digit", "upper")) == ["upper"]


def test_length_below_class_count_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(3, ("lower", "upper", "digit", "symbol"))


def test_unknown_class_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ("lower", "hex"))
    with pytest.raises(ValueError):
        check_policy("abc", ("hex",))


def test_empty_classes_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ())


def test_duplicate_class_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ("lower", "lower"))


def test_bool_or_non_int_length_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(True, ("lower",))
    with pytest.raises(ValueError):
        generate_password("8", ("lower",))


def test_check_policy_rejects_empty_and_duplicate_classes():
    with pytest.raises(ValueError):
        check_policy("abc", ())
    with pytest.raises(ValueError):
        check_policy("abc", ("lower", "lower"))

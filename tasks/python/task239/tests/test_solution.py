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


def test_every_requested_class_is_present():
    pw = generate_password(12, rng=random.Random(1))
    assert len(pw) == 12
    assert check_policy(pw) == []


def test_length_below_class_count_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(3, ("lower", "upper", "digit", "symbol"))


def test_length_equal_to_class_count_is_allowed():
    pw = generate_password(4, rng=random.Random(2))
    assert len(pw) == 4
    assert check_policy(pw) == []


def test_unknown_class_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ("lower", "hex"))
    with pytest.raises(ValueError):
        check_policy("abc", ("hex",))


def test_same_seed_gives_same_password_and_different_seed_differs():
    a = generate_password(16, rng=random.Random(7))
    b = generate_password(16, rng=random.Random(7))
    c = generate_password(16, rng=random.Random(8))
    assert a == b
    assert a != c


def test_empty_classes_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ())


def test_class_order_controls_the_first_draws():
    stub = FirstAndReverse()
    assert generate_password(2, ("digit", "lower"), stub) == "a0"
    assert generate_password(2, ("lower", "digit"), stub) == "0a"


def test_duplicate_class_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(8, ("lower", "lower"))


def test_check_policy_reports_missing_in_given_order():
    assert check_policy("abc", ("symbol", "digit", "lower", "upper")) == ["symbol", "digit", "upper"]
    assert check_policy("", ("lower",)) == ["lower"]


def test_bool_or_non_int_length_raises_value_error():
    with pytest.raises(ValueError):
        generate_password(True, ("lower",))
    with pytest.raises(ValueError):
        generate_password("8", ("lower",))


def test_default_rng_produces_only_alphabet_characters():
    pw = generate_password(20, ("lower", "symbol"))
    assert len(pw) == 20
    assert all(ch in "abcdefghijklmnopqrstuvwxyz!@#$%^&*()-_=+" for ch in pw)


def test_check_policy_rejects_empty_and_duplicate_classes():
    with pytest.raises(ValueError):
        check_policy("abc", ())
    with pytest.raises(ValueError):
        check_policy("abc", ("lower", "lower"))

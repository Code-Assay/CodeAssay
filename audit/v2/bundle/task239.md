# task239: Policy-Constrained Password Generator

## Description

Implement generate_password(length: int, classes: tuple[str, ...] = ('lower', 'upper', 'digit', 'symbol'), rng=None) -> str and check_policy(password: str, classes: tuple[str, ...] = ('lower', 'upper', 'digit', 'symbol')) -> list[str]. Class alphabets are lower = 'abcdefghijklmnopqrstuvwxyz', upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', digit = '0123456789', symbol = '!@#$%^&*()-_=+'. rng defaults to secrets.SystemRandom() and must provide choice(sequence) and shuffle(list). generate_password builds the password deterministically from rng as follows: first one character per requested class, in the order the classes are given, each drawn with rng.choice(alphabet_of_that_class); then length - len(classes) characters each drawn with rng.choice(union), where union is the concatenation of the requested class alphabets in the given order; then rng.shuffle on the list of characters; the result is the joined string. Errors: length that is not an int (bool excluded) or is smaller than len(classes) raises ValueError; an empty classes tuple raises ValueError; a class name outside the four raises ValueError; a duplicated class name raises ValueError. check_policy returns the names of the requested classes, in the given order, that have no character in password, so [] means the policy is satisfied; it raises ValueError for an unknown class name, for an empty classes tuple, and for a duplicated class name, the same checks generate_password applies. Example: with an rng whose choice always returns the first element and whose shuffle reverses the list, generate_password(6, ('lower', 'digit'), rng) returns 'aaaa0a', and check_policy('aaaa0a', ('lower', 'digit', 'upper')) returns ['upper'].

## Reference solution (src/solution.py)

```python
import secrets

ALPHABETS = {
    "lower": "abcdefghijklmnopqrstuvwxyz",
    "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "digit": "0123456789",
    "symbol": "!@#$%^&*()-_=+",
}
DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")


def _check_classes(classes) -> tuple[str, ...]:
    classes = tuple(classes)
    if not classes:
        raise ValueError("at least one class is required")
    for name in classes:
        if name not in ALPHABETS:
            raise ValueError(f"unknown class: {name}")
    if len(set(classes)) != len(classes):
        raise ValueError("duplicate class name")
    return classes


def generate_password(length: int, classes=DEFAULT_CLASSES, rng=None) -> str:
    classes = _check_classes(classes)
    if not isinstance(length, int) or isinstance(length, bool) or length < len(classes):
        raise ValueError("length must be an int of at least len(classes)")
    if rng is None:
        rng = secrets.SystemRandom()
    union = "".join(ALPHABETS[name] for name in classes)
    chars = [rng.choice(ALPHABETS[name]) for name in classes]
    chars.extend(rng.choice(union) for _ in range(length - len(classes)))
    rng.shuffle(chars)
    return "".join(chars)


def check_policy(password: str, classes=DEFAULT_CLASSES) -> list[str]:
    classes = _check_classes(classes)
    return [name for name in classes if not any(ch in ALPHABETS[name] for ch in password)]
```

## Full test suite (tests/test_solution.py)

```python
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
```

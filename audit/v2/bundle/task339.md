# task339: Assertion Helper with Diff

## Description

Implement assert_equal(actual, expected, message: str = '') -> None and assert_close(a: float, b: float, rel: float = 1e-9, abs: float = 0.0) -> None. assert_equal returns None when actual == expected. Otherwise it raises AssertionError whose message is built from lines joined by newlines: first the message argument when it is not empty; then 'expected: ' + repr(expected) and 'actual: ' + repr(actual); then, when both values are str, the lines of difflib.unified_diff over the two texts split into lines, with fromfile 'expected', tofile 'actual', lineterm '', and n=3; when both values are dicts, the lines 'missing keys: ' + repr(sorted keys only in expected), 'extra keys: ' + repr(sorted keys only in actual), and one line 'changed: <key>: <repr expected> -> <repr actual>' for each shared key with differing values in sorted key order; when both are lists of equal length, one line 'first difference at index N' for the smallest differing index. Keys are sorted by str(key) for the dict case. assert_close returns None when math.isclose(a, b, rel_tol=rel, abs_tol=abs) and otherwise raises AssertionError with the lines 'expected: ' + repr(b), 'actual: ' + repr(a), and 'difference: ' + repr(abs(a - b)); a non-number argument (bool included) raises TypeError; a negative tolerance raises ValueError. Example: assert_equal('a\nb', 'a\nc') raises AssertionError whose message contains the lines '-c' and '+b', and assert_equal({'k': 1}, {'k': 2, 'z': 3}) raises with the lines 'missing keys: [\'z\']', 'extra keys: []', and 'changed: k: 2 -> 1'.

## Reference solution (src/solution.py)

```python
import difflib
import math


def _detail(actual, expected) -> list:
    if isinstance(actual, str) and isinstance(expected, str):
        return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                         fromfile="expected", tofile="actual", lineterm="", n=3))
    if isinstance(actual, dict) and isinstance(expected, dict):
        missing = sorted((k for k in expected if k not in actual), key=str)
        extra = sorted((k for k in actual if k not in expected), key=str)
        lines = [f"missing keys: {missing!r}", f"extra keys: {extra!r}"]
        for key in sorted((k for k in expected if k in actual), key=str):
            if expected[key] != actual[key]:
                lines.append(f"changed: {key}: {expected[key]!r} -> {actual[key]!r}")
        return lines
    if isinstance(actual, list) and isinstance(expected, list) and len(actual) == len(expected):
        for index, (x, y) in enumerate(zip(actual, expected)):
            if x != y:
                return [f"first difference at index {index}"]
    return []


def assert_equal(actual, expected, message: str = "") -> None:
    if actual == expected:
        return None
    lines = [message] if message else []
    lines += [f"expected: {expected!r}", f"actual: {actual!r}"]
    lines += _detail(actual, expected)
    raise AssertionError("\n".join(lines))


def _number(value) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("arguments must be numbers")


def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
    for value in (a, b, rel, abs):
        _number(value)
    if rel < 0 or abs < 0:
        raise ValueError("tolerances must be non-negative")
    if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
        return None
    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import assert_close, assert_equal


def message(fn, *args, **kwargs):
    with pytest.raises(AssertionError) as info:
        fn(*args, **kwargs)
    return str(info.value)


def test_worked_examples():
    text = message(assert_equal, "a\nb", "a\nc")
    lines = text.split("\n")
    assert "-c" in lines and "+b" in lines
    text = message(assert_equal, {"k": 1}, {"k": 2, "z": 3})
    lines = text.split("\n")
    assert "missing keys: ['z']" in lines and "extra keys: []" in lines and "changed: k: 2 -> 1" in lines


def test_equal_values_return_none():
    assert assert_equal(1, 1) is None
    assert assert_equal("x", "x", "msg") is None
    assert assert_close(1.0, 1.0 + 1e-12) is None


def test_message_prefix_and_repr_lines():
    lines = message(assert_equal, 1, 2, "numbers differ").split("\n")
    assert lines[0] == "numbers differ"
    assert lines[1] == "expected: 2" and lines[2] == "actual: 1"
    assert len(lines) == 3


def test_diff_headers_and_context():
    lines = message(assert_equal, "one\ntwo\nthree", "one\n2\nthree").split("\n")
    assert lines[2].startswith("--- expected") and lines[3].startswith("+++ actual")
    assert " one" in lines and "-2" in lines and "+two" in lines and " three" in lines


def test_lists_report_first_difference_only_when_lengths_match():
    lines = message(assert_equal, [1, 2, 3], [1, 9, 3]).split("\n")
    assert lines[-1] == "first difference at index 1"
    lines = message(assert_equal, [1, 2], [1, 2, 3]).split("\n")
    assert len(lines) == 2


def test_assert_close_errors():
    with pytest.raises(TypeError):
        assert_close("1", 1.0)
    with pytest.raises(TypeError):
        assert_close(True, 1.0)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, rel=-1)


def test_dict_keys_sorted_by_str_and_no_changed_line_when_equal():
    lines = message(assert_equal, {2: "a", "b": 1}, {1: "x", "b": 1}).split("\n")
    assert lines[2] == "missing keys: [1]"
    assert lines[3] == "extra keys: [2]"
    assert len(lines) == 4


def test_assert_close_message_lines():
    lines = message(assert_close, 1.0, 1.5).split("\n")
    assert lines == ["expected: 1.5", "actual: 1.0", "difference: 0.5"]


def test_mixed_types_give_only_the_two_repr_lines():
    lines = message(assert_equal, "1", 1).split("\n")
    assert lines == ["expected: 1", "actual: '1'"]


def test_absolute_and_relative_tolerance_boundaries():
    assert assert_close(100.0, 100.0 + 1e-8, rel=1e-9, abs=1e-7) is None
    with pytest.raises(AssertionError):
        assert_close(100.0, 100.0 + 1e-6, rel=1e-9, abs=1e-7)
    assert assert_close(0.0, 1e-10, abs=1e-9) is None


def test_empty_message_is_not_an_empty_first_line():
    lines = message(assert_equal, 1, 2, "").split("\n")
    assert lines[0] == "expected: 2"


def test_ints_accepted_by_assert_close():
    assert assert_close(3, 3) is None
    lines = message(assert_close, 3, 5).split("\n")
    assert lines[2] == "difference: 2"


def test_string_diff_uses_three_context_lines_and_mixed_types_get_no_detail():
    expected = "a\nb\nc\nd\ne\nf\nX"
    actual = "a\nb\nc\nd\ne\nf\nY"
    with pytest.raises(AssertionError) as info:
        assert_equal(actual, expected)
    message = str(info.value)
    assert " d\n" in message and " c\n" not in message
    with pytest.raises(AssertionError) as info:
        assert_equal({}, "x")
    assert "missing keys" not in str(info.value)
    with pytest.raises(AssertionError) as info:
        assert_equal([1], "a")
    assert "first difference" not in str(info.value)


def test_close_tolerance_defaults_and_validation():
    assert_close(1.0, 1.0 + 5e-10)
    with pytest.raises(AssertionError):
        assert_close(1.0, 1.0 + 1.5e-9)
    assert_close(2.0, 2.0, rel=0)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, rel=-1)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, abs=-1)
```

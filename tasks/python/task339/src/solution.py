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

from __future__ import annotations

_TOLERANCE = 1e-9


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _diff(expected: object, actual: object, path: str, out: list[str]) -> None:
    if _is_number(expected) and _is_number(actual):
        # Negate the specified <= test so NaN is reported instead of passing silently.
        if not abs(expected - actual) <= _TOLERANCE:
            out.append(f"{path}: expected {expected!r} got {actual!r}")
        return
    if type(expected) is not type(actual):
        out.append(f"{path}: expected {expected!r} got {actual!r}")
        return
    if isinstance(expected, dict):
        for key in sorted((k for k in expected if k not in actual), key=str):
            out.append(f"{path}: missing key {key}")
        for key in sorted((k for k in actual if k not in expected), key=str):
            out.append(f"{path}: unexpected key {key}")
        for key in sorted((k for k in expected if k in actual), key=str):
            _diff(expected[key], actual[key], f"{path}.{key}", out)
        return
    if isinstance(expected, list):
        if len(expected) != len(actual):
            out.append(f"{path}: length {len(expected)} != {len(actual)}")
        for index, (e, a) in enumerate(zip(expected, actual)):
            _diff(e, a, f"{path}[{index}]", out)
        return
    if expected != actual:
        out.append(f"{path}: expected {expected!r} got {actual!r}")


def diff_paths(expected: object, actual: object) -> list[str]:
    messages: list[str] = []
    _diff(expected, actual, "root", messages)
    return messages


def assert_same(expected: object, actual: object) -> None:
    messages = diff_paths(expected, actual)
    if messages:
        raise AssertionError("\n".join(messages))

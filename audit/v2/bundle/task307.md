# task307: Semantic Version Comparator

## Description

Implement parse_semver(text: str) -> tuple, compare(a: str, b: str) -> int, sort_versions(versions: list[str]) -> list[str], and satisfies(version: str, minimum: str) -> bool following Semantic Versioning 2.0.0. A version is MAJOR.MINOR.PATCH where each part is a non-negative integer without leading zeros (a single 0 is allowed), optionally followed by '-' and a pre-release of dot-separated identifiers and optionally '+' and build metadata of dot-separated identifiers; identifiers contain only ASCII letters, digits, and hyphens and are never empty, and a numeric pre-release identifier must not have leading zeros. parse_semver returns (major, minor, patch, prerelease, build) where prerelease is a tuple of identifiers, numeric ones converted to int and the others kept as str, and build is the raw string after '+' or ''. Anything else, including leading or trailing whitespace (a trailing newline included), a leading 'v', or digits outside ASCII 0-9, raises ValueError; non-str input raises TypeError. sort_versions validates every element with parse_semver first, so a list holding one invalid version raises ValueError too. compare returns -1, 0, or 1 by precedence: major, minor, patch numerically; a version with a pre-release has lower precedence than the same version without; pre-release identifiers compare left to right, two numeric ones numerically, a numeric one lower than an alphanumeric one, two alphanumeric ones by ASCII order, and when all shared identifiers are equal the shorter list is lower; build metadata never affects precedence. sort_versions returns a new list sorted ascending by precedence, keeping input order for equal precedence. satisfies returns compare(version, minimum) >= 0. Example: compare('1.0.0-alpha', '1.0.0') == -1, compare('1.0.0-alpha.1', '1.0.0-alpha.beta') == -1, compare('1.0.0-beta.11', '1.0.0-rc.1') == -1, compare('1.0.0+build.7', '1.0.0') == 0, sort_versions(['1.0.0', '1.0.0-rc.1', '0.9.9']) == ['0.9.9', '1.0.0-rc.1', '1.0.0'].

## Reference solution (src/solution.py)

```python
import functools
import re

_NUM = r"(0|[1-9][0-9]*)"
_IDENT = r"[0-9A-Za-z-]+"
_SEMVER = re.compile(rf"{_NUM}\.{_NUM}\.{_NUM}(?:-({_IDENT}(?:\.{_IDENT})*))?(?:\+({_IDENT}(?:\.{_IDENT})*))?")


def parse_semver(text: str) -> tuple:
    if not isinstance(text, str):
        raise TypeError("version must be a str")
    m = _SEMVER.fullmatch(text)
    if m is None:
        raise ValueError(f"invalid semantic version: {text!r}")
    major, minor, patch, pre, build = m.groups()
    prerelease = []
    for ident in (pre.split(".") if pre else []):
        if ident.isdigit():
            if len(ident) > 1 and ident[0] == "0":
                raise ValueError(f"numeric identifier with leading zero: {ident!r}")
            prerelease.append(int(ident))
        else:
            prerelease.append(ident)
    return int(major), int(minor), int(patch), tuple(prerelease), build or ""


def _cmp_pre(a: tuple, b: tuple) -> int:
    if not a and not b:
        return 0
    if not a:
        return 1
    if not b:
        return -1
    for x, y in zip(a, b):
        if x == y:
            continue
        if isinstance(x, int) and isinstance(y, int):
            return -1 if x < y else 1
        if isinstance(x, int):
            return -1
        if isinstance(y, int):
            return 1
        return -1 if x < y else 1
    return (len(a) > len(b)) - (len(a) < len(b))


def compare(a: str, b: str) -> int:
    pa, pb = parse_semver(a), parse_semver(b)
    if pa[:3] != pb[:3]:
        return -1 if pa[:3] < pb[:3] else 1
    return _cmp_pre(pa[3], pb[3])


def sort_versions(versions: list) -> list:
    for version in versions:
        parse_semver(version)
    return sorted(versions, key=functools.cmp_to_key(compare))


def satisfies(version: str, minimum: str) -> bool:
    return compare(version, minimum) >= 0
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import compare, parse_semver, satisfies, sort_versions


def test_worked_examples():
    assert compare("1.0.0-alpha", "1.0.0") == -1
    assert compare("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1
    assert compare("1.0.0-beta.11", "1.0.0-rc.1") == -1
    assert compare("1.0.0+build.7", "1.0.0") == 0
    assert sort_versions(["1.0.0", "1.0.0-rc.1", "0.9.9"]) == ["0.9.9", "1.0.0-rc.1", "1.0.0"]


def test_parse_fields():
    assert parse_semver("1.2.3") == (1, 2, 3, (), "")
    assert parse_semver("1.2.3-alpha.1.x-y+exp.sha.5114f85") == (1, 2, 3, ("alpha", 1, "x-y"), "exp.sha.5114f85")


def test_invalid_versions_raise_value_error():
    for bad in ("1.2", "01.2.3", "1.2.3-", "1.2.3-a..b", "v1.2.3", " 1.2.3", "1.2.3-01", "1.2.3+", "1.2.3-é"):
        with pytest.raises(ValueError):
            parse_semver(bad)


def test_numeric_fields_compare_numerically_not_lexically():
    assert compare("1.10.0", "1.9.0") == 1
    assert compare("2.0.0", "10.0.0") == -1
    assert compare("1.0.10", "1.0.9") == 1


def test_spec_precedence_chain():
    chain = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
             "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
    for earlier, later in zip(chain, chain[1:]):
        assert compare(earlier, later) == -1
        assert compare(later, earlier) == 1
    assert sort_versions(list(reversed(chain))) == chain


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        parse_semver(123)
    with pytest.raises(TypeError):
        compare("1.0.0", None)


def test_prerelease_shorter_list_is_lower_and_numeric_below_alpha():
    assert compare("1.0.0-a", "1.0.0-a.1") == -1
    assert compare("1.0.0-1", "1.0.0-a") == -1
    assert compare("1.0.0-a", "1.0.0-B") == 1


def test_build_metadata_ignored_and_sort_is_stable():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert sort_versions(["1.0.0+b", "1.0.0+a", "0.1.0"]) == ["0.1.0", "1.0.0+b", "1.0.0+a"]


def test_satisfies():
    assert satisfies("1.2.3", "1.2.3") is True
    assert satisfies("1.2.4", "1.2.3") is True
    assert satisfies("1.2.3-rc.1", "1.2.3") is False
    assert satisfies("2.0.0-alpha", "1.9.9") is True


def test_zero_versions_and_leading_zero_rules():
    assert parse_semver("0.0.0") == (0, 0, 0, (), "")
    assert parse_semver("1.0.0-0.3.7") == (1, 0, 0, (0, 3, 7), "")
    assert parse_semver("1.0.0-x.7.z.92") == (1, 0, 0, ("x", 7, "z", 92), "")


def test_alphanumeric_identifier_with_leading_zero_is_allowed():
    assert parse_semver("1.0.0-0a") == (1, 0, 0, ("0a",), "")
    assert parse_semver("1.0.0+001") == (1, 0, 0, (), "001")


def test_sort_returns_new_list():
    versions = ["1.0.0", "0.1.0"]
    result = sort_versions(versions)
    assert result == ["0.1.0", "1.0.0"]
    assert versions == ["1.0.0", "0.1.0"]


def test_equal_prerelease_versions_compare_as_zero():
    assert compare("1.0.0-rc.1", "1.0.0-rc.1") == 0
    assert compare("1.0.0-alpha.beta", "1.0.0-alpha.beta+build") == 0
    assert satisfies("1.0.0-rc.1", "1.0.0-rc.1") is True


def test_trailing_newline_unicode_digits_and_invalid_singleton_are_rejected():
    for bad in ("1.2.3\n", "1.2.\u0663", "1.2.3-\u0663"):
        with pytest.raises(ValueError):
            parse_semver(bad)
    with pytest.raises(ValueError):
        sort_versions(["invalid"])
    with pytest.raises(ValueError):
        sort_versions(["1.0.0", "1.2.3\n"])
```

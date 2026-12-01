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

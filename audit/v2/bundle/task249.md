# task249: IPv6 Address Normalizer

## Description

Implement expand_ipv6(text: str) -> str and normalize_ipv6(text: str) -> str without using the ipaddress module. An input is a textual IPv6 address made of hexadecimal groups separated by single colons, with at most one '::' standing for one or more zero groups, and optionally an embedded IPv4 address as the final part in dotted decimal form (four decimal numbers 0 to 255), which counts as two groups. expand_ipv6 returns all eight groups written as exactly four lowercase hexadecimal digits each, joined by colons. normalize_ipv6 returns the RFC 5952 form: lowercase hexadecimal, leading zeros removed from every group, the longest run of two or more consecutive zero groups replaced by '::' (the first such run when several have the same length), and a run of a single zero group never compressed; the embedded IPv4 form is not preserved. Both raise ValueError for: more than one '::', a group with more than four hexadecimal digits or with non-hexadecimal characters, an empty group other than those forming '::', a total group count other than eight after expansion, a zone suffix after '%', a prefix after '/', or square brackets. Input that is not a str raises TypeError. Example: normalize_ipv6('2001:0db8:0000:0000:0000:0000:0000:0001') == '2001:db8::1', normalize_ipv6('1:0:0:2:0:0:0:3') == '1:0:0:2::3', and expand_ipv6('::ffff:192.0.2.1') == '0000:0000:0000:0000:0000:ffff:c000:0201'.

## Reference solution (src/solution.py)

```python
import re

_GROUP = re.compile(r"^[0-9A-Fa-f]{1,4}$")


def _ipv4_groups(text: str) -> list[int]:
    parts = text.split(".")
    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
        raise ValueError(f"invalid embedded IPv4: {text!r}")
    a, b, c, d = (int(p) for p in parts)
    return [a << 8 | b, c << 8 | d]


def _parse_side(text: str) -> list[int]:
    if text == "":
        return []
    groups: list[int] = []
    parts = text.split(":")
    for i, part in enumerate(parts):
        if "." in part:
            if i != len(parts) - 1:
                raise ValueError("embedded IPv4 must be the last part")
            groups.extend(_ipv4_groups(part))
        elif _GROUP.fullmatch(part):
            groups.append(int(part, 16))
        else:
            raise ValueError(f"invalid group: {part!r}")
    return groups


def _groups(text: str) -> list[int]:
    if not isinstance(text, str):
        raise TypeError("address must be a str")
    if any(ch in text for ch in "[]%/"):
        raise ValueError("zone, prefix, or brackets are not allowed")
    if text.count("::") > 1:
        raise ValueError("more than one '::'")
    if "::" in text:
        left, right = text.split("::")
        if "." in left:
            raise ValueError("embedded IPv4 must be the last part")
        head, tail = _parse_side(left), _parse_side(right)
        missing = 8 - len(head) - len(tail)
        if missing < 1:
            raise ValueError("'::' must stand for at least one group")
        return head + [0] * missing + tail
    groups = _parse_side(text)
    if len(groups) != 8:
        raise ValueError("an address needs exactly eight groups")
    return groups


def expand_ipv6(text: str) -> str:
    return ":".join(f"{g:04x}" for g in _groups(text))


def normalize_ipv6(text: str) -> str:
    groups = _groups(text)
    best_start, best_len = -1, 0
    i = 0
    while i < 8:
        if groups[i] == 0:
            j = i
            while j < 8 and groups[j] == 0:
                j += 1
            if j - i > best_len:
                best_start, best_len = i, j - i
            i = j
        else:
            i += 1
    hexes = [f"{g:x}" for g in groups]
    if best_len < 2:
        return ":".join(hexes)
    left = ":".join(hexes[:best_start])
    right = ":".join(hexes[best_start + best_len:])
    return f"{left}::{right}"
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import expand_ipv6, normalize_ipv6


def test_worked_examples():
    assert normalize_ipv6("2001:0db8:0000:0000:0000:0000:0000:0001") == "2001:db8::1"
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert expand_ipv6("::ffff:192.0.2.1") == "0000:0000:0000:0000:0000:ffff:c000:0201"


def test_expand_uses_four_lowercase_digits():
    assert expand_ipv6("2001:DB8::1") == "2001:0db8:0000:0000:0000:0000:0000:0001"


def test_two_double_colons_raise_value_error():
    with pytest.raises(ValueError):
        normalize_ipv6("1::2::3")


def test_single_zero_group_is_not_compressed():
    assert normalize_ipv6("2001:db8:0:1:1:1:1:1") == "2001:db8:0:1:1:1:1:1"


def test_first_of_equal_runs_is_compressed():
    assert normalize_ipv6("1:0:0:2:0:0:3:4") == "1::2:0:0:3:4"


def test_wrong_group_count_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8:9")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8::")


def test_all_zero_and_loopback():
    assert normalize_ipv6("0:0:0:0:0:0:0:0") == "::"
    assert normalize_ipv6("::1") == "::1"
    assert normalize_ipv6("1::") == "1::"
    assert expand_ipv6("::") == "0000:0000:0000:0000:0000:0000:0000:0000"


def test_invalid_groups_raise_value_error():
    for bad in ("12345::1", "g::1", "1:::2", ":1:2:3:4:5:6:7", "1:2:3:4:5:6:7:"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)


def test_embedded_ipv4_is_converted_and_not_preserved():
    assert normalize_ipv6("::ffff:192.0.2.128") == "::ffff:c000:280"
    assert normalize_ipv6("64:ff9b::192.0.2.33") == "64:ff9b::c000:221"


def test_zone_prefix_and_brackets_raise_value_error():
    for bad in ("fe80::1%eth0", "2001:db8::/32", "[::1]"):
        with pytest.raises(ValueError):
            normalize_ipv6(bad)


def test_longer_later_run_wins():
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert normalize_ipv6("0:0:1:0:0:0:0:1") == "0:0:1::1"


def test_bad_embedded_ipv4_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("::ffff:256.0.0.1")
    with pytest.raises(ValueError):
        expand_ipv6("::1.2.3.4:5")


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        normalize_ipv6(None)


def test_embedded_255_and_seven_groups_with_double_colon():
    assert normalize_ipv6("::ffff:255.255.255.255") == "::ffff:ffff:ffff"
    assert expand_ipv6("1:2:3:4:5:6:7::") == "0001:0002:0003:0004:0005:0006:0007:0000"
    assert normalize_ipv6("::1:2:3:4:5:6:7") == "0:1:2:3:4:5:6:7"


def test_embedded_ipv4_before_double_colon_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("192.0.2.1::")
    with pytest.raises(ValueError):
        normalize_ipv6("::ffff:192.0.2.1::")


def test_trailing_newline_in_a_group_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8\n")
    with pytest.raises(ValueError):
        normalize_ipv6("::1\n")
```

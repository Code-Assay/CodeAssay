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

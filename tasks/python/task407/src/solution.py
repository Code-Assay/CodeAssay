import os
import re
from fractions import Fraction

_BINARY = ["KiB", "MiB", "GiB", "TiB"]
_DECIMAL = ["kB", "MB", "GB", "TB"]
_UNITS = {u.lower(): 1024 ** (i + 1) for i, u in enumerate(_BINARY)}
_UNITS.update({u.lower(): 1000 ** (i + 1) for i, u in enumerate(_DECIMAL)})
_UNITS["b"] = 1
_UNITS[""] = 1
_SIZE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([A-Za-z]*)\s*$")


def format_size(n: int, binary: bool = True) -> str:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative int")
    base = 1024 if binary else 1000
    units = _BINARY if binary else _DECIMAL
    if n < base:
        return f"{n} B"
    value = Fraction(n)
    unit = None
    for candidate in units:
        value /= base
        unit = candidate
        if value < base:
            break
    try:
        return f"{float(value):.1f} {unit}"
    except OverflowError:
        raise ValueError("n is too large to render") from None


def parse_size(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError("text must be a str")
    match = _SIZE.match(text)
    if not match:
        raise ValueError(f"cannot parse size {text!r}")
    number, unit = match.group(1), match.group(2).lower()
    if unit not in _UNITS:
        raise ValueError(f"unknown unit {match.group(2)!r}")
    return round(Fraction(number) * _UNITS[unit])


def usage_report(root: str, depth: int = 1) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
        raise ValueError("depth must be a non-negative int")
    totals = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
        totals.setdefault(rel, 0)
        size = 0
        for name in filenames:
            full = os.path.join(dirpath, name)
            if not os.path.islink(full) and os.path.isfile(full):
                size += os.path.getsize(full)
        parts = [] if rel == "." else rel.split("/")
        for k in range(len(parts) + 1):
            key = "/".join(parts[:k]) or "."
            totals[key] = totals.get(key, 0) + size
    rows = [(path, total) for path, total in totals.items()
            if path == "." or path.count("/") + 1 <= depth]
    return sorted(rows, key=lambda r: (-r[1], r[0]))

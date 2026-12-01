import csv
import datetime
import re

_INT = re.compile(r"[+-]?[0-9]+")
_FLOAT = re.compile(r"[+-]?([0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)([eE][+-]?[0-9]+)?")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_BOOLS = {"true", "false", "yes", "no"}


def _is_date(value: str) -> bool:
    if not _DATE.fullmatch(value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


_CHECKS = [
    ("int", lambda v: _INT.fullmatch(v) is not None),
    ("float", lambda v: _FLOAT.fullmatch(v) is not None),
    ("bool", lambda v: v.lower() in _BOOLS),
    ("date", _is_date),
]


def _infer_type(values: list[str]) -> str:
    if not values:
        return "str"
    for name, check in _CHECKS:
        if all(check(v) for v in values):
            return name
    return "str"


def infer_schema(path, sample_rows=None, null_values=("", "NA", "null")):
    if sample_rows is not None and sample_rows < 1:
        raise ValueError("sample_rows must be at least 1")
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if not header:
            raise ValueError("file has no header row")
        if len(set(header)) != len(header):
            raise ValueError("duplicate header names")
        values = [[] for _ in header]
        nulls = [0] * len(header)
        examined = 0
        for row in reader:
            if not row:
                continue
            if sample_rows is not None and examined >= sample_rows:
                break
            examined += 1
            for i in range(len(header)):
                if i >= len(row) or row[i] in null_values:
                    nulls[i] += 1
                else:
                    values[i].append(row[i])
    return {
        name: {"type": _infer_type(values[i]), "nulls": nulls[i], "unique": len(set(values[i]))}
        for i, name in enumerate(header)
    }

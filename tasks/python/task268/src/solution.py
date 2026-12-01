import re
from typing import Any, Callable, Iterable


def parse_log(
    lines: Iterable[str],
    pattern: str,
    types: dict[str, Callable[[str], Any]] | None = None,
    on_error: str = "skip",
) -> tuple[list[dict], list[tuple[int, str]]]:
    if on_error not in ("skip", "raise"):
        raise ValueError(f"unknown on_error value: {on_error!r}")
    regex = re.compile(pattern)
    if not regex.groupindex:
        raise ValueError("pattern has no named groups")
    types = types or {}
    records: list[dict] = []
    errors: list[tuple[int, str]] = []
    for number, raw in enumerate(lines, start=1):
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        reason = None
        match = regex.fullmatch(line)
        if match is None:
            reason = "no match"
        else:
            record = match.groupdict()
            for name in regex.groupindex:
                if name in types and record[name] is not None:
                    try:
                        record[name] = types[name](record[name])
                    except Exception:
                        reason = f"bad value for {name}"
                        break
        if reason is None:
            records.append(record)
        elif on_error == "raise":
            raise ValueError(f"line {number}: {reason}")
        else:
            errors.append((number, reason))
    return records, errors

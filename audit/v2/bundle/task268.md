# task268: Log Line Parser

## Description

parse_log(lines: Iterable[str], pattern: str, types: dict[str, Callable[[str], Any]] | None = None, on_error: str = 'skip') -> tuple[list[dict], list[tuple[int, str]]] parses text lines with a regular expression that uses named groups. on_error must be 'skip' or 'raise'; any other value raises ValueError before any line is read. The pattern is compiled with re.compile, and a pattern with no named groups raises ValueError. Lines are numbered from 1 in the order they are read, blank lines included. Each line has trailing '\r' and '\n' characters removed; a line that is then empty or only whitespace is ignored and does not produce a record or an error. Each other line is matched with fullmatch, so text left over after the pattern is a failure. On a match the record is the dict returned by groupdict(), so every named group is a key and a group that did not take part has the value None. Then, in the order the groups appear in the pattern, each group whose name is in types and whose value is not None is replaced by types[name](value); any Exception raised by the converter (subclasses of BaseException that are not Exception, such as KeyboardInterrupt, propagate) is a failure with reason 'bad value for ' followed by the group name, and later groups are not converted. A line that does not match has reason 'no match'. With on_error 'skip', every failed line is appended to the errors list as (line number, reason) and parsing continues; with on_error 'raise', the first failed line raises ValueError whose message contains the decimal line number. The function returns (records, errors) with both lists in line order. Example: parse_log(['a 1', 'b x', '', 'c 3'], r'(?P<k>\w) (?P<n>\d+)', {'n': int}) returns ([{'k': 'a', 'n': 1}, {'k': 'c', 'n': 3}], [(2, 'no match')]).

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import parse_log

PAT = r"(?P<k>\w) (?P<n>\d+)"


def test_example_from_description():
    result = parse_log(["a 1", "b x", "", "c 3"], PAT, {"n": int})
    assert result == ([{"k": "a", "n": 1}, {"k": "c", "n": 3}], [(2, "no match")])


def test_plain_strings_without_types():
    lines = ["2024-01-01 INFO started", "2024-01-02 WARN disk low"]
    records, errors = parse_log(lines, r"(?P<date>\S+) (?P<level>\w+) (?P<msg>.*)")
    assert records == [
        {"date": "2024-01-01", "level": "INFO", "msg": "started"},
        {"date": "2024-01-02", "level": "WARN", "msg": "disk low"},
    ]
    assert errors == []


def test_conversion_failure_is_recorded_with_group_name():
    records, errors = parse_log(["a 12", "b zz", "c 7"], r"(?P<k>\w) (?P<n>\S+)", {"n": int})
    assert records == [{"k": "a", "n": 12}, {"k": "c", "n": 7}]
    assert errors == [(2, "bad value for n")]


def test_raise_mode_reports_line_number():
    with pytest.raises(ValueError) as info:
        parse_log(["a 1", "b 2", "oops", "c 3"], PAT, {"n": int}, on_error="raise")
    assert "3" in str(info.value)


def test_unknown_on_error_raises_before_reading():
    with pytest.raises(ValueError):
        parse_log([], PAT, None, on_error="ignore")


def test_pattern_without_named_groups_raises():
    with pytest.raises(ValueError):
        parse_log(["a 1"], r"(\w) (\d+)")


def test_empty_input_gives_empty_lists():
    assert parse_log([], PAT) == ([], [])
    assert parse_log(iter(()), PAT, {"n": int}, on_error="raise") == ([], [])


def test_blank_lines_are_ignored_but_still_numbered():
    lines = ["", "a 1", "   ", "\n", "bad line"]
    records, errors = parse_log(lines, PAT)
    assert records == [{"k": "a", "n": "1"}]
    assert errors == [(5, "no match")]


def test_trailing_newlines_are_stripped_before_matching():
    lines = ["a 1\n", "b 2\r\n", "c 3"]
    records, errors = parse_log(lines, PAT, {"n": int})
    assert records == [{"k": "a", "n": 1}, {"k": "b", "n": 2}, {"k": "c", "n": 3}]
    assert errors == []


def test_optional_group_missing_is_none_and_not_converted():
    calls = []

    def conv(text):
        calls.append(text)
        return int(text)

    records, errors = parse_log(["a 1", "b"], r"(?P<k>\w)(?: (?P<n>\d+))?", {"n": conv})
    assert records == [{"k": "a", "n": 1}, {"k": "b", "n": None}]
    assert errors == []
    assert calls == ["1"]


def test_raise_mode_on_conversion_failure_and_first_failure_wins():
    def boom(text):
        raise KeyError(text)

    with pytest.raises(ValueError) as info:
        parse_log(["a 1", "b 2", "c 3"], PAT, {"n": boom}, on_error="raise")
    assert "1" in str(info.value)
    records, errors = parse_log(["a 1", "b 2"], PAT, {"n": boom})
    assert records == []
    assert errors == [(1, "bad value for n"), (2, "bad value for n")]


def test_fullmatch_rejects_partial_match_and_generator_input():
    def gen():
        yield "a 1 extra"
        yield "b 2"

    records, errors = parse_log(gen(), PAT, {"n": int})
    assert records == [{"k": "b", "n": 2}]
    assert errors == [(1, "no match")]


def test_reason_names_the_first_failing_conversion():
    pattern = r"(?P<a>\S+) (?P<b>\S+)"
    records, errors = parse_log(["x y"], pattern, types={"a": int, "b": int})
    assert records == []
    assert errors == [(1, "bad value for a")]


def test_base_exceptions_from_converters_propagate():
    def boom(value):
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        parse_log(["a 1"], r"(?P<k>\w) (?P<n>\d+)", {"n": boom})
```

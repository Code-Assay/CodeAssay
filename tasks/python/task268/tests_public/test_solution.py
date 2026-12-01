import pytest

from src.solution import parse_log

PAT = r"(?P<k>\w) (?P<n>\d+)"


def test_plain_strings_without_types():
    lines = ["2024-01-01 INFO started", "2024-01-02 WARN disk low"]
    records, errors = parse_log(lines, r"(?P<date>\S+) (?P<level>\w+) (?P<msg>.*)")
    assert records == [
        {"date": "2024-01-01", "level": "INFO", "msg": "started"},
        {"date": "2024-01-02", "level": "WARN", "msg": "disk low"},
    ]
    assert errors == []


def test_raise_mode_reports_line_number():
    with pytest.raises(ValueError) as info:
        parse_log(["a 1", "b 2", "oops", "c 3"], PAT, {"n": int}, on_error="raise")
    assert "3" in str(info.value)


def test_pattern_without_named_groups_raises():
    with pytest.raises(ValueError):
        parse_log(["a 1"], r"(\w) (\d+)")


def test_blank_lines_are_ignored_but_still_numbered():
    lines = ["", "a 1", "   ", "\n", "bad line"]
    records, errors = parse_log(lines, PAT)
    assert records == [{"k": "a", "n": "1"}]
    assert errors == [(5, "no match")]


def test_optional_group_missing_is_none_and_not_converted():
    calls = []

    def conv(text):
        calls.append(text)
        return int(text)

    records, errors = parse_log(["a 1", "b"], r"(?P<k>\w)(?: (?P<n>\d+))?", {"n": conv})
    assert records == [{"k": "a", "n": 1}, {"k": "b", "n": None}]
    assert errors == []
    assert calls == ["1"]


def test_fullmatch_rejects_partial_match_and_generator_input():
    def gen():
        yield "a 1 extra"
        yield "b 2"

    records, errors = parse_log(gen(), PAT, {"n": int})
    assert records == [{"k": "b", "n": 2}]
    assert errors == [(1, "no match")]


def test_base_exceptions_from_converters_propagate():
    def boom(value):
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        parse_log(["a 1"], r"(?P<k>\w) (?P<n>\d+)", {"n": boom})

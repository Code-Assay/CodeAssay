import pytest

from src.solution import parse_log

PAT = r"(?P<k>\w) (?P<n>\d+)"


def test_rule02_unknown_on_error_raises_before_a_line_is_read():
    """Rule 2: before any line is read"""
    consumed = []

    def source():
        for text in ["p 4", "q 5"]:
            consumed.append(text)
            yield text

    with pytest.raises(ValueError):
        parse_log(source(), PAT, None, "later")
    assert consumed == []


def test_rule03_pattern_without_a_named_group_raises_value_error():
    """Rule 3: a pattern with no named groups raises ValueError"""
    with pytest.raises(ValueError):
        parse_log(["12"], r"\d+")
    with pytest.raises(ValueError):
        parse_log(["x=1", "y=2"], r"([a-z])=(\d)", {"n": int})


def test_rule05_blank_lines_count_in_the_line_numbers():
    """Rule 5: blank lines included"""
    lines = ["", "", "q 9", "", "zzz", "", "", "also bad"]
    records, errors = parse_log(lines, PAT)
    assert errors == [(5, "no match"), (8, "no match")]
    records, errors = parse_log(["", "?"], PAT)
    assert errors == [(2, "no match")]


def test_rule08_whitespace_only_lines_are_ignored():
    """Rule 8: or only whitespace is ignored and does not produce a record or an error"""
    lines = [" ", "m 4", "\t", "  \t ", "n 5", "    \r\n"]
    records, errors = parse_log(lines, PAT)
    assert records == [{"k": "m", "n": "4"}, {"k": "n", "n": "5"}]
    assert errors == []
    records, errors = parse_log(["  ", "x"], r"(?P<all>.*)")
    assert records == [{"all": "x"}]
    assert errors == []


def test_rule09_text_after_the_pattern_is_a_failure():
    """Rule 9: Each other line is matched with fullmatch, so text left over after the pattern is a failure"""
    records, errors = parse_log(["k 7 trailing", "z 15!", "q 5"], PAT)
    assert records == [{"k": "q", "n": "5"}]
    assert errors == [(1, "no match"), (2, "no match")]


def test_rule11_group_that_did_not_take_part_is_a_key_with_none():
    """Rule 11: every named group is a key and a group that did not take part has the value None"""
    records, errors = parse_log(["db:5432", "cache"], r"(?P<host>[a-z]+)(?::(?P<port>\d+))?")
    assert records == [{"host": "db", "port": "5432"}, {"host": "cache", "port": None}]
    assert errors == []
    records, errors = parse_log(["42", "abc"], r"(?P<num>\d+)|(?P<word>[a-z]+)")
    assert records == [{"num": "42", "word": None}, {"num": None, "word": "abc"}]
    assert errors == []


def test_rule12_groups_are_converted_in_pattern_order():
    """Rule 12: in the order the groups appear in the pattern"""
    calls = []

    def recorder(label):
        def convert(text):
            calls.append(label)
            return text

        return convert

    pattern = r"(?P<zeta>\w+),(?P<alpha>\w+),(?P<mid>\w+)"
    types = {"mid": recorder("mid"), "zeta": recorder("zeta"), "alpha": recorder("alpha")}
    parse_log(["a,b,c"], pattern, types)
    assert calls == ["zeta", "alpha", "mid"]
    records, errors = parse_log(["p,q"], r"(?P<y>\w+),(?P<x>\w+)", {"x": int, "y": int})
    assert errors == [(1, "bad value for y")]


def test_rule14_converter_is_not_called_for_a_group_that_is_none():
    """Rule 14: and whose value is not None"""
    records, errors = parse_log(["web:80", "db"], r"(?P<host>[a-z]+)(?::(?P<port>\d+))?", {"port": int})
    assert records == [{"host": "web", "port": 80}, {"host": "db", "port": None}]
    assert errors == []
    records, errors = parse_log(["7", "seven"], r"(?P<num>\d+)|(?P<word>[a-z]+)", {"num": str, "word": str.upper})
    assert records == [{"num": "7", "word": None}, {"num": None, "word": "SEVEN"}]
    assert errors == []


def test_rule16_base_exception_from_a_converter_propagates():
    """Rule 16: (subclasses of BaseException that are not Exception, such as KeyboardInterrupt, propagate)"""

    class Halt(BaseException):
        pass

    def leave(text):
        raise SystemExit(3)

    def halt(text):
        raise Halt()

    with pytest.raises(SystemExit):
        parse_log(["a 1"], PAT, {"n": leave})
    with pytest.raises(Halt):
        parse_log(["b 2", "c 3"], PAT, {"k": halt}, on_error="raise")

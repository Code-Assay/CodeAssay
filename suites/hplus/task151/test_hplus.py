import pytest

from src.solution import parse_fixed_width

CODE_COLOR = [("code", 0, 3), ("color", 3, 5)]


def write_bytes(tmp_path, data, name="records.txt"):
    p = tmp_path / name
    p.write_bytes(data)
    return str(p)


def test_rule02_carriage_return_alone_ends_a_line(tmp_path):
    r"""Rule 2: using universal-newline mode (so '\n', '\r\n', and '\r' all terminate lines)"""
    fields = [("first", 0, 6), ("num", 6, 3)]
    p = write_bytes(tmp_path, b"Dana  041\rEvan  019\r", name="cr.txt")
    assert parse_fixed_width(p, fields) == [
        {"first": "Dana", "num": "041"},
        {"first": "Evan", "num": "019"},
    ]
    q = write_bytes(tmp_path, b"Dana  041\rEvan  019\r\nFaye  007\n", name="mixed.txt")
    assert parse_fixed_width(q, fields) == [
        {"first": "Dana", "num": "041"},
        {"first": "Evan", "num": "019"},
        {"first": "Faye", "num": "007"},
    ]


def test_rule04_empty_lines_are_skipped(tmp_path):
    """Rule 4: For every line, skip it if it is empty"""
    p = write_bytes(tmp_path, b"\nA1 red  \n\n\nB2 green\n\n")
    assert parse_fixed_width(p, CODE_COLOR) == [
        {"code": "A1", "color": "red"},
        {"code": "B2", "color": "green"},
    ]


def test_rule05_lines_of_spaces_or_tabs_are_skipped(tmp_path):
    """Rule 5: or contains only whitespace"""
    p = write_bytes(tmp_path, b"   \nA1 red  \n\t\t\n        \nB2 green\n \t \n")
    assert parse_fixed_width(p, CODE_COLOR) == [
        {"code": "A1", "color": "red"},
        {"code": "B2", "color": "green"},
    ]


def test_rule08_keys_follow_the_order_of_fields(tmp_path):
    """Rule 8: Field order in the output dict follows the order of `fields`"""
    p = write_bytes(tmp_path, b"S-10bin7  12\nS-11bin2   3\n")
    rows = parse_fixed_width(p, [("qty", 8, 4), ("sku", 0, 4), ("bin", 4, 4)])
    assert [list(r.keys()) for r in rows] == [["qty", "sku", "bin"], ["qty", "sku", "bin"]]
    rows = parse_fixed_width(p, [("bin", 4, 4), ("qty", 8, 4), ("sku", 0, 4)])
    assert [list(r.keys()) for r in rows] == [["bin", "qty", "sku"], ["bin", "qty", "sku"]]


def test_rule10_missing_file_raises_file_not_found(tmp_path):
    """Rule 10: Raises FileNotFoundError if `path` does not exist"""
    with pytest.raises(FileNotFoundError):
        parse_fixed_width(str(tmp_path / "missing.fw"), CODE_COLOR)
    with pytest.raises(FileNotFoundError):
        parse_fixed_width(str(tmp_path / "absent" / "records.dat"), [("code", 0, 3)])


def test_rule12_negative_start_raises_value_error(tmp_path):
    """Rule 12: or if any field has start < 0"""
    p = write_bytes(tmp_path, b"A1 red  \n")
    with pytest.raises(ValueError):
        parse_fixed_width(p, [("code", 0, 3), ("tail", -2, 2)])
    with pytest.raises(ValueError):
        parse_fixed_width(p, [("far", -10, 4)])

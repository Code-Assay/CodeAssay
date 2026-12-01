import os

import pytest

from src.solution import append_rows, read_rows


def test_worked_example(tmp_path):
    p = str(tmp_path / "t.csv")
    assert append_rows(p, ["id", "name"], [[1, "a"], [2, "b, c"]]) == 2
    assert append_rows(p, ["id", "name"], [[3, "d"]]) == 1
    assert read_rows(p) == [{"id": "1", "name": "a"}, {"id": "2", "name": "b, c"}, {"id": "3", "name": "d"}]
    with pytest.raises(ValueError):
        append_rows(p, ["id"], [[4]])
    assert len(read_rows(p)) == 3


def test_creates_file_with_header_even_for_zero_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    assert append_rows(p, ["a", "b"], []) == 0
    with open(p, newline="", encoding="utf-8") as fh:
        assert fh.read() == "a,b\r\n"
    assert read_rows(p) == []


def test_bad_header_raises_and_creates_nothing(tmp_path):
    p = str(tmp_path / "t.csv")
    for header in ([], ["a", "a"], ["a", ""], ["a", 1], "ab", None):
        with pytest.raises(ValueError):
            append_rows(p, header, [])
    assert not os.path.exists(p)


def test_bad_row_raises_before_any_write(tmp_path):
    p = str(tmp_path / "t.csv")
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[1, 2], [3]])
    assert not os.path.exists(p)
    append_rows(p, ["a", "b"], [[1, 2]])
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[3, 4], (5, 6)])
    assert read_rows(p) == [{"a": "1", "b": "2"}]


def test_header_mismatch_writes_nothing(tmp_path):
    p = str(tmp_path / "t.csv")
    append_rows(p, ["a", "b"], [[1, 2]])
    with pytest.raises(ValueError):
        append_rows(p, ["b", "a"], [[3, 4]])
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b", "c"], [[3, 4, 5]])
    assert read_rows(p) == [{"a": "1", "b": "2"}]


def test_quoting_round_trips(tmp_path):
    p = str(tmp_path / "t.csv")
    cells = ['he said "hi"', "line1\nline2", "a,b", " padded ", ""]
    append_rows(p, ["v"], [[c] for c in cells])
    assert [r["v"] for r in read_rows(p)] == cells


def test_values_are_strings(tmp_path):
    p = str(tmp_path / "t.csv")
    append_rows(p, ["n", "f", "b", "none"], [[1, 2.5, True, None]])
    assert read_rows(p) == [{"n": "1", "f": "2.5", "b": "True", "none": "None"}]


def test_missing_file_read_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_rows(str(tmp_path / "missing.csv"))


def test_empty_existing_file_is_read_as_no_rows(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("", encoding="utf-8")
    assert read_rows(str(p)) == []


def test_unicode_and_many_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    rows = [[i, f"näme {i}"] for i in range(200)]
    assert append_rows(p, ["id", "name"], rows) == 200
    got = read_rows(p)
    assert len(got) == 200
    assert got[199] == {"id": "199", "name": "näme 199"}


def test_quoted_header_in_existing_file_matches(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text('"a,1",b\r\nx,y\r\n', encoding="utf-8")
    assert append_rows(str(p), ["a,1", "b"], [["q", "r"]]) == 1
    assert read_rows(str(p)) == [{"a,1": "x", "b": "y"}, {"a,1": "q", "b": "r"}]


def test_existing_file_without_final_newline_gets_a_new_row(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a\n1", encoding="utf-8")
    assert append_rows(str(p), ["a"], [[2]]) == 1
    assert read_rows(str(p)) == [{"a": "1"}, {"a": "2"}]


def test_one_byte_header_without_newline_gets_a_terminator(tmp_path):
    p = tmp_path / "one.csv"
    p.write_bytes(b"a")
    assert append_rows(str(p), ["a"], [[1]]) == 1
    assert read_rows(str(p)) == [{"a": "1"}]

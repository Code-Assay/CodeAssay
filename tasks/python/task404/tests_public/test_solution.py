import os

import pytest

from src.solution import append_rows, read_rows


def test_creates_file_with_header_even_for_zero_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    assert append_rows(p, ["a", "b"], []) == 0
    with open(p, newline="", encoding="utf-8") as fh:
        assert fh.read() == "a,b\r\n"
    assert read_rows(p) == []


def test_bad_row_raises_before_any_write(tmp_path):
    p = str(tmp_path / "t.csv")
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[1, 2], [3]])
    assert not os.path.exists(p)
    append_rows(p, ["a", "b"], [[1, 2]])
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[3, 4], (5, 6)])
    assert read_rows(p) == [{"a": "1", "b": "2"}]


def test_quoting_round_trips(tmp_path):
    p = str(tmp_path / "t.csv")
    cells = ['he said "hi"', "line1\nline2", "a,b", " padded ", ""]
    append_rows(p, ["v"], [[c] for c in cells])
    assert [r["v"] for r in read_rows(p)] == cells


def test_missing_file_read_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_rows(str(tmp_path / "missing.csv"))


def test_unicode_and_many_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    rows = [[i, f"näme {i}"] for i in range(200)]
    assert append_rows(p, ["id", "name"], rows) == 200
    got = read_rows(p)
    assert len(got) == 200
    assert got[199] == {"id": "199", "name": "näme 199"}


def test_existing_file_without_final_newline_gets_a_new_row(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a\n1", encoding="utf-8")
    assert append_rows(str(p), ["a"], [[2]]) == 1
    assert read_rows(str(p)) == [{"a": "1"}, {"a": "2"}]

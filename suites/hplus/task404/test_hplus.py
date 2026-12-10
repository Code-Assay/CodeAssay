import csv
import os

import pytest

from src.solution import append_rows, read_rows


def test_rule07_row_that_is_not_a_list_raises_value_error(tmp_path):
    """Rule 7: Every row must be a list [...] a bad row raises ValueError"""
    for i, bad in enumerate([("x", "y"), "xy", {"k": "x", "n": "y"}]):
        with pytest.raises(ValueError):
            append_rows(str(tmp_path / f"rows{i}.csv"), ["k", "n"], [bad])


def test_rule08_row_of_another_length_raises_value_error(tmp_path):
    """Rule 8: whose length equals len(header)"""
    with pytest.raises(ValueError):
        append_rows(str(tmp_path / "short.csv"), ["k", "n", "z"], [["x", "y"]])
    with pytest.raises(ValueError):
        append_rows(str(tmp_path / "long.csv"), ["k", "n", "z"], [["x", "y", "z", "w"]])
    with pytest.raises(ValueError):
        append_rows(str(tmp_path / "none.csv"), ["k"], [[]])


def test_rule09_bad_row_leaves_no_new_file_and_no_partial_write(tmp_path):
    """Rule 9: before anything is written or created"""
    new = str(tmp_path / "new.csv")
    with pytest.raises(ValueError):
        append_rows(new, ["k", "n"], [["x", "y"], ["only-one"]])
    assert not os.path.exists(new)
    old = str(tmp_path / "old.csv")
    append_rows(old, ["k", "n"], [["x", "y"]])
    with open(old, "rb") as fh:
        before = fh.read()
    with pytest.raises(ValueError):
        append_rows(old, ["k", "n"], [["p", "q"], ["r", "s"], ["t"]])
    with open(old, "rb") as fh:
        assert fh.read() == before


def test_rule15_rows_are_written_in_utf8(tmp_path):
    """Rule 15: and UTF-8"""
    p = str(tmp_path / "u.csv")
    words = ["Zürich", "café", "Łódź", "naïve €5"]
    append_rows(p, ["city", "note"], [words[:2], words[2:]])
    with open(p, "rb") as fh:
        text = fh.read().decode("utf-8")
    for word in words:
        assert word in text


def test_rule19_zero_rows_still_create_the_file_with_its_header(tmp_path):
    """Rule 19: (0 is allowed and still creates the file with its header)"""
    p = str(tmp_path / "empty.csv")
    assert append_rows(p, ["k", "n", "z"], []) == 0
    assert os.path.exists(p)
    with open(p, newline="", encoding="utf-8") as fh:
        assert list(csv.reader(fh)) == [["k", "n", "z"]]


def test_rule24_file_with_only_a_header_reads_as_an_empty_list(tmp_path):
    """Rule 24: and returns [] for a file that holds only a header"""
    p = tmp_path / "h.csv"
    p.write_bytes(b"k,n\r\n")
    assert read_rows(str(p)) == []
    q = str(tmp_path / "made.csv")
    append_rows(q, ["only"], [])
    assert read_rows(q) == []


def test_rule25_read_rows_of_a_missing_file_raises_file_not_found_error(tmp_path):
    """Rule 25: a missing file raises FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        read_rows(str(tmp_path / "absent.csv"))
    with pytest.raises(FileNotFoundError):
        read_rows(str(tmp_path / "nowhere" / "absent.csv"))

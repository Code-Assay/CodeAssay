import os

import pytest

from src.solution import join_files, split_file


def test_rule03_existing_dest_dir_is_accepted(tmp_path):
    """Rule 3: with os.makedirs(exist_ok=True)"""
    src = tmp_path / "notes.txt"
    src.write_bytes(b"0123456789")
    dest = tmp_path / "pieces"
    dest.mkdir()
    parts = split_file(str(src), 4, str(dest))
    assert parts == [os.path.join(str(dest), "notes.txt.part00" + str(i)) for i in range(3)]
    assert [open(p, "rb").read() for p in parts] == [b"0123", b"4567", b"89"]
    other = tmp_path / "second.dat"
    other.write_bytes(b"xy")
    again = split_file(str(other), 1, str(dest))
    assert [open(p, "rb").read() for p in again] == [b"x", b"y"]


def test_rule10_missing_source_raises_file_not_found_error(tmp_path):
    """Rule 10: raises FileNotFoundError if `path` does not exist"""
    existing = tmp_path / "parts"
    existing.mkdir()
    with pytest.raises(FileNotFoundError):
        split_file(str(tmp_path / "gone.dat"), 16, str(existing))
    with pytest.raises(FileNotFoundError):
        split_file(str(tmp_path / "no_dir" / "gone.dat"), 1, str(tmp_path / "new_parts"))


def test_rule11_parts_are_joined_in_the_given_order(tmp_path):
    """Rule 11: concatenates the raw bytes of each file in `parts`, in the given order, into a single new file at `dest`"""
    a = tmp_path / "a.part"
    b = tmp_path / "b.part"
    c = tmp_path / "c.part"
    a.write_bytes(b"first\r\n")
    b.write_bytes(b"\x00\xff\x10")
    c.write_bytes(b"last\n")
    dest = tmp_path / "whole.bin"
    join_files([str(c), str(a), str(b)], str(dest))
    assert dest.read_bytes() == b"last\nfirst\r\n\x00\xff\x10"
    other = tmp_path / "pair.bin"
    join_files([str(b), str(a)], str(other))
    assert other.read_bytes() == b"\x00\xff\x10first\r\n"

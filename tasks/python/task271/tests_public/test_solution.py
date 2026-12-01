import os
import struct

import pytest

from src.solution import RecordFile


def test_sequential_appends_and_iteration(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<hd") as r:
        assert r.append(1, 1.5) == 0
        assert r.append(2, 2.5) == 1
        assert r.append(3, 3.5) == 2
        assert r.count == 3
        assert list(r) == [(1, 1.5), (2, 2.5), (3, 3.5)]
        assert r.read(2) == (3, 3.5)


def test_read_out_of_range_raises(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i") as r:
        r.append(5)
        with pytest.raises(IndexError):
            r.read(1)
        with pytest.raises(IndexError):
            r.read(-1)
        assert r.read(0) == (5,)


def test_bad_file_size_raises_at_open(tmp_path):
    p = tmp_path / "r.bin"
    p.write_bytes(b"\x00" * 7)
    with pytest.raises(ValueError):
        RecordFile(str(p), "<i")
    p.write_bytes(b"\x00" * 8)
    with RecordFile(str(p), "<i") as r:
        assert r.count == 2


def test_truncate_rules(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i") as r:
        for i in range(5):
            r.append(i)
        r.truncate(7)
        assert r.count == 5
        r.truncate(5)
        assert r.count == 5
        r.truncate(2)
        assert r.count == 2
        assert list(r) == [(0,), (1,)]
        with pytest.raises(IndexError):
            r.read(2)
        with pytest.raises(ValueError):
            r.truncate(-1)
        r.truncate(0)
        assert r.count == 0
        assert list(r) == []
    assert os.path.getsize(p) == 0


def test_long_bytes_are_cut_to_field_width(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<8s") as r:
        r.append(b"abcdefghij")
        r.append(b"")
        assert r.read(0) == (b"abcdefgh",)
        assert r.read(1) == (b"\x00" * 8,)


def test_write_out_of_range_raises_and_does_not_append(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i") as r:
        r.append(1)
        with pytest.raises(IndexError):
            r.write(1, 2)
        with pytest.raises(IndexError):
            r.write(-1, 2)
        with pytest.raises(IndexError):
            r.write(1, "not packable either")
        assert r.count == 1
        assert list(r) == [(1,)]
    assert os.path.getsize(p) == 4


def test_every_operation_after_close_raises_even_on_an_empty_file(tmp_path):
    r = RecordFile(str(tmp_path / "e.bin"), "<i")
    r.close()
    r.close()
    assert r.count == 0
    with pytest.raises(ValueError):
        list(r)
    with pytest.raises(ValueError):
        r.truncate(0)
    with pytest.raises(ValueError):
        r.append(1)
    with pytest.raises(ValueError):
        with r:
            pass

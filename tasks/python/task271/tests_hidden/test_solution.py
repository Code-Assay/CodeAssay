import os
import struct

import pytest

from src.solution import RecordFile


def test_example_from_description(tmp_path):
    p = str(tmp_path / "r.bin")
    r = RecordFile(p, "<i8s")
    assert r.append(1, b"abc") == 0
    assert r.read(0) == (1, b"abc\x00\x00\x00\x00\x00")
    assert r.count == 1
    r.close()


def test_write_in_place_keeps_count(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i4s") as r:
        r.append(1, b"a")
        r.append(2, b"b")
        r.write(0, 9, b"zz")
        assert r.count == 2
        assert list(r) == [(9, b"zz\x00\x00"), (2, b"b\x00\x00\x00")]
    assert os.path.getsize(p) == 2 * struct.calcsize("<i4s")


def test_wrong_value_count_or_type_raises_value_error(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i8s") as r:
        with pytest.raises(ValueError):
            r.append(1)
        with pytest.raises(ValueError):
            r.append(1, b"a", 2)
        with pytest.raises(ValueError):
            r.append("one", b"a")
        assert r.count == 0
        r.append(1, b"a")
        with pytest.raises(ValueError):
            r.write(0, "x", b"a")
        assert r.read(0) == (1, b"a" + b"\x00" * 7)
    assert os.path.getsize(p) == struct.calcsize("<i8s")


def test_new_file_is_empty_and_created(tmp_path):
    p = tmp_path / "new.bin"
    assert not p.exists()
    with RecordFile(str(p), "<i") as r:
        assert r.count == 0
        assert list(r) == []
    assert p.exists()
    assert p.stat().st_size == 0


def test_reopen_sees_persisted_records(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i8s") as r:
        r.append(1, b"one")
        r.append(2, b"two")
        r.write(1, 22, b"TWO")
    with RecordFile(p, "<i8s") as again:
        assert again.count == 2
        assert list(again) == [(1, b"one\x00\x00\x00\x00\x00"), (22, b"TWO\x00\x00\x00\x00\x00")]
        assert again.append(3, b"three") == 2
    with RecordFile(p, "<i8s") as third:
        assert third.count == 3
        assert third.read(2) == (3, b"three\x00\x00\x00")


def test_context_manager_closes_and_later_use_raises(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i") as r:
        r.append(1)
    with pytest.raises(ValueError):
        r.read(0)
    with pytest.raises(ValueError):
        r.append(2)
    with pytest.raises(ValueError):
        list(r)
    with RecordFile(p, "<i") as again:
        assert again.count == 1


def test_context_manager_does_not_swallow_exceptions(tmp_path):
    with pytest.raises(RuntimeError):
        with RecordFile(str(tmp_path / "r.bin"), "<i") as r:
            r.append(1)
            raise RuntimeError("inside")


def test_zero_size_format_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        RecordFile(str(tmp_path / "z.bin"), "")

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


def test_sequential_appends_and_iteration(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<hd") as r:
        assert r.append(1, 1.5) == 0
        assert r.append(2, 2.5) == 1
        assert r.append(3, 3.5) == 2
        assert r.count == 3
        assert list(r) == [(1, 1.5), (2, 2.5), (3, 3.5)]
        assert r.read(2) == (3, 3.5)


def test_write_in_place_keeps_count(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i4s") as r:
        r.append(1, b"a")
        r.append(2, b"b")
        r.write(0, 9, b"zz")
        assert r.count == 2
        assert list(r) == [(9, b"zz\x00\x00"), (2, b"b\x00\x00\x00")]
    assert os.path.getsize(p) == 2 * struct.calcsize("<i4s")


def test_read_out_of_range_raises(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<i") as r:
        r.append(5)
        with pytest.raises(IndexError):
            r.read(1)
        with pytest.raises(IndexError):
            r.read(-1)
        assert r.read(0) == (5,)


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


def test_bad_file_size_raises_at_open(tmp_path):
    p = tmp_path / "r.bin"
    p.write_bytes(b"\x00" * 7)
    with pytest.raises(ValueError):
        RecordFile(str(p), "<i")
    p.write_bytes(b"\x00" * 8)
    with RecordFile(str(p), "<i") as r:
        assert r.count == 2


def test_new_file_is_empty_and_created(tmp_path):
    p = tmp_path / "new.bin"
    assert not p.exists()
    with RecordFile(str(p), "<i") as r:
        assert r.count == 0
        assert list(r) == []
    assert p.exists()
    assert p.stat().st_size == 0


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


def test_long_bytes_are_cut_to_field_width(tmp_path):
    p = str(tmp_path / "r.bin")
    with RecordFile(p, "<8s") as r:
        r.append(b"abcdefghij")
        r.append(b"")
        assert r.read(0) == (b"abcdefgh",)
        assert r.read(1) == (b"\x00" * 8,)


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


def test_context_manager_does_not_swallow_exceptions(tmp_path):
    with pytest.raises(RuntimeError):
        with RecordFile(str(tmp_path / "r.bin"), "<i") as r:
            r.append(1)
            raise RuntimeError("inside")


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


def test_zero_size_format_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        RecordFile(str(tmp_path / "z.bin"), "")

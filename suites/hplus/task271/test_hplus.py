import struct

import pytest

from src.solution import RecordFile


def test_rule01_file_holds_the_records_as_packed_by_struct(tmp_path):
    """Rule 1: every record is packed with struct.Struct(fmt)"""
    p = tmp_path / "out.bin"
    r = RecordFile(str(p), "<hI")
    r.append(7, 70000)
    r.append(-2, 5)
    r.close()
    assert p.read_bytes() == struct.pack("<hI", 7, 70000) + struct.pack("<hI", -2, 5)
    q = tmp_path / "made.bin"
    q.write_bytes(struct.pack(">i3s", 1, b"abc") + struct.pack(">i3s", 2, b"xyz"))
    r = RecordFile(str(q), ">i3s")
    assert r.count == 2
    assert r.read(0) == (1, b"abc")
    assert r.read(1) == (2, b"xyz")
    r.close()


def test_rule05_file_size_not_a_multiple_of_the_record_size_raises(tmp_path):
    """Rule 5: a file whose size is not a multiple of the record size raises ValueError at open"""
    p = tmp_path / "odd.bin"
    p.write_bytes(b"\x01" * 10)
    with pytest.raises(ValueError):
        RecordFile(str(p), "<i4s")
    p.write_bytes(b"\x01" * 3)
    with pytest.raises(ValueError):
        RecordFile(str(p), "<h")
    with pytest.raises(ValueError):
        RecordFile(str(p), "<q")


def test_rule10_write_returns_none(tmp_path):
    """Rule 10: write(index: int, *values) -> None"""
    r = RecordFile(str(tmp_path / "w.bin"), "<i")
    r.append(1)
    r.append(2)
    assert r.write(1, 5) is None
    assert r.write(0, 6) is None
    r.close()


def test_rule14_assignment_does_not_change_count(tmp_path):
    """Rule 14: read-only"""
    r = RecordFile(str(tmp_path / "c.bin"), "<i")
    r.append(10)
    r.append(20)
    try:
        r.count = 7
    except Exception:
        pass
    assert r.count == 2
    r.close()


def test_rule17_truncate_returns_none(tmp_path):
    """Rule 17: truncate(n: int) -> None"""
    r = RecordFile(str(tmp_path / "t.bin"), "<i")
    for value in (1, 2, 3):
        r.append(value)
    assert r.truncate(2) is None
    assert r.truncate(9) is None
    r.close()


def test_rule18_truncate_keeps_the_first_records(tmp_path):
    """Rule 18: keeps the first n records and drops the rest"""
    p = str(tmp_path / "k.bin")
    r = RecordFile(p, "<h2s")
    for i, tag in enumerate((b"aa", b"bb", b"cc", b"dd")):
        r.append(i, tag)
    r.truncate(3)
    assert r.count == 3
    assert list(r) == [(0, b"aa"), (1, b"bb"), (2, b"cc")]
    r.truncate(1)
    assert r.count == 1
    assert list(r) == [(0, b"aa")]
    r.close()
    again = RecordFile(p, "<h2s")
    assert again.count == 1
    assert again.read(0) == (0, b"aa")
    again.close()


def test_rule19_truncate_with_negative_n_raises_value_error(tmp_path):
    """Rule 19: n < 0 raises ValueError"""
    r = RecordFile(str(tmp_path / "n.bin"), "<i")
    r.append(1)
    r.append(2)
    for n in (-1, -5):
        with pytest.raises(ValueError):
            r.truncate(n)
    r.close()


def test_rule20_truncate_at_or_above_count_changes_nothing(tmp_path):
    """Rule 20: and n >= count leaves the file unchanged"""
    p = str(tmp_path / "u.bin")
    r = RecordFile(p, "<i")
    for value in (4, 5, 6):
        r.append(value)
    r.truncate(3)
    r.truncate(10)
    assert r.count == 3
    assert list(r) == [(4,), (5,), (6,)]
    r.close()
    again = RecordFile(p, "<i")
    assert again.count == 3
    assert list(again) == [(4,), (5,), (6,)]
    again.close()


def test_rule21_negative_index_raises_index_error(tmp_path):
    """Rule 21: An index that is negative [...] raises IndexError in read and write"""
    r = RecordFile(str(tmp_path / "i.bin"), "<h")
    for value in (10, 20, 30):
        r.append(value)
    for index in (-1, -3, -4):
        with pytest.raises(IndexError):
            r.read(index)
        with pytest.raises(IndexError):
            r.write(index, 99)
    r.close()


def test_rule22_index_at_or_above_count_raises_index_error(tmp_path):
    """Rule 22: or >= count raises IndexError in read and write"""
    r = RecordFile(str(tmp_path / "j.bin"), "<h")
    with pytest.raises(IndexError):
        r.read(0)
    for value in (10, 20, 30):
        r.append(value)
    for index in (3, 4, 100):
        with pytest.raises(IndexError):
            r.read(index)
        with pytest.raises(IndexError):
            r.write(index, 99)
    r.close()


def test_rule23_bad_index_is_reported_before_values_that_cannot_be_packed(tmp_path):
    """Rule 23: and the index is checked before the values are packed"""
    r = RecordFile(str(tmp_path / "o.bin"), "<i4s")
    r.append(1, b"a")
    with pytest.raises(IndexError):
        r.write(5, 1)
    with pytest.raises(IndexError):
        r.write(-2, 1, b"a", 3)
    with pytest.raises(IndexError):
        r.write(1, b"a", 1)
    r.close()


def test_rule28_long_bytes_value_is_cut_to_the_field_width(tmp_path):
    """Rule 28: and a long one is cut to the field width"""
    r = RecordFile(str(tmp_path / "b.bin"), "<h3s")
    r.append(1, b"abcdef")
    assert r.read(0) == (1, b"abc")
    r.write(0, 2, b"wxyz")
    assert r.read(0) == (2, b"wxy")
    r.close()


def test_rule30_close_can_be_called_again(tmp_path):
    """Rule 30: close() closes the file and may be called again without effect"""
    r = RecordFile(str(tmp_path / "x.bin"), "<i")
    r.append(3)
    r.close()
    r.close()
    r.close()
    s = RecordFile(str(tmp_path / "y.bin"), "<i")
    with s:
        s.append(4)
    s.close()
    t = RecordFile(str(tmp_path / "z.bin"), "<i")
    with t:
        t.close()


def test_rule33_closed_instance_raises_for_operations_that_would_do_nothing(tmp_path):
    """Rule 33: even when they would do nothing"""
    r = RecordFile(str(tmp_path / "full.bin"), "<i")
    r.append(1)
    r.append(2)
    r.close()
    with pytest.raises(ValueError):
        r.truncate(2)
    with pytest.raises(ValueError):
        r.truncate(50)
    with pytest.raises(ValueError):
        with r:
            pass
    empty = RecordFile(str(tmp_path / "empty.bin"), "<i")
    empty.close()
    with pytest.raises(ValueError):
        for _ in empty:
            pass


def test_rule34_count_after_close_is_the_last_number_of_records(tmp_path):
    """Rule 34: while count keeps returning the last known number of records"""
    r = RecordFile(str(tmp_path / "a.bin"), "<i")
    for value in (1, 2, 3):
        r.append(value)
    r.close()
    assert r.count == 3
    s = RecordFile(str(tmp_path / "b.bin"), "<i")
    with s:
        s.append(9)
    assert s.count == 1

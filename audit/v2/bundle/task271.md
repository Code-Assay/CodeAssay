# task271: Fixed-Record Binary File

## Description

RecordFile(path: str, fmt: str) stores fixed-size records in a binary file at path, where every record is packed with struct.Struct(fmt) and the record size is that Struct's size. The constructor creates the file when it is absent and otherwise opens it for reading and writing; a file whose size is not a multiple of the record size raises ValueError at open. Records are numbered from 0 in file order. append(*values) -> int packs the values, writes them at the end, flushes, and returns the index of the new record. read(index: int) -> tuple returns the unpacked record. write(index: int, *values) -> None overwrites the record at index in place and flushes; the count does not change. count is a read-only property with the number of records. Iterating over the instance yields every record as a tuple from index 0 upward. truncate(n: int) -> None keeps the first n records and drops the rest; n < 0 raises ValueError and n >= count leaves the file unchanged. An index that is negative or >= count raises IndexError in read and write, and the index is checked before the values are packed. A struct.error raised while packing, because the number of values is wrong or a value has the wrong type, is turned into ValueError and nothing is written. Bytes fields follow struct rules, so a short value is padded with zero bytes and a long one is cut to the field width, and read returns the stored bytes as they are. close() closes the file and may be called again without effect, and the instance is a context manager whose __exit__ calls close(); after close, append, read, write, truncate, iteration, and entering the context manager raise ValueError even when they would do nothing, while count keeps returning the last known number of records. A fmt whose record size is 0 (such as the empty string) raises ValueError in the constructor. Data is flushed after each append, write and truncate, so a second RecordFile opened on the same path after close sees the same records. Example: r = RecordFile(p, '<i8s'); r.append(1, b'abc') returns 0; r.read(0) returns (1, b'abc\x00\x00\x00\x00\x00'); r.count is 1.

## Reference solution (src/solution.py)

```python
import os
import struct


class RecordFile:
    def __init__(self, path: str, fmt: str):
        self._struct = struct.Struct(fmt)
        if self._struct.size == 0:
            raise ValueError("fmt must describe a record of at least one byte")
        self._fh = open(path, "r+b" if os.path.exists(path) else "w+b")
        size = os.fstat(self._fh.fileno()).st_size
        if size % self._struct.size:
            self._fh.close()
            raise ValueError("file size is not a multiple of the record size")
        self._count = size // self._struct.size

    def _pack(self, values) -> bytes:
        try:
            return self._struct.pack(*values)
        except struct.error as exc:
            raise ValueError(str(exc)) from None

    def _ensure_open(self) -> None:
        if self._fh.closed:
            raise ValueError("I/O operation on closed file")

    def _check(self, index: int) -> None:
        self._ensure_open()
        if not 0 <= index < self._count:
            raise IndexError(index)

    def _put(self, index: int, data: bytes) -> None:
        self._fh.seek(index * self._struct.size)
        self._fh.write(data)
        self._fh.flush()

    @property
    def count(self) -> int:
        return self._count

    def append(self, *values) -> int:
        self._ensure_open()
        data = self._pack(values)
        self._put(self._count, data)
        self._count += 1
        return self._count - 1

    def write(self, index: int, *values) -> None:
        self._check(index)
        self._put(index, self._pack(values))

    def read(self, index: int) -> tuple:
        self._check(index)
        self._fh.seek(index * self._struct.size)
        return self._struct.unpack(self._fh.read(self._struct.size))

    def __iter__(self):
        self._ensure_open()
        for index in range(self._count):
            yield self.read(index)

    def truncate(self, n: int) -> None:
        self._ensure_open()
        if n < 0:
            raise ValueError("n must not be negative")
        if n < self._count:
            self._fh.truncate(n * self._struct.size)
            self._fh.flush()
            self._count = n

    def close(self) -> None:
        self._fh.close()

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False
```

## Full test suite (tests/test_solution.py)

```python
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
```

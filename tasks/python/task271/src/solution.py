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

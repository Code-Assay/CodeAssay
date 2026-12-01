# task277: Simple Archive Packer

## Description

Implement class ArchiveError(ValueError), pack(paths: list[str], root: str, out: str) -> int, unpack(archive: str, dest: str) -> list[str], and list_archive(archive: str) -> list[tuple[str, int]]. The archive format is: the four magic bytes b'SAR1', then one entry per file consisting of a 2-byte big-endian length of the UTF-8 encoded relative path, the path bytes, an 8-byte big-endian content size, a 4-byte big-endian zlib.crc32 of the content, and the raw content. pack takes absolute or relative file paths located under root, stores each under its path relative to root with '/' separators, writes the entries sorted by that relative path, and returns the number of entries; a path outside root or a path that is not a regular file raises ArchiveError, and an empty paths list produces an archive with only the magic bytes. unpack reads the archive, verifies the magic bytes, and for each entry checks the CRC and the path (a path containing a '..' segment, starting with '/', or empty raises ArchiveError) before writing the file under dest, creating parent directories; on any error the offending entry and all later entries are not written, earlier entries stay written, and ArchiveError is raised; a truncated archive raises ArchiveError. A path that is not valid UTF-8 raises ArchiveError from both unpack and list_archive. unpack returns the relative paths written in archive order. list_archive returns (path, size) pairs in archive order without writing anything and raises ArchiveError for bad magic or truncation. Example: packing a.txt holding b'hi' and d/b.txt holding b'xyz' and then unpacking yields byte-identical files, and list_archive returns [('a.txt', 2), ('d/b.txt', 3)].

## Reference solution (src/solution.py)

```python
import os
import struct
import zlib

MAGIC = b"SAR1"


class ArchiveError(ValueError):
    """The archive is malformed or an entry is unsafe."""


def _relative(path: str, root: str) -> str:
    root_real = os.path.realpath(root)
    full = os.path.realpath(path)
    if full != root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
        raise ArchiveError(f"{path!r} is outside {root!r}")
    if not os.path.isfile(full):
        raise ArchiveError(f"{path!r} is not a regular file")
    return os.path.relpath(full, root_real).replace(os.sep, "/")


def pack(paths: list, root: str, out: str) -> int:
    entries = sorted((_relative(p, root), p) for p in paths)
    with open(out, "wb") as fh:
        fh.write(MAGIC)
        for rel, path in entries:
            with open(path, "rb") as src:
                content = src.read()
            name = rel.encode("utf-8")
            fh.write(struct.pack(">H", len(name)) + name)
            fh.write(struct.pack(">Q", len(content)) + struct.pack(">I", zlib.crc32(content)))
            fh.write(content)
    return len(entries)


def _entries(data: bytes):
    if data[:4] != MAGIC:
        raise ArchiveError("bad magic bytes")
    pos = 4
    while pos < len(data):
        if pos + 2 > len(data):
            raise ArchiveError("truncated archive")
        (name_len,) = struct.unpack(">H", data[pos:pos + 2])
        pos += 2
        if pos + name_len + 12 > len(data):
            raise ArchiveError("truncated archive")
        try:
            name = data[pos:pos + name_len].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ArchiveError("path is not valid UTF-8") from exc
        pos += name_len
        (size,) = struct.unpack(">Q", data[pos:pos + 8])
        (crc,) = struct.unpack(">I", data[pos + 8:pos + 12])
        pos += 12
        if pos + size > len(data):
            raise ArchiveError("truncated archive")
        yield name, size, crc, data[pos:pos + size]
        pos += size


def _safe(name: str) -> None:
    if not name or name.startswith("/") or ".." in name.split("/"):
        raise ArchiveError(f"unsafe path in archive: {name!r}")


def list_archive(archive: str) -> list:
    with open(archive, "rb") as fh:
        data = fh.read()
    return [(name, size) for name, size, _, _ in _entries(data)]


def unpack(archive: str, dest: str) -> list:
    with open(archive, "rb") as fh:
        data = fh.read()
    written = []
    for name, _, crc, content in _entries(data):
        _safe(name)
        if zlib.crc32(content) != crc:
            raise ArchiveError(f"CRC mismatch for {name!r}")
        target = os.path.join(dest, *name.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as out:
            out.write(content)
        written.append(name)
    return written
```

## Full test suite (tests/test_solution.py)

```python
import struct
import zlib

import pytest

from src.solution import ArchiveError, list_archive, pack, unpack


def make_tree(tmp_path):
    root = tmp_path / "root"
    (root / "d").mkdir(parents=True)
    (root / "a.txt").write_bytes(b"hi")
    (root / "d" / "b.txt").write_bytes(b"xyz")
    return root


def test_worked_example_round_trip(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    assert pack([str(root / "d" / "b.txt"), str(root / "a.txt")], str(root), str(archive)) == 2
    assert list_archive(str(archive)) == [("a.txt", 2), ("d/b.txt", 3)]
    dest = tmp_path / "dest"
    assert unpack(str(archive), str(dest)) == ["a.txt", "d/b.txt"]
    assert (dest / "a.txt").read_bytes() == b"hi"
    assert (dest / "d" / "b.txt").read_bytes() == b"xyz"


def test_exact_byte_layout(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    pack([str(root / "a.txt")], str(root), str(archive))
    expected = b"SAR1" + struct.pack(">H", 5) + b"a.txt" + struct.pack(">Q", 2) + struct.pack(">I", zlib.crc32(b"hi")) + b"hi"
    assert archive.read_bytes() == expected


def test_bad_magic_raises_archive_error(tmp_path):
    bad = tmp_path / "bad.sar"
    bad.write_bytes(b"NOPE")
    with pytest.raises(ArchiveError):
        list_archive(str(bad))
    with pytest.raises(ArchiveError):
        unpack(str(bad), str(tmp_path / "d"))


def test_empty_archive(tmp_path):
    archive = tmp_path / "e.sar"
    assert pack([], str(tmp_path), str(archive)) == 0
    assert archive.read_bytes() == b"SAR1"
    assert list_archive(str(archive)) == []
    assert unpack(str(archive), str(tmp_path / "dest")) == []


def test_crc_mismatch_stops_at_the_bad_entry(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    pack([str(root / "a.txt"), str(root / "d" / "b.txt")], str(root), str(archive))
    data = bytearray(archive.read_bytes())
    data[-1] ^= 0xFF  # corrupt the last content byte (d/b.txt)
    archive.write_bytes(bytes(data))
    dest = tmp_path / "dest"
    with pytest.raises(ArchiveError):
        unpack(str(archive), str(dest))
    assert (dest / "a.txt").read_bytes() == b"hi"
    assert not (dest / "d" / "b.txt").exists()


def test_path_outside_root_and_directory_raise_archive_error(tmp_path):
    root = make_tree(tmp_path)
    (tmp_path / "outside.txt").write_bytes(b"o")
    with pytest.raises(ArchiveError):
        pack([str(tmp_path / "outside.txt")], str(root), str(tmp_path / "x.sar"))
    with pytest.raises(ArchiveError):
        pack([str(root / "d")], str(root), str(tmp_path / "x.sar"))


def test_unsafe_entry_paths_are_rejected(tmp_path):
    for name in (b"../evil", b"/abs", b""):
        entry = struct.pack(">H", len(name)) + name + struct.pack(">Q", 1) + struct.pack(">I", zlib.crc32(b"x")) + b"x"
        bad = tmp_path / "bad.sar"
        bad.write_bytes(b"SAR1" + entry)
        with pytest.raises(ArchiveError):
            unpack(str(bad), str(tmp_path / "dest"))
    assert not (tmp_path / "evil").exists()


def test_truncated_archive_raises_archive_error(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    pack([str(root / "a.txt")], str(root), str(archive))
    data = archive.read_bytes()
    for cut in (5, 8, 12, len(data) - 1):
        (tmp_path / "t.sar").write_bytes(data[:cut])
        with pytest.raises(ArchiveError):
            list_archive(str(tmp_path / "t.sar"))


def test_archive_error_is_a_value_error():
    assert issubclass(ArchiveError, ValueError)


def test_large_content_uses_eight_byte_size(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    big = bytes(range(256)) * 300
    (root / "big.bin").write_bytes(big)
    archive = tmp_path / "big.sar"
    pack([str(root / "big.bin")], str(root), str(archive))
    assert list_archive(str(archive)) == [("big.bin", len(big))]
    unpack(str(archive), str(tmp_path / "dest"))
    assert (tmp_path / "dest" / "big.bin").read_bytes() == big


def test_relative_input_paths_and_sorted_order(tmp_path, monkeypatch):
    root = make_tree(tmp_path)
    monkeypatch.chdir(root)
    archive = tmp_path / "rel.sar"
    assert pack(["d/b.txt", "a.txt"], ".", str(archive)) == 2
    assert [name for name, _ in list_archive(str(archive))] == ["a.txt", "d/b.txt"]


def test_unicode_path_round_trip(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "héllo.txt").write_bytes(b"u")
    archive = tmp_path / "u.sar"
    pack([str(root / "héllo.txt")], str(root), str(archive))
    assert unpack(str(archive), str(tmp_path / "dest")) == ["héllo.txt"]


def test_empty_file_as_last_entry_round_trips(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt").write_bytes(b"data")
    (root / "empty.txt").write_bytes(b"")
    archive = tmp_path / "x.arc"
    assert pack([str(root / "a.txt"), str(root / "empty.txt")], str(root), str(archive)) == 2
    assert [name for name, _ in list_archive(str(archive))] == ["a.txt", "empty.txt"] or list_archive(str(archive))[1][0] == "empty.txt"
    dest = tmp_path / "out"
    assert unpack(str(archive), str(dest)) == ["a.txt", "empty.txt"]
    assert (dest / "empty.txt").read_bytes() == b""


def test_truncation_inside_the_entry_header_raises_archive_error(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "longname.txt").write_bytes(b"payload")
    archive = tmp_path / "x.arc"
    pack([str(root / "longname.txt")], str(root), str(archive))
    data = archive.read_bytes()
    for cut in (4 + 2 + 3, 4 + 2 + len(b"longname.txt") + 5):
        (tmp_path / "cut.arc").write_bytes(data[:cut])
        with pytest.raises(ArchiveError):
            list_archive(str(tmp_path / "cut.arc"))
        with pytest.raises(ArchiveError):
            unpack(str(tmp_path / "cut.arc"), str(tmp_path / "never"))


def test_unpack_into_existing_directory_with_shared_subdirectory(tmp_path):
    root = tmp_path / "root"
    (root / "sub").mkdir(parents=True)
    (root / "sub" / "one.txt").write_bytes(b"1")
    (root / "sub" / "two.txt").write_bytes(b"2")
    (root / "top.txt").write_bytes(b"t")
    archive = tmp_path / "x.arc"
    pack([str(root / "sub" / "one.txt"), str(root / "sub" / "two.txt"), str(root / "top.txt")], str(root), str(archive))
    dest = tmp_path / "dest"
    dest.mkdir()
    assert unpack(str(archive), str(dest)) == ["sub/one.txt", "sub/two.txt", "top.txt"]
    assert (dest / "sub" / "two.txt").read_bytes() == b"2"


def test_path_that_is_not_valid_utf8_raises_archive_error(tmp_path):
    entry = struct.pack(">H", 1) + b"\xff" + struct.pack(">Q", 1) + struct.pack(">I", zlib.crc32(b"x")) + b"x"
    bad = tmp_path / "bad.sar"
    bad.write_bytes(b"SAR1" + entry)
    with pytest.raises(ArchiveError):
        list_archive(str(bad))
    with pytest.raises(ArchiveError):
        unpack(str(bad), str(tmp_path / "dest"))
```

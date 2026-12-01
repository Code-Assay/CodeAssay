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

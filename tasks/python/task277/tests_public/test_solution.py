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


def test_exact_byte_layout(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    pack([str(root / "a.txt")], str(root), str(archive))
    expected = b"SAR1" + struct.pack(">H", 5) + b"a.txt" + struct.pack(">Q", 2) + struct.pack(">I", zlib.crc32(b"hi")) + b"hi"
    assert archive.read_bytes() == expected


def test_empty_archive(tmp_path):
    archive = tmp_path / "e.sar"
    assert pack([], str(tmp_path), str(archive)) == 0
    assert archive.read_bytes() == b"SAR1"
    assert list_archive(str(archive)) == []
    assert unpack(str(archive), str(tmp_path / "dest")) == []


def test_path_outside_root_and_directory_raise_archive_error(tmp_path):
    root = make_tree(tmp_path)
    (tmp_path / "outside.txt").write_bytes(b"o")
    with pytest.raises(ArchiveError):
        pack([str(tmp_path / "outside.txt")], str(root), str(tmp_path / "x.sar"))
    with pytest.raises(ArchiveError):
        pack([str(root / "d")], str(root), str(tmp_path / "x.sar"))


def test_truncated_archive_raises_archive_error(tmp_path):
    root = make_tree(tmp_path)
    archive = tmp_path / "x.sar"
    pack([str(root / "a.txt")], str(root), str(archive))
    data = archive.read_bytes()
    for cut in (5, 8, 12, len(data) - 1):
        (tmp_path / "t.sar").write_bytes(data[:cut])
        with pytest.raises(ArchiveError):
            list_archive(str(tmp_path / "t.sar"))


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


def test_unicode_path_round_trip(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "héllo.txt").write_bytes(b"u")
    archive = tmp_path / "u.sar"
    pack([str(root / "héllo.txt")], str(root), str(archive))
    assert unpack(str(archive), str(tmp_path / "dest")) == ["héllo.txt"]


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


def test_path_that_is_not_valid_utf8_raises_archive_error(tmp_path):
    entry = struct.pack(">H", 1) + b"\xff" + struct.pack(">Q", 1) + struct.pack(">I", zlib.crc32(b"x")) + b"x"
    bad = tmp_path / "bad.sar"
    bad.write_bytes(b"SAR1" + entry)
    with pytest.raises(ArchiveError):
        list_archive(str(bad))
    with pytest.raises(ArchiveError):
        unpack(str(bad), str(tmp_path / "dest"))

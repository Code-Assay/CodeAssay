import os
import struct
import zlib

import pytest

from src.solution import ArchiveError, list_archive, pack, unpack


def _entry(name, content, crc=None):
    crc = zlib.crc32(content) if crc is None else crc
    return struct.pack(">H", len(name)) + name + struct.pack(">Q", len(content)) + struct.pack(">I", crc) + content


def _packed_single(tmp_path, name, content):
    root = tmp_path / "root"
    root.mkdir()
    (root / name).write_bytes(content)
    archive = tmp_path / "one.sar"
    pack([str(root / name)], str(root), str(archive))
    return archive.read_bytes()


def test_rule03_archive_starts_with_the_magic_bytes(tmp_path):
    """Rule 3: the four magic bytes b'SAR1'"""
    data = _packed_single(tmp_path, "notes.txt", b"some text")
    assert data[:4] == b"SAR1"


def test_rule04_path_length_is_two_bytes_big_endian(tmp_path):
    """Rule 4: a 2-byte big-endian length"""
    data = _packed_single(tmp_path, "notes.txt", b"some text")
    assert data[4:6] == b"\x00\x09"
    assert data[6:15] == b"notes.txt"


def test_rule05_path_is_stored_as_utf8_with_its_byte_length(tmp_path):
    """Rule 5: of the UTF-8 encoded relative path, the path bytes"""
    name = "straße_ø.txt"
    encoded = name.encode("utf-8")
    data = _packed_single(tmp_path, name, b"x")
    assert data[4:6] == struct.pack(">H", len(encoded))
    assert data[6:6 + len(encoded)] == encoded
    by_hand = tmp_path / "hand.sar"
    by_hand.write_bytes(b"SAR1" + _entry(encoded, b"abc"))
    assert [tuple(pair) for pair in list_archive(str(by_hand))] == [(name, 3)]


def test_rule06_content_size_is_eight_bytes_big_endian(tmp_path):
    """Rule 6: an 8-byte big-endian content size"""
    content = bytes(range(250)) + b"0123456789" * 5
    data = _packed_single(tmp_path, "blob.bin", content)
    assert data[14:22] == b"\x00\x00\x00\x00\x00\x00\x01\x2c"


def test_rule07_checksum_is_four_bytes_big_endian_crc32(tmp_path):
    """Rule 7: a 4-byte big-endian zlib.crc32 of the content"""
    content = b"checksum me"
    data = _packed_single(tmp_path, "blob.bin", content)
    assert data[22:26] == zlib.crc32(content).to_bytes(4, "big")


def test_rule08_content_is_stored_raw_after_the_checksum(tmp_path):
    """Rule 8: and the raw content"""
    content = b"plain bytes \x00\x01\x02 stay as they are"
    data = _packed_single(tmp_path, "blob.bin", content)
    assert data[26:] == content


def test_rule14_path_outside_root_raises_archive_error(tmp_path):
    """Rule 14: a path outside root [...] raises ArchiveError"""
    root = tmp_path / "root"
    root.mkdir()
    (root / "in.txt").write_bytes(b"i")
    for sibling in ("other", "root2"):
        (tmp_path / sibling).mkdir()
        (tmp_path / sibling / "out.txt").write_bytes(b"o")
        with pytest.raises(ArchiveError):
            pack([str(root / "in.txt"), str(tmp_path / sibling / "out.txt")], str(root), str(tmp_path / "x.sar"))


def test_rule15_directory_raises_archive_error(tmp_path):
    """Rule 15: or a path that is not a regular file raises ArchiveError"""
    root = tmp_path / "root"
    (root / "full").mkdir(parents=True)
    (root / "full" / "f.txt").write_bytes(b"f")
    (root / "hollow").mkdir()
    for name in ("full", "hollow"):
        with pytest.raises(ArchiveError):
            pack([str(root / name)], str(root), str(tmp_path / "x.sar"))


def test_rule16_empty_paths_list_gives_only_the_magic_bytes(tmp_path):
    """Rule 16: an empty paths list produces an archive with only the magic bytes"""
    root = tmp_path / "root"
    root.mkdir()
    (root / "unused.txt").write_bytes(b"u")
    archive = tmp_path / "none.sar"
    pack([], str(root), str(archive))
    assert archive.read_bytes() == b"SAR1"


def test_rule25_entries_after_a_bad_entry_are_not_written(tmp_path):
    """Rule 25: and all later entries are not written"""
    bad_crc = (b"SAR1" + _entry(b"one.txt", b"1") + _entry(b"two.txt", b"22", crc=zlib.crc32(b"22") ^ 1)
               + _entry(b"three.txt", b"333"))
    bad_path = b"SAR1" + _entry(b"one.txt", b"1") + _entry(b"../two.txt", b"22") + _entry(b"sub/three.txt", b"333")
    for label, data in (("crc", bad_crc), ("path", bad_path)):
        archive = tmp_path / (label + ".sar")
        archive.write_bytes(data)
        dest = tmp_path / ("dest_" + label)
        with pytest.raises(ArchiveError):
            unpack(str(archive), str(dest))
        assert not (dest / "three.txt").exists()
        assert not (dest / "sub" / "three.txt").exists()


def _two_entries():
    return b"SAR1" + _entry(b"first.bin", b"0123456789") + _entry(b"second.bin", b"abcdefgh")


FIRST_END = 4 + 2 + 9 + 12 + 10


def test_rule27_unpack_of_a_truncated_archive_raises_archive_error(tmp_path):
    """Rule 27: a truncated archive raises ArchiveError"""
    data = _two_entries()
    for n, cut in enumerate((FIRST_END + 1, FIRST_END + 2 + 10 + 3, len(data) - 4)):
        archive = tmp_path / f"cut{n}.sar"
        archive.write_bytes(data[:cut])
        with pytest.raises(ArchiveError):
            unpack(str(archive), str(tmp_path / f"dest{n}"))


def test_rule28_invalid_utf8_path_raises_archive_error(tmp_path):
    """Rule 28: A path that is not valid UTF-8 raises ArchiveError from both unpack and list_archive"""
    for n, raw in enumerate((b"caf\xe9.txt", b"\xc3\x28.bin")):
        archive = tmp_path / f"bad{n}.sar"
        archive.write_bytes(b"SAR1" + _entry(raw, b"data"))
        with pytest.raises(ArchiveError):
            list_archive(str(archive))
        with pytest.raises(ArchiveError):
            unpack(str(archive), str(tmp_path / f"dest{n}"))


def _unsorted_archive(tmp_path):
    archive = tmp_path / "hand.sar"
    archive.write_bytes(b"SAR1" + _entry(b"zeta.txt", b"zz") + _entry(b"alpha.txt", b"aaaaa") + _entry(b"mid/k.txt", b""))
    return archive


def test_rule30_unpack_returns_the_paths_in_archive_order(tmp_path):
    """Rule 30: the relative paths written in archive order"""
    archive = _unsorted_archive(tmp_path)
    assert list(unpack(str(archive), str(tmp_path / "dest"))) == ["zeta.txt", "alpha.txt", "mid/k.txt"]


def test_rule32_list_archive_returns_the_pairs_in_archive_order(tmp_path):
    """Rule 32: (path, size) pairs in archive order"""
    archive = _unsorted_archive(tmp_path)
    assert [tuple(pair) for pair in list_archive(str(archive))] == [("zeta.txt", 2), ("alpha.txt", 5), ("mid/k.txt", 0)]


def test_rule33_list_archive_writes_nothing(tmp_path):
    """Rule 33: without writing anything"""
    box = tmp_path / "box"
    box.mkdir()
    archive = box / "x.sar"
    data = b"SAR1" + _entry(b"a.txt", b"hello") + _entry(b"d/b.txt", b"xyz")
    archive.write_bytes(data)
    list_archive(str(archive))
    assert sorted(os.listdir(str(box))) == ["x.sar"]
    assert sorted(os.listdir(str(tmp_path))) == ["box"]
    assert archive.read_bytes() == data


def test_rule35_list_archive_of_a_truncated_archive_raises_archive_error(tmp_path):
    """Rule 35: or truncation"""
    data = _two_entries()
    for n, cut in enumerate((FIRST_END + 1, FIRST_END + 2 + 10 + 3, len(data) - 4)):
        archive = tmp_path / f"cut{n}.sar"
        archive.write_bytes(data[:cut])
        with pytest.raises(ArchiveError):
            list_archive(str(archive))

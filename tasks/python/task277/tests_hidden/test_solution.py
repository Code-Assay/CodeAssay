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


def test_bad_magic_raises_archive_error(tmp_path):
    bad = tmp_path / "bad.sar"
    bad.write_bytes(b"NOPE")
    with pytest.raises(ArchiveError):
        list_archive(str(bad))
    with pytest.raises(ArchiveError):
        unpack(str(bad), str(tmp_path / "d"))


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


def test_unsafe_entry_paths_are_rejected(tmp_path):
    for name in (b"../evil", b"/abs", b""):
        entry = struct.pack(">H", len(name)) + name + struct.pack(">Q", 1) + struct.pack(">I", zlib.crc32(b"x")) + b"x"
        bad = tmp_path / "bad.sar"
        bad.write_bytes(b"SAR1" + entry)
        with pytest.raises(ArchiveError):
            unpack(str(bad), str(tmp_path / "dest"))
    assert not (tmp_path / "evil").exists()


def test_archive_error_is_a_value_error():
    assert issubclass(ArchiveError, ValueError)


def test_relative_input_paths_and_sorted_order(tmp_path, monkeypatch):
    root = make_tree(tmp_path)
    monkeypatch.chdir(root)
    archive = tmp_path / "rel.sar"
    assert pack(["d/b.txt", "a.txt"], ".", str(archive)) == 2
    assert [name for name, _ in list_archive(str(archive))] == ["a.txt", "d/b.txt"]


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

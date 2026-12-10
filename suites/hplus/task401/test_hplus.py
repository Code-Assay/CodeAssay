import os

import pytest

from src.solution import dedupe, find_duplicates


def test_rule02_linked_directories_are_not_walked(tmp_path):
    """Rule 2: without following symbolic links"""
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "f1").write_bytes(b"twin")
    (outside / "f2").write_bytes(b"twin")
    root = tmp_path / "root"
    (root / "store").mkdir(parents=True)
    (root / "store" / "data.bin").write_bytes(b"payload")
    (root / "copy.bin").write_bytes(b"payload")
    os.symlink(outside, root / "ext")
    os.symlink(root / "store", root / "store_alias")
    assert find_duplicates(str(root)) == [["copy.bin", "store/data.bin"]]


def test_rule05_same_size_and_same_first_4096_bytes_need_the_same_whole_content(tmp_path):
    """Rule 5: Files are grouped in three stages, each only within a group from the previous stage: by size; then by the sha256 of the first 4096 bytes; then by the sha256 of the whole content"""
    head = bytes(range(256)) * 16
    (tmp_path / "one.bin").write_bytes(head + b"a" * 1904)
    (tmp_path / "two.bin").write_bytes(head + b"a" * 1000 + b"b" + b"a" * 903)
    (tmp_path / "three.bin").write_bytes(head + b"a" * 1904)
    assert find_duplicates(str(tmp_path)) == [["one.bin", "three.bin"]]


def test_rule13_min_size_that_is_not_an_int_raises_value_error(tmp_path):
    """Rule 13: min_size must be an int"""
    (tmp_path / "a").write_bytes(b"zz")
    (tmp_path / "b").write_bytes(b"zz")
    for bad in (1.5, 2.0, "3"):
        with pytest.raises(ValueError):
            find_duplicates(str(tmp_path), min_size=bad)


def test_rule17_report_leaves_the_files_as_they_were(tmp_path):
    """Rule 17: and changes nothing"""
    (tmp_path / "docs" / "old").mkdir(parents=True)
    paths = [tmp_path / "y.md", tmp_path / "docs" / "x.md", tmp_path / "docs" / "old" / "x.md"]
    for p in paths:
        p.write_bytes(b"duplicate text\n")
    (tmp_path / "unique.md").write_bytes(b"only one of these")
    dedupe(str(tmp_path), action="report")
    assert all(os.stat(p).st_nlink == 1 for p in paths)
    assert not os.path.samefile(paths[0], paths[1])
    assert not os.path.samefile(paths[1], paths[2])
    assert all(p.read_bytes() == b"duplicate text\n" for p in paths)
    assert (tmp_path / "unique.md").read_bytes() == b"only one of these"


def test_rule18_hardlink_replaces_later_duplicates_by_links_to_the_first(tmp_path):
    """Rule 18: with action 'hardlink' it replaces every duplicate beyond the first file of each group by a hard link to that first file"""
    (tmp_path / "sub" / "deep").mkdir(parents=True)
    first = tmp_path / "k1"
    later = [tmp_path / "sub" / "k2", tmp_path / "sub" / "deep" / "k3"]
    for p in [first] + later:
        p.write_bytes(b"0123456789")
    (tmp_path / "m1").write_bytes(b"other-7")
    (tmp_path / "m2").write_bytes(b"other-7")
    (tmp_path / "solo").write_bytes(b"not a duplicate")
    first_inode = os.stat(first).st_ino
    dedupe(str(tmp_path), action="hardlink")
    for p in later:
        assert os.path.samefile(first, p)
        assert p.read_bytes() == b"0123456789"
    assert os.stat(first).st_ino == first_inode
    assert os.path.samefile(tmp_path / "m1", tmp_path / "m2")
    assert not os.path.samefile(first, tmp_path / "m1")
    assert os.stat(tmp_path / "solo").st_nlink == 1


def test_rule19_hardlink_returns_the_bytes_reclaimed(tmp_path):
    """Rule 19: and returns the bytes reclaimed"""
    (tmp_path / "sub").mkdir()
    for p in (tmp_path / "k1", tmp_path / "sub" / "k2", tmp_path / "sub" / "k3"):
        p.write_bytes(b"0123456789")
    (tmp_path / "m1").write_bytes(b"other-7")
    (tmp_path / "m2").write_bytes(b"other-7")
    (tmp_path / "solo").write_bytes(b"not a duplicate")
    assert dedupe(str(tmp_path), action="hardlink") == 10 + 10 + 7

import os

import pytest

from src.solution import checksum_manifest


def test_rule01_result_is_a_dict_of_str_to_str(tmp_path):
    """Rule 1: checksum_manifest(root: str) -> dict[str, str]"""
    (tmp_path / "one.bin").write_bytes(b"\x00\x01")
    sub = tmp_path / "pkg"
    sub.mkdir()
    (sub / "two.bin").write_bytes(b"data")
    result = checksum_manifest(str(tmp_path))
    assert isinstance(result, dict)
    assert all(isinstance(key, str) for key in result)
    assert all(isinstance(value, str) for value in result.values())


def test_rule08_keys_come_in_ascending_order(tmp_path):
    """Rule 8: the returned dict is ordered by key ascending (sorted)"""
    for name in ["m.txt", "z.txt", "b.txt"]:
        (tmp_path / name).write_bytes(b"1")
    sub = tmp_path / "d"
    sub.mkdir()
    for name in ["k.txt", "a.txt"]:
        (sub / name).write_bytes(b"2")
    keys = list(checksum_manifest(str(tmp_path)))
    assert keys == ["b.txt", "d/a.txt", "d/k.txt", "m.txt", "z.txt"]


def test_rule09_linked_directory_is_not_walked(tmp_path):
    """Rule 9: Symbolic links are not followed"""
    root = tmp_path / "tree"
    (root / "real").mkdir(parents=True)
    (root / "real" / "f.txt").write_bytes(b"inside")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "g.txt").write_bytes(b"outside")
    os.symlink(str(outside), str(root / "ext"), target_is_directory=True)
    os.symlink(str(root / "real"), str(root / "alias"), target_is_directory=True)
    result = checksum_manifest(str(root))
    assert "real/f.txt" in result
    assert not any(key.startswith("ext/") for key in result)
    assert not any(key.startswith("alias/") for key in result)


def test_rule12_missing_root_raises_file_not_found(tmp_path):
    """Rule 12: Raises FileNotFoundError if `root` does not exist"""
    with pytest.raises(FileNotFoundError):
        checksum_manifest(str(tmp_path / "gone"))
    with pytest.raises(FileNotFoundError):
        checksum_manifest(str(tmp_path / "missing" / "deeper"))

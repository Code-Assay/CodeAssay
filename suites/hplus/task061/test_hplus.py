import os

import pytest
from src.solution import dir_size


def test_rule03_new_empty_subdirectory_has_size_zero(tmp_path):
    """Rule 3: Returns 0 for an empty directory"""
    empty = tmp_path / "outer" / "empty"
    empty.mkdir(parents=True)
    assert dir_size(str(empty)) == 0


def test_rule05_path_of_a_regular_file_raises_not_a_directory_error(tmp_path):
    """Rule 5: if `path` exists but is not a directory (e.g. a regular file), raise NotADirectoryError"""
    data = tmp_path / "data"
    data.mkdir()
    blob = data / "blob"
    blob.write_bytes(b"b" * 300)
    with pytest.raises(NotADirectoryError):
        dir_size(str(blob))
    zero = data / "zero.bin"
    zero.write_bytes(b"")
    with pytest.raises(NotADirectoryError):
        dir_size(str(zero))


def test_rule06_links_to_a_file_and_to_a_directory_add_nothing(tmp_path):
    """Rule 6: Symbolic links are neither followed nor counted (only real regular files contribute)"""
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "target.bin").write_bytes(b"t" * 70)
    root = tmp_path / "root"
    (root / "inner").mkdir(parents=True)
    (root / "inner" / "real.bin").write_bytes(b"r" * 20)
    os.symlink(str(outside / "target.bin"), str(root / "inner" / "file_link"))
    assert dir_size(str(root)) == 20
    os.symlink(str(outside), str(root / "dir_link"), target_is_directory=True)
    assert dir_size(str(root)) == 20

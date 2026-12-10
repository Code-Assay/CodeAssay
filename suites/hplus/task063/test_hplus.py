import pytest
from src.solution import sha256_file


def test_rule03_missing_file_raises_file_not_found(tmp_path):
    """Rule 3: Raises FileNotFoundError if the file does not exist"""
    with pytest.raises(FileNotFoundError):
        sha256_file(str(tmp_path / "absent.bin"))
    with pytest.raises(FileNotFoundError):
        sha256_file(str(tmp_path / "no_such_dir" / "report.txt"))


def test_rule04_worked_example(tmp_path, monkeypatch):
    '''Rule 4: Example: sha256_file("data.bin") -> "e3b0c44298fc1c..."'''
    # the stated start of the digest is that of a file without content
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data.bin").write_bytes(b"")
    assert sha256_file("data.bin").startswith("e3b0c44298fc1c")

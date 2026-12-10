import pytest
from src.solution import count_lines


def test_rule02_file_with_letters_outside_ascii(tmp_path):
    """Rule 2: a UTF-8 text file"""
    f = tmp_path / "words.txt"
    f.write_bytes("größe\n日本語\nnaïve\n".encode("utf-8"))
    assert count_lines(str(f)) == 3


def test_rule03_missing_file_raises_file_not_found_error(tmp_path):
    """Rule 3: Raises FileNotFoundError if the file does not exist"""
    with pytest.raises(FileNotFoundError):
        count_lines(str(tmp_path / "absent.txt"))
    with pytest.raises(FileNotFoundError):
        count_lines(str(tmp_path / "no_such_dir" / "notes.txt"))


def test_rule04_worked_example(tmp_path, monkeypatch):
    """Rule 4: Example: count_lines("data.txt") -> 42"""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data.txt").write_bytes("".join(f"row {i}\n" for i in range(42)).encode("utf-8"))
    assert count_lines("data.txt") == 42

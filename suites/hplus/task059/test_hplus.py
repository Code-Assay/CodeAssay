import pytest
from src.solution import tail


def test_rule05_missing_file_raises_file_not_found_error(tmp_path):
    """Rule 5: FileNotFoundError if missing"""
    with pytest.raises(FileNotFoundError):
        tail(str(tmp_path / "absent.log"), 2)
    with pytest.raises(FileNotFoundError):
        tail(str(tmp_path / "no_such_dir" / "notes.txt"), 1)


def test_rule06_worked_example(tmp_path, monkeypatch):
    '''Rule 6: Example: tail("log.txt", 3) -> ["line8", "line9", "line10"]'''
    monkeypatch.chdir(tmp_path)
    (tmp_path / "log.txt").write_text("".join(f"line{i}\n" for i in range(1, 11)), encoding="utf-8")
    assert tail("log.txt", 3) == ["line8", "line9", "line10"]

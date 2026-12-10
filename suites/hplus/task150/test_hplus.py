import os

import pytest

from src.solution import rotate_log


def test_rule04_line_size_is_counted_in_bytes_with_the_newline(tmp_path):
    """Rule 4: Let line_size be the length of those bytes"""
    line = "é\n".encode("utf-8")  # three bytes
    log = tmp_path / "svc.log"
    rotate_log(str(log), "é", 5, 1)
    rotate_log(str(log), "é", 5, 1)  # 3 + 3 = 6 > 5
    assert log.read_bytes() == line
    assert (tmp_path / "svc.log.1").read_bytes() == line
    other = tmp_path / "job.log"
    rotate_log(str(other), "hello", 9, 1)
    rotate_log(str(other), "abc", 9, 1)  # 6 + 4 = 10 > 9
    assert other.read_bytes() == b"abc\n"
    assert (tmp_path / "job.log.1").read_bytes() == b"hello\n"


def test_rule05_missing_file_is_not_rotated(tmp_path):
    """Rule 5: if `path` already exists [...] Rotation never happens when the current file is [...] missing"""
    log = tmp_path / "svc.log"
    rotate_log(str(log), "a line longer than the limit", 8, 3)
    assert log.read_bytes() == b"a line longer than the limit\n"
    assert not os.path.exists(str(log) + ".1")


def test_rule06_empty_file_is_not_rotated(tmp_path):
    """Rule 6: and is non-empty [...] Rotation never happens when the current file is empty"""
    log = tmp_path / "svc.log"
    log.write_bytes(b"")
    rotate_log(str(log), "a line longer than the limit", 8, 3)
    assert log.read_bytes() == b"a line longer than the limit\n"
    assert not os.path.exists(str(log) + ".1")


def test_rule07_sum_equal_to_max_bytes_does_not_rotate(tmp_path):
    """Rule 7: current_file_size + line_size > max_bytes"""
    log = tmp_path / "svc.log"
    rotate_log(str(log), "hello", 10, 2)
    rotate_log(str(log), "abc", 10, 2)  # 6 + 4 = 10
    assert log.read_bytes() == b"hello\nabc\n"
    assert not os.path.exists(str(log) + ".1")
    other = tmp_path / "job.log"
    rotate_log(str(other), "abc", 7, 1)
    rotate_log(str(other), "de", 7, 1)  # 4 + 3 = 7
    assert other.read_bytes() == b"abc\nde\n"


def test_rule08_backup_count_zero_discards_the_old_content(tmp_path):
    """Rule 8: if backup_count == 0, discard the current file (truncate to empty)"""
    log = tmp_path / "svc.log"
    rotate_log(str(log), "first entry", 12, 0)
    rotate_log(str(log), "second", 12, 0)  # 12 + 7 > 12
    assert log.read_bytes() == b"second\n"
    rotate_log(str(log), "third", 12, 0)  # 7 + 6 > 12
    assert log.read_bytes() == b"third\n"


def test_rule09_oldest_backup_is_deleted_when_nothing_moves_onto_it(tmp_path):
    """Rule 9: otherwise delete path+'.'+str(backup_count) if present"""
    log = tmp_path / "svc.log"
    log.write_bytes(b"current\n")
    (tmp_path / "svc.log.2").write_bytes(b"oldest\n")
    rotate_log(str(log), "next", 10, 2)  # 8 + 5 > 10, and there is no svc.log.1
    assert not os.path.exists(str(log) + ".2")
    other = tmp_path / "job.log"
    other.write_bytes(b"current\n")
    (tmp_path / "job.log.1").write_bytes(b"newer\n")
    (tmp_path / "job.log.3").write_bytes(b"oldest\n")
    rotate_log(str(other), "next", 10, 3)  # there is no job.log.2
    assert not os.path.exists(str(other) + ".3")


def test_rule10_older_backups_move_before_newer_ones(tmp_path):
    """Rule 10: then for i from backup_count-1 down to 1"""
    log = tmp_path / "svc.log"
    for word in ("alpha", "bravo", "charlie", "delta"):
        rotate_log(str(log), word, 8, 3)  # every call after the first rotates
    assert (tmp_path / "svc.log.2").read_bytes() == b"bravo\n"
    assert (tmp_path / "svc.log.3").read_bytes() == b"alpha\n"


def test_rule15_returns_none(tmp_path):
    """Rule 15: Returns None"""
    log = str(tmp_path / "svc.log")
    assert rotate_log(log, "hello", 10, 2) is None
    assert rotate_log(log, "abc", 10, 2) is None
    assert rotate_log(log, "world", 10, 2) is None


def test_rule16_max_bytes_below_one_raises(tmp_path):
    """Rule 16: Raises ValueError if max_bytes < 1"""
    log = str(tmp_path / "svc.log")
    with pytest.raises(ValueError):
        rotate_log(log, "entry", 0, 3)
    with pytest.raises(ValueError):
        rotate_log(log, "entry", -5, 0)


def test_rule18_worked_example(tmp_path, monkeypatch):
    r"""Rule 18: Example: starting with no file, rotate_log('app.log','hello',10,2) writes app.log = b'hello\n'; then rotate_log('app.log','world',10,2) sees 6+6=12 > 10 so it renames app.log -> app.log.1 (now b'hello\n') and writes app.log = b'world\n'"""
    monkeypatch.chdir(tmp_path)
    rotate_log('app.log','hello',10,2)
    assert (tmp_path / "app.log").read_bytes() == b'hello\n'
    rotate_log('app.log','world',10,2)
    assert (tmp_path / "app.log.1").read_bytes() == b'hello\n'
    assert (tmp_path / "app.log").read_bytes() == b'world\n'

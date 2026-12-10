import os

import pytest

from src.solution import ValidationError, replace_file


def _read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def _write(p, text):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def test_rule05_file_is_written_in_utf8(tmp_path):
    """Rule 5: opens it in text mode with UTF-8 encoding"""
    p = str(tmp_path / "menu.txt")
    replace_file(p, lambda f: f.write("cr\u00e8me br\u00fbl\u00e9e"))
    with open(p, "rb") as fh:
        assert fh.read() == b"cr\xc3\xa8me br\xc3\xbbl\xc3\xa9e"
    q = str(tmp_path / "sign.txt")
    replace_file(q, lambda f: f.write("\u51fa\u53e3 12"))
    with open(q, "rb") as fh:
        assert fh.read() == b"\xe5\x87\xba\xe5\x8f\xa3 12"


def test_rule09_validate_receives_the_written_text(tmp_path):
    """Rule 9: When validate is given, the temporary file is read back as a string and passed to validate"""
    p = str(tmp_path / "notes.txt")
    seen = []

    def validate(text):
        seen.append(text)
        return True

    replace_file(p, lambda f: f.write("alpha\nbeta\n"), validate=validate)
    assert set(seen) == {"alpha\nbeta\n"}
    del seen[:]
    replace_file(p, lambda f: f.write("k=1"), backups=0, validate=validate)
    assert set(seen) == {"k=1"}


def test_rule10_temp_file_is_removed_when_validate_raises(tmp_path):
    """Rule 10: when validate raises, the temporary file is removed"""
    p = str(tmp_path / "state.txt")
    _write(p, "ready")

    def validate(text):
        raise LookupError("rejected")

    try:
        replace_file(p, lambda f: f.write("draft"), backups=0, validate=validate)
    except Exception:
        pass
    assert os.listdir(tmp_path) == ["state.txt"]


def test_rule11_exception_of_validate_propagates(tmp_path):
    """Rule 11: when validate raises [...] and the exception propagates"""
    p = str(tmp_path / "state.txt")
    _write(p, "ready")

    def divide(text):
        raise ZeroDivisionError("rejected")

    with pytest.raises(ZeroDivisionError):
        replace_file(p, lambda f: f.write("draft"), validate=divide)

    def look_up(text):
        raise LookupError(text)

    with pytest.raises(LookupError):
        replace_file(str(tmp_path / "fresh.txt"), lambda f: f.write("draft"), validate=look_up)


def test_rule12_temp_file_is_removed_when_validate_returns_false(tmp_path):
    """Rule 12: when it returns a false value, the temporary file is removed"""
    p = str(tmp_path / "state.txt")
    _write(p, "ready")
    try:
        replace_file(p, lambda f: f.write("draft"), backups=0, validate=lambda text: False)
    except Exception:
        pass
    assert os.listdir(tmp_path) == ["state.txt"]


def test_rule13_false_from_validate_raises_validation_error(tmp_path):
    """Rule 13: when it returns a false value [...] ValidationError [...] is raised"""
    p = str(tmp_path / "limits.txt")
    _write(p, "max=5")
    with pytest.raises(ValidationError):
        replace_file(p, lambda f: f.write("max=five"), validate=lambda text: text[4:].isdigit())
    with pytest.raises(ValidationError):
        replace_file(str(tmp_path / "other.txt"), lambda f: f.write("anything"), backups=0, validate=lambda text: False)


def test_rule14_validation_error_is_a_value_error():
    """Rule 14: a subclass of ValueError defined in the module"""
    assert issubclass(ValidationError, ValueError)


def test_rule15_path_is_untouched_when_validate_returns_false(tmp_path):
    """Rule 15: when it returns a false value [...] is raised with path untouched"""
    p = str(tmp_path / "limits.txt")
    _write(p, "max=5")
    try:
        replace_file(p, lambda f: f.write("max=five"), validate=lambda text: False)
    except Exception:
        pass
    assert _read(p) == "max=5"
    q = str(tmp_path / "absent.txt")
    try:
        replace_file(q, lambda f: f.write("max=five"), validate=lambda text: False)
    except Exception:
        pass
    assert not os.path.exists(q)


def test_rule16_no_backup_is_made_with_backups_zero(tmp_path):
    """Rule 16: only when backups > 0 [...] the backups are rotated"""
    p = str(tmp_path / "log.txt")
    _write(p, "first")
    replace_file(p, lambda f: f.write("second"), backups=0)
    assert not os.path.exists(p + ".bak1")
    q = str(tmp_path / "day.txt")
    _write(q, "mon")
    _write(q + ".bak1", "sun")
    replace_file(q, lambda f: f.write("tue"), backups=0)
    assert _read(q + ".bak1") == "sun"


def test_rule23_path_holds_old_content_when_the_final_move_fails(tmp_path):
    """Rule 23: with os.link [...] so path itself never disappears [...] path then still holds the old content"""
    p = str(tmp_path / "ledger.txt")
    _write(p, "balance 10")
    before = set(os.listdir(tmp_path))

    def writer(f):
        f.write("balance 99")
        # the temporary file is taken away, so the final move cannot succeed
        for name in set(os.listdir(tmp_path)) - before:
            os.remove(os.path.join(str(tmp_path), name))

    try:
        replace_file(p, writer)
    except Exception:
        pass
    assert os.path.exists(p)
    assert _read(p) == "balance 10"


def test_rule25_temp_file_is_removed_when_the_final_move_fails(tmp_path):
    """Rule 25: If the rotation or the final move raises, the temporary file is removed"""
    target = tmp_path / "report.txt"
    target.mkdir()
    (target / "inside.txt").write_text("x", encoding="utf-8")
    # path is a directory that is not empty, so the temporary file cannot be moved onto it
    try:
        replace_file(str(target), lambda f: f.write("new text"), backups=0)
    except Exception:
        pass
    assert os.listdir(tmp_path) == ["report.txt"]


def test_rule26_exception_of_the_final_move_propagates(tmp_path):
    """Rule 26: If the rotation or the final move raises [...] and the exception propagates"""
    p = str(tmp_path / "ledger.txt")
    _write(p, "balance 10")
    before = set(os.listdir(tmp_path))

    def writer(f):
        f.write("balance 99")
        # the temporary file is taken away, so the final move cannot succeed
        for name in set(os.listdir(tmp_path)) - before:
            os.remove(os.path.join(str(tmp_path), name))

    with pytest.raises(Exception):
        replace_file(p, writer, backups=0)


def test_rule28_backups_zero_returns_none(tmp_path):
    """Rule 28: and None otherwise, so backups == 0 [...] returns None"""
    p = str(tmp_path / "log.txt")
    _write(p, "first")
    assert replace_file(p, lambda f: f.write("second"), backups=0) is None
    assert replace_file(p, lambda f: f.write("third"), backups=0, validate=lambda text: True) is None

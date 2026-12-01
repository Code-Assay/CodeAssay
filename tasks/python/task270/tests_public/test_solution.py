import os

import pytest

from src.solution import ValidationError, replace_file


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def write(p, text):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def test_new_file_returns_none_and_creates_content(tmp_path):
    p = str(tmp_path / "new.txt")
    assert replace_file(p, lambda f: f.write("hello\nworld\n")) is None
    assert read(p) == "hello\nworld\n"
    assert sorted(os.listdir(tmp_path)) == ["new.txt"]


def test_validation_failure_raises_and_keeps_original(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")
    with pytest.raises(ValidationError) as info:
        replace_file(p, lambda f: f.write("bad"), validate=lambda s: "good" in s)
    assert isinstance(info.value, ValueError)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_zero_backups_keeps_none(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    assert replace_file(p, lambda f: f.write("new"), backups=0) is None
    assert read(p) == "new"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_validator_receives_new_content_and_passes(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    seen = []

    def validate(s):
        seen.append(s)
        return True

    assert replace_file(p, lambda f: f.write("line1\nline2"), validate=validate) == p + ".bak1"
    assert seen == ["line1\nline2"]
    assert read(p) == "line1\nline2"
    assert read(p + ".bak1") == "old"


def test_empty_writer_produces_empty_file_and_validator_sees_empty_string(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    seen = []
    assert replace_file(p, lambda f: None, validate=lambda s: seen.append(s) or True) == p + ".bak1"
    assert seen == [""]
    assert read(p) == ""
    assert read(p + ".bak1") == "old"


def test_validator_exception_propagates_and_removes_temp(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")

    def validate(s):
        raise KeyError("nope")

    with pytest.raises(KeyError):
        replace_file(p, lambda f: f.write("x"), validate=validate)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_path_is_present_at_every_moment_and_temp_is_removed_when_the_final_move_fails(tmp_path, monkeypatch):
    p = str(tmp_path / "data.txt")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("v1")
    real_replace = os.replace
    seen = []

    def watching_replace(src, dst):
        seen.append(os.path.exists(p))
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", watching_replace)
    assert replace_file(p, lambda f: f.write("v2"), backups=2) == p + ".bak1"
    assert seen and all(seen)
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == "v2"
    with open(p + ".bak1", encoding="utf-8") as fh:
        assert fh.read() == "v1"

    def failing_replace(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError):
        replace_file(p, lambda f: f.write("v3"), backups=1)
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == "v2"
    assert [n for n in os.listdir(tmp_path) if n.endswith(".tmp")] == []

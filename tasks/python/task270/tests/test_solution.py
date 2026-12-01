import os

import pytest

from src.solution import ValidationError, replace_file


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def write(p, text):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def test_example_from_description(tmp_path):
    p = str(tmp_path / "conf.txt")
    write(p, "v1")
    assert replace_file(p, lambda f: f.write("v2")) == p + ".bak1"
    assert read(p) == "v2"
    assert read(p + ".bak1") == "v1"
    assert replace_file(p, lambda f: f.write("v3"), backups=2) == p + ".bak1"
    assert read(p) == "v3"
    assert read(p + ".bak1") == "v2"
    assert read(p + ".bak2") == "v1"


def test_new_file_returns_none_and_creates_content(tmp_path):
    p = str(tmp_path / "new.txt")
    assert replace_file(p, lambda f: f.write("hello\nworld\n")) is None
    assert read(p) == "hello\nworld\n"
    assert sorted(os.listdir(tmp_path)) == ["new.txt"]


def test_writer_exception_leaves_original_and_no_temp(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")

    def bad(f):
        f.write("partial")
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        replace_file(p, bad)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_validation_failure_raises_and_keeps_original(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")
    with pytest.raises(ValidationError) as info:
        replace_file(p, lambda f: f.write("bad"), validate=lambda s: "good" in s)
    assert isinstance(info.value, ValueError)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_negative_backups_raises_before_writer_runs(tmp_path):
    p = str(tmp_path / "a.txt")
    calls = []
    with pytest.raises(ValueError):
        replace_file(p, lambda f: calls.append(1), backups=-1)
    assert calls == []
    assert os.listdir(tmp_path) == []


def test_zero_backups_keeps_none(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    assert replace_file(p, lambda f: f.write("new"), backups=0) is None
    assert read(p) == "new"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_rotation_drops_oldest_beyond_limit(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "v1")
    for text in ["v2", "v3", "v4"]:
        assert replace_file(p, lambda f, t=text: f.write(t), backups=2) == p + ".bak1"
    assert read(p) == "v4"
    assert read(p + ".bak1") == "v3"
    assert read(p + ".bak2") == "v2"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1", "a.txt.bak2"]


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


def test_rotation_with_gap_in_backups(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "cur")
    write(p + ".bak1", "b1")
    write(p + ".bak3", "b3")
    assert replace_file(p, lambda f: f.write("new"), backups=3) == p + ".bak1"
    assert read(p) == "new"
    assert read(p + ".bak1") == "cur"
    assert read(p + ".bak2") == "b1"
    assert read(p + ".bak3") == "b3"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1", "a.txt.bak2", "a.txt.bak3"]


def test_empty_writer_produces_empty_file_and_validator_sees_empty_string(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    seen = []
    assert replace_file(p, lambda f: None, validate=lambda s: seen.append(s) or True) == p + ".bak1"
    assert seen == [""]
    assert read(p) == ""
    assert read(p + ".bak1") == "old"


def test_no_rotation_when_path_missing_even_with_old_backups(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p + ".bak1", "b1")
    assert replace_file(p, lambda f: f.write("fresh"), backups=3) is None
    assert read(p) == "fresh"
    assert read(p + ".bak1") == "b1"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1"]


def test_validator_exception_propagates_and_removes_temp(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")

    def validate(s):
        raise KeyError("nope")

    with pytest.raises(KeyError):
        replace_file(p, lambda f: f.write("x"), validate=validate)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_default_keeps_one_backup_and_temp_file_lives_in_same_directory(tmp_path):
    path = tmp_path / "cfg.txt"
    path.write_text("v1", encoding="utf-8")
    seen = []

    def writer(fh):
        seen.append(sorted(name for name in os.listdir(tmp_path) if name.startswith(".cfg.txt.")))
        fh.write("v2")

    replace_file(str(path), writer)
    replace_file(str(path), lambda fh: fh.write("v3"))
    assert len(seen) == 1 and len(seen[0]) == 1
    assert path.read_text(encoding="utf-8") == "v3"
    assert (tmp_path / "cfg.txt.bak1").read_text(encoding="utf-8") == "v2"
    assert not (tmp_path / "cfg.txt.bak2").exists()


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

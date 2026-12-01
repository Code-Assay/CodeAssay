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


def test_negative_backups_raises_before_writer_runs(tmp_path):
    p = str(tmp_path / "a.txt")
    calls = []
    with pytest.raises(ValueError):
        replace_file(p, lambda f: calls.append(1), backups=-1)
    assert calls == []
    assert os.listdir(tmp_path) == []


def test_rotation_drops_oldest_beyond_limit(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "v1")
    for text in ["v2", "v3", "v4"]:
        assert replace_file(p, lambda f, t=text: f.write(t), backups=2) == p + ".bak1"
    assert read(p) == "v4"
    assert read(p + ".bak1") == "v3"
    assert read(p + ".bak2") == "v2"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1", "a.txt.bak2"]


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


def test_no_rotation_when_path_missing_even_with_old_backups(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p + ".bak1", "b1")
    assert replace_file(p, lambda f: f.write("fresh"), backups=3) is None
    assert read(p) == "fresh"
    assert read(p + ".bak1") == "b1"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1"]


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

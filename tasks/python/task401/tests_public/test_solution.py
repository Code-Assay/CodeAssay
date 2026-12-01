import os

import pytest

from src.solution import dedupe, find_duplicates


def build(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("same")
    (tmp_path / "sub" / "b.txt").write_text("same")
    (tmp_path / "c.txt").write_text("other")
    return str(tmp_path)


def test_no_duplicates(tmp_path):
    (tmp_path / "x").write_text("1")
    (tmp_path / "y").write_text("22")
    assert find_duplicates(str(tmp_path)) == []
    assert dedupe(str(tmp_path)) == 0


def test_hardlink_action_links_duplicates(tmp_path):
    root = build(tmp_path)
    assert dedupe(root, action="hardlink") == 4
    a = os.stat(tmp_path / "a.txt")
    b = os.stat(tmp_path / "sub" / "b.txt")
    assert a.st_ino == b.st_ino
    assert dedupe(root) == 4


def test_same_size_different_content_and_same_head_different_tail(tmp_path):
    (tmp_path / "p").write_bytes(b"x" * 5000 + b"a")
    (tmp_path / "q").write_bytes(b"x" * 5000 + b"b")
    (tmp_path / "r").write_bytes(b"y" * 5001)
    assert find_duplicates(str(tmp_path)) == []


def test_groups_sorted_and_multiple_groups(tmp_path):
    for name, content in (("z1", "zz"), ("z2", "zz"), ("m1", "mmm"), ("m2", "mmm"), ("m3", "mmm")):
        (tmp_path / name).write_text(content)
    assert find_duplicates(str(tmp_path)) == [["m1", "m2", "m3"], ["z1", "z2"]]
    assert dedupe(str(tmp_path)) == 3 + 3 + 2


def test_report_action_changes_nothing(tmp_path):
    root = build(tmp_path)
    before = {p: os.stat(p).st_ino for p in (tmp_path / "a.txt", tmp_path / "sub" / "b.txt")}
    dedupe(root, action="report")
    assert {p: os.stat(p).st_ino for p in before} == before


def test_symlinked_directories_are_not_followed_and_defaults_apply(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "real" / "a").write_text("1")
    (tmp_path / "b").write_text("1")
    os.symlink(tmp_path / "real", tmp_path / "linkdir")
    assert find_duplicates(str(tmp_path)) == [["b", "real/a"]]
    assert dedupe(str(tmp_path)) == 1

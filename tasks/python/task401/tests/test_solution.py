import os

import pytest

from src.solution import dedupe, find_duplicates


def build(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("same")
    (tmp_path / "sub" / "b.txt").write_text("same")
    (tmp_path / "c.txt").write_text("other")
    return str(tmp_path)


def test_worked_example(tmp_path):
    root = build(tmp_path)
    assert find_duplicates(root) == [["a.txt", "sub/b.txt"]]
    assert dedupe(root) == 4
    assert (tmp_path / "sub" / "b.txt").read_text() == "same"


def test_no_duplicates(tmp_path):
    (tmp_path / "x").write_text("1")
    (tmp_path / "y").write_text("22")
    assert find_duplicates(str(tmp_path)) == []
    assert dedupe(str(tmp_path)) == 0


def test_missing_root_and_bad_arguments(tmp_path):
    with pytest.raises(FileNotFoundError):
        find_duplicates(str(tmp_path / "nope"))
    with pytest.raises(ValueError):
        find_duplicates(str(tmp_path), min_size=-1)
    with pytest.raises(ValueError):
        find_duplicates(str(tmp_path), min_size=True)
    with pytest.raises(ValueError):
        dedupe(str(tmp_path), action="delete")


def test_hardlink_action_links_duplicates(tmp_path):
    root = build(tmp_path)
    assert dedupe(root, action="hardlink") == 4
    a = os.stat(tmp_path / "a.txt")
    b = os.stat(tmp_path / "sub" / "b.txt")
    assert a.st_ino == b.st_ino
    assert dedupe(root) == 4


def test_min_size_excludes_small_and_empty_files(tmp_path):
    (tmp_path / "e1").write_text("")
    (tmp_path / "e2").write_text("")
    (tmp_path / "s1").write_text("ab")
    (tmp_path / "s2").write_text("ab")
    assert find_duplicates(str(tmp_path)) == [["s1", "s2"]]
    assert find_duplicates(str(tmp_path), min_size=0) == [["e1", "e2"], ["s1", "s2"]]
    assert find_duplicates(str(tmp_path), min_size=3) == []


def test_same_size_different_content_and_same_head_different_tail(tmp_path):
    (tmp_path / "p").write_bytes(b"x" * 5000 + b"a")
    (tmp_path / "q").write_bytes(b"x" * 5000 + b"b")
    (tmp_path / "r").write_bytes(b"y" * 5001)
    assert find_duplicates(str(tmp_path)) == []


def test_symlinks_are_skipped_and_hidden_files_included(tmp_path):
    (tmp_path / ".h1").write_text("hidden")
    (tmp_path / ".d").mkdir()
    (tmp_path / ".d" / "h2").write_text("hidden")
    os.symlink(tmp_path / ".h1", tmp_path / "link")
    assert find_duplicates(str(tmp_path)) == [[".d/h2", ".h1"]]


def test_groups_sorted_and_multiple_groups(tmp_path):
    for name, content in (("z1", "zz"), ("z2", "zz"), ("m1", "mmm"), ("m2", "mmm"), ("m3", "mmm")):
        (tmp_path / name).write_text(content)
    assert find_duplicates(str(tmp_path)) == [["m1", "m2", "m3"], ["z1", "z2"]]
    assert dedupe(str(tmp_path)) == 3 + 3 + 2


def test_large_identical_files_group_by_full_hash(tmp_path):
    data = bytes(range(256)) * 100
    (tmp_path / "big1").write_bytes(data)
    (tmp_path / "big2").write_bytes(data)
    assert find_duplicates(str(tmp_path)) == [["big1", "big2"]]
    assert dedupe(str(tmp_path)) == len(data)


def test_report_action_changes_nothing(tmp_path):
    root = build(tmp_path)
    before = {p: os.stat(p).st_ino for p in (tmp_path / "a.txt", tmp_path / "sub" / "b.txt")}
    dedupe(root, action="report")
    assert {p: os.stat(p).st_ino for p in before} == before


def test_empty_root(tmp_path):
    assert find_duplicates(str(tmp_path)) == []


def test_symlinked_directories_are_not_followed_and_defaults_apply(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "real" / "a").write_text("1")
    (tmp_path / "b").write_text("1")
    os.symlink(tmp_path / "real", tmp_path / "linkdir")
    assert find_duplicates(str(tmp_path)) == [["b", "real/a"]]
    assert dedupe(str(tmp_path)) == 1


def test_groups_are_sorted_by_their_first_path(tmp_path):
    for name, text in (("a", "xx"), ("z", "xx"), ("b", "yy"), ("c", "yy")):
        (tmp_path / name).write_text(text)
    assert find_duplicates(str(tmp_path)) == [["a", "z"], ["b", "c"]]

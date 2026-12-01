import os

import pytest

from src.solution import publish_directory, rollback


def make(root, name, content):
    d = root / name
    d.mkdir()
    (d / "file.txt").write_text(content)
    return str(d)


def content(path):
    return open(os.path.join(path, "file.txt")).read()


def test_worked_example(tmp_path):
    target = str(tmp_path / "site")
    assert publish_directory(make(tmp_path, "v1", "one"), target, keep=1) is None
    assert publish_directory(make(tmp_path, "v2", "two"), target, keep=1) == target + ".old.1"
    assert publish_directory(make(tmp_path, "v3", "three"), target, keep=1) == target + ".old.2"
    assert not os.path.exists(target + ".old.1")
    assert content(target) == "three"
    assert rollback(target) == target + ".old.2"
    assert content(target) == "two"
    assert not os.path.exists(target + ".old.2")


def test_first_publish_moves_staging(tmp_path):
    staging = make(tmp_path, "stage", "x")
    target = str(tmp_path / "out")
    assert publish_directory(staging, target) is None
    assert not os.path.exists(staging)
    assert content(target) == "x"


def test_missing_staging_and_bad_keep(tmp_path):
    target = str(tmp_path / "out")
    with pytest.raises(FileNotFoundError):
        publish_directory(str(tmp_path / "nope"), target)
    with pytest.raises(ValueError):
        publish_directory(make(tmp_path, "s", "x"), target, keep=-1)
    with pytest.raises(ValueError):
        publish_directory(str(tmp_path / "s"), target, keep=True)


def test_keep_two_retains_two_versions(tmp_path):
    target = str(tmp_path / "t")
    for i in range(4):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=2)
    assert not os.path.exists(target + ".old.1")
    assert content(target + ".old.2") == "1"
    assert content(target + ".old.3") == "2"
    assert content(target) == "3"


def test_keep_zero_retains_nothing(tmp_path):
    target = str(tmp_path / "t")
    publish_directory(make(tmp_path, "a", "a"), target, keep=0)
    assert publish_directory(make(tmp_path, "b", "b"), target, keep=0) == target + ".old.1"
    assert not os.path.exists(target + ".old.1")


def test_rollback_without_retired_versions_returns_none(tmp_path):
    target = str(tmp_path / "t")
    assert rollback(target) is None
    publish_directory(make(tmp_path, "a", "a"), target)
    assert rollback(target) is None
    assert content(target) == "a"


def test_numbering_continues_after_gaps(tmp_path):
    target = str(tmp_path / "t")
    for i in range(3):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=1)
    assert os.path.exists(target + ".old.2") and not os.path.exists(target + ".old.1")
    assert publish_directory(make(tmp_path, "v3", "3"), target, keep=5) == target + ".old.3"


def test_rollback_twice_walks_back_through_versions(tmp_path):
    target = str(tmp_path / "t")
    for i in range(3):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=5)
    assert rollback(target) == target + ".old.2"
    assert content(target) == "1"
    assert rollback(target) == target + ".old.1"
    assert content(target) == "0"
    assert rollback(target) is None


def test_nested_trees_are_moved_intact(tmp_path):
    staging = tmp_path / "deep"
    (staging / "a" / "b").mkdir(parents=True)
    (staging / "a" / "b" / "c.txt").write_text("deep")
    target = str(tmp_path / "t")
    publish_directory(str(staging), target)
    assert open(os.path.join(target, "a", "b", "c.txt")).read() == "deep"


def test_rollback_when_target_missing_restores_newest(tmp_path):
    target = str(tmp_path / "t")
    publish_directory(make(tmp_path, "a", "a"), target)
    publish_directory(make(tmp_path, "b", "b"), target)
    import shutil
    shutil.rmtree(target)
    assert rollback(target) == target + ".old.1"
    assert content(target) == "a"


def test_unrelated_siblings_are_not_touched(tmp_path):
    target = str(tmp_path / "t")
    (tmp_path / "t.old.notanumber").mkdir()
    (tmp_path / "tx.old.1").mkdir()
    publish_directory(make(tmp_path, "a", "a"), target)
    publish_directory(make(tmp_path, "b", "b"), target, keep=0)
    assert (tmp_path / "t.old.notanumber").exists() and (tmp_path / "tx.old.1").exists()


def test_default_keep_is_two(tmp_path):
    target = str(tmp_path / "site")
    for version in ("v1", "v2", "v3", "v4"):
        publish_directory(make(tmp_path, version, version), target)
    assert not os.path.exists(target + ".old.1")
    assert os.path.isdir(target + ".old.2") and os.path.isdir(target + ".old.3")
    assert content(target) == "v4"


def test_failed_second_rename_leaves_retired_tree_for_rollback(tmp_path, monkeypatch):
    target = str(tmp_path / "t")
    publish_directory(make(tmp_path, "v1", "one"), target)
    staging = make(tmp_path, "v2", "two")
    real_rename = os.rename
    calls = []

    def flaky(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise OSError("disk error")
        real_rename(src, dst)

    monkeypatch.setattr(os, "rename", flaky)
    with pytest.raises(OSError):
        publish_directory(staging, target)
    monkeypatch.undo()
    assert not os.path.exists(target)
    assert content(target + ".old.1") == "one"
    assert content(staging) == "two"
    assert rollback(target) == target + ".old.1"
    assert content(target) == "one"

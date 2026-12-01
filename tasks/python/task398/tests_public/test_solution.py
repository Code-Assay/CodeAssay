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


def test_first_publish_moves_staging(tmp_path):
    staging = make(tmp_path, "stage", "x")
    target = str(tmp_path / "out")
    assert publish_directory(staging, target) is None
    assert not os.path.exists(staging)
    assert content(target) == "x"


def test_keep_two_retains_two_versions(tmp_path):
    target = str(tmp_path / "t")
    for i in range(4):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=2)
    assert not os.path.exists(target + ".old.1")
    assert content(target + ".old.2") == "1"
    assert content(target + ".old.3") == "2"
    assert content(target) == "3"


def test_rollback_without_retired_versions_returns_none(tmp_path):
    target = str(tmp_path / "t")
    assert rollback(target) is None
    publish_directory(make(tmp_path, "a", "a"), target)
    assert rollback(target) is None
    assert content(target) == "a"


def test_rollback_twice_walks_back_through_versions(tmp_path):
    target = str(tmp_path / "t")
    for i in range(3):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=5)
    assert rollback(target) == target + ".old.2"
    assert content(target) == "1"
    assert rollback(target) == target + ".old.1"
    assert content(target) == "0"
    assert rollback(target) is None


def test_rollback_when_target_missing_restores_newest(tmp_path):
    target = str(tmp_path / "t")
    publish_directory(make(tmp_path, "a", "a"), target)
    publish_directory(make(tmp_path, "b", "b"), target)
    import shutil
    shutil.rmtree(target)
    assert rollback(target) == target + ".old.1"
    assert content(target) == "a"


def test_default_keep_is_two(tmp_path):
    target = str(tmp_path / "site")
    for version in ("v1", "v2", "v3", "v4"):
        publish_directory(make(tmp_path, version, version), target)
    assert not os.path.exists(target + ".old.1")
    assert os.path.isdir(target + ".old.2") and os.path.isdir(target + ".old.3")
    assert content(target) == "v4"

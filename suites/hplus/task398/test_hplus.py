import os

import pytest

from src.solution import publish_directory, rollback


def make(root, name, content):
    d = root / name
    d.mkdir()
    (d / "file.txt").write_text(content)
    return str(d)


def content(path):
    with open(os.path.join(path, "file.txt")) as f:
        return f.read()


def test_rule06_kept_versions_are_those_with_the_largest_numbers(tmp_path):
    """Rule 6: (largest N)"""
    target = str(tmp_path / "site")
    for i in range(3):
        publish_directory(make(tmp_path, f"v{i}", str(i)), target, keep=5)
    os.utime(target + ".old.1", (1600000000, 1600000000))
    os.utime(target + ".old.2", (1000000000, 1000000000))
    os.utime(target, (1300000000, 1300000000))
    publish_directory(make(tmp_path, "v3", "3"), target, keep=1)
    assert os.path.isdir(target + ".old.3")
    assert not os.path.exists(target + ".old.1")
    assert not os.path.exists(target + ".old.2")

    target = str(tmp_path / "app")
    for i in range(12):
        publish_directory(make(tmp_path, f"a{i}", str(i)), target, keep=3)
    for n in (9, 10, 11):
        assert os.path.isdir(f"{target}.old.{n}")
    assert not os.path.exists(target + ".old.8")


def test_rule12_staging_that_is_no_directory_raises_file_not_found(tmp_path):
    """Rule 12: staging must be an existing directory (FileNotFoundError otherwise)"""
    staging = tmp_path / "bundle"
    staging.write_text("a regular file")
    with pytest.raises(FileNotFoundError):
        publish_directory(str(staging), str(tmp_path / "site"))
    target = str(tmp_path / "live")
    publish_directory(make(tmp_path, "first", "1"), target)
    with pytest.raises(FileNotFoundError):
        publish_directory(str(tmp_path / "missing"), target)


def test_rule13_keep_that_is_not_an_int_raises_value_error(tmp_path):
    """Rule 13: keep must be an int [...] ValueError"""
    target = str(tmp_path / "site")
    with pytest.raises(ValueError):
        publish_directory(make(tmp_path, "s1", "x"), target, keep=1.5)
    with pytest.raises(ValueError):
        publish_directory(make(tmp_path, "s2", "x"), target, keep="2")
    with pytest.raises(ValueError):
        publish_directory(make(tmp_path, "s3", "x"), target, keep=None)


def test_rule16_rollback_restores_the_version_with_the_largest_number(tmp_path):
    """Rule 16: rollback restores the retired version with the largest N"""
    target = str(tmp_path / "site")
    for i in range(4):
        publish_directory(make(tmp_path, f"v{i}", f"v{i}"), target, keep=3)
    rollback(target)
    assert content(target) == "v2"

    target = str(tmp_path / "app")
    for i in range(12):
        publish_directory(make(tmp_path, f"a{i}", f"a{i}"), target, keep=12)
    rollback(target)
    assert content(target) == "a10"


def test_rule17_rollback_removes_the_tree_that_was_at_target(tmp_path):
    """Rule 17: the current target is removed recursively"""
    target = str(tmp_path / "site")
    publish_directory(make(tmp_path, "v1", "one"), target)
    staging = tmp_path / "v2"
    (staging / "assets" / "img").mkdir(parents=True)
    (staging / "assets" / "img" / "logo.txt").write_text("two")
    (staging / "second.txt").write_text("two")
    publish_directory(str(staging), target)
    rollback(target)
    left = [name for _, _, files in os.walk(tmp_path) for name in files if name in ("logo.txt", "second.txt")]
    assert left == []


def test_rule21_rollback_without_retired_version_returns_none(tmp_path):
    """Rule 21: when no retired version exists rollback returns None"""
    assert rollback(str(tmp_path / "never")) is None
    target = str(tmp_path / "site")
    publish_directory(make(tmp_path, "a", "1"), target, keep=0)
    publish_directory(make(tmp_path, "b", "2"), target, keep=0)
    assert rollback(target) is None


def test_rule22_rollback_without_retired_version_leaves_target(tmp_path):
    """Rule 22: and leaves target untouched"""
    target = str(tmp_path / "site")
    publish_directory(make(tmp_path, "a", "1"), target, keep=0)
    publish_directory(make(tmp_path, "b", "2"), target, keep=0)
    rollback(target)
    assert content(target) == "2"

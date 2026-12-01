import os

import pytest

from src.solution import SandboxEscape, is_inside, resolve_in_sandbox


def make_root(tmp_path):
    root = tmp_path / "r"
    (root / "a").mkdir(parents=True)
    (root / "a" / "b.txt").write_text("x")
    (tmp_path / "outside.txt").write_text("secret")
    return root


def test_worked_example(tmp_path):
    root = make_root(tmp_path)
    expected = str((root / "a" / "b.txt").resolve())
    assert resolve_in_sandbox(str(root), "a/../a/b.txt") == expected
    assert resolve_in_sandbox(str(root), "/a/b.txt") == expected
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "../etc/passwd")


def test_escape_through_dotdot_raises_sandbox_escape(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "a/../../outside.txt")


def test_symlink_pointing_inside_is_accepted(tmp_path):
    root = make_root(tmp_path)
    os.symlink(root / "a" / "b.txt", root / "inner_link.txt")
    assert resolve_in_sandbox(str(root), "inner_link.txt") == str((root / "a" / "b.txt").resolve())


def test_empty_path_and_dot_resolve_to_root(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "") == str(root.resolve())
    assert resolve_in_sandbox(str(root), ".") == str(root.resolve())


def test_is_inside_true_and_false_cases(tmp_path):
    root = make_root(tmp_path)
    assert is_inside(str(root), str(root)) is True
    assert is_inside(str(root), str(root / "a")) is True
    assert is_inside(str(root), str(tmp_path / "outside.txt")) is False
    assert is_inside(str(root), str(tmp_path / "r2")) is False


def test_multiple_leading_slashes_are_stripped(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "///a/b.txt") == str((root / "a" / "b.txt").resolve())

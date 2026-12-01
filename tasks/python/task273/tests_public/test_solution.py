import os

import pytest

from src.solution import SandboxEscape, is_inside, resolve_in_sandbox


def make_root(tmp_path):
    root = tmp_path / "r"
    (root / "a").mkdir(parents=True)
    (root / "a" / "b.txt").write_text("x")
    (tmp_path / "outside.txt").write_text("secret")
    return root


def test_nonexistent_target_inside_root_is_allowed(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "new/file.txt") == str(root.resolve() / "new" / "file.txt")


def test_symlink_pointing_outside_is_rejected(tmp_path):
    root = make_root(tmp_path)
    os.symlink(tmp_path / "outside.txt", root / "link.txt")
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "link.txt")


def test_nul_character_raises_plain_value_error(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(ValueError) as info:
        resolve_in_sandbox(str(root), "a\x00b")
    assert not isinstance(info.value, SandboxEscape)


def test_sandbox_escape_is_a_value_error_and_prefix_trick_fails(tmp_path):
    root = make_root(tmp_path)
    (tmp_path / "r2").mkdir()
    assert issubclass(SandboxEscape, ValueError)
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "../r2")


def test_non_str_arguments_raise_type_error(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(TypeError):
        resolve_in_sandbox(str(root), b"a")
    with pytest.raises(TypeError):
        resolve_in_sandbox(None, "a")


def test_type_and_nul_checks_apply_to_each_argument_alone(tmp_path):
    root = str(tmp_path)
    with pytest.raises(TypeError):
        resolve_in_sandbox(123, "a.txt")
    with pytest.raises(TypeError):
        resolve_in_sandbox(root, b"a.txt")
    with pytest.raises(ValueError):
        resolve_in_sandbox(root, "a\x00b")
    with pytest.raises(ValueError):
        resolve_in_sandbox(root + "\x00", "a.txt")

import os
import pathlib

import pytest

from src.solution import SandboxEscape, is_inside, resolve_in_sandbox


def test_rule01_sandbox_escape_is_a_value_error(tmp_path):
    """Rule 1: class SandboxEscape(ValueError)"""
    assert issubclass(SandboxEscape, ValueError)
    with pytest.raises(ValueError):
        resolve_in_sandbox(str(tmp_path), "../../elsewhere/x.txt")


def test_rule06_root_given_through_a_symlink_is_resolved(tmp_path):
    """Rule 6: root is resolved with os.path.realpath"""
    real = tmp_path / "real"
    (real / "docs").mkdir(parents=True)
    (real / "docs" / "n.txt").write_text("x")
    link = tmp_path / "alias"
    os.symlink(real, link)
    base = os.path.realpath(str(real))
    assert resolve_in_sandbox(str(link), "docs/n.txt") == os.path.join(base, "docs", "n.txt")
    assert resolve_in_sandbox(str(link), "docs") == os.path.join(base, "docs")


def test_rule08_links_that_point_outside_root_are_rejected(tmp_path):
    """Rule 8: the candidate os.path.join(root, user_path) is resolved with os.path.realpath, which follows symlinks [...] so a symlink inside root that points outside root is rejected"""
    root = tmp_path / "box"
    (root / "sub").mkdir(parents=True)
    other = tmp_path / "other"
    other.mkdir()
    (other / "data.txt").write_text("secret")
    os.symlink(other, root / "exit")
    os.symlink(other / "data.txt", root / "sub" / "peek.txt")
    for user_path in ("exit", "exit/data.txt", "exit/not_there.txt", "sub/peek.txt"):
        with pytest.raises(SandboxEscape):
            resolve_in_sandbox(str(root), user_path)


def test_rule10_target_that_does_not_exist_is_resolved(tmp_path):
    """Rule 10: the target itself does not need to exist"""
    root = tmp_path / "box"
    (root / "sub").mkdir(parents=True)
    base = os.path.realpath(str(root))
    assert resolve_in_sandbox(str(root), "sub/ghost.bin") == os.path.join(base, "sub", "ghost.bin")
    assert resolve_in_sandbox(str(root), "no/such/dir/at/all") == os.path.join(base, "no", "such", "dir", "at", "all")


def test_rule11_nul_character_in_user_path_raises_value_error(tmp_path):
    """Rule 11: A user_path containing a NUL character raises ValueError"""
    for user_path in ("\x00", "notes\x00.txt", "sub/\x00/x", "/abs\x00"):
        with pytest.raises(ValueError):
            resolve_in_sandbox(str(tmp_path), user_path)


def test_rule12_nul_character_error_is_not_a_sandbox_escape(tmp_path):
    """Rule 12: (not SandboxEscape)"""
    for user_path in ("\x00", "notes\x00.txt", "sub/b\x00/c"):
        with pytest.raises(ValueError) as info:
            resolve_in_sandbox(str(tmp_path), user_path)
        assert not isinstance(info.value, SandboxEscape)


def test_rule13_root_that_is_not_a_str_raises_type_error(tmp_path):
    """Rule 13: a non-str root [...] raises TypeError"""
    for root in (pathlib.Path(str(tmp_path)), os.fsencode(str(tmp_path)), [str(tmp_path)]):
        with pytest.raises(TypeError):
            resolve_in_sandbox(root, "a.txt")


def test_rule14_user_path_that_is_not_a_str_raises_type_error(tmp_path):
    """Rule 14: or user_path raises TypeError"""
    for user_path in (pathlib.PurePosixPath("a.txt"), 42, None, ["a.txt"]):
        with pytest.raises(TypeError):
            resolve_in_sandbox(str(tmp_path), user_path)


def test_rule17_is_inside_resolves_path_before_the_comparison(tmp_path):
    """Rule 17: after realpath"""
    root = tmp_path / "box"
    (root / "sub").mkdir(parents=True)
    other = tmp_path / "other"
    other.mkdir()
    os.symlink(other, root / "exit")
    base = os.path.realpath(str(root))
    outside = os.path.realpath(str(other))
    assert not is_inside(base, os.path.join(base, "sub", "..", "..", "other"))
    assert not is_inside(base, os.path.join(base, "exit"))
    assert is_inside(base, os.path.join(outside, "..", "box", "sub"))

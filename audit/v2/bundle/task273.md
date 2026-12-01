# task273: Path Sandbox Resolver

## Description

Implement class SandboxEscape(ValueError), is_inside(root: str, path: str) -> bool, and resolve_in_sandbox(root: str, user_path: str) -> str. resolve_in_sandbox interprets user_path relative to root and returns the absolute resolved path as a str, or raises SandboxEscape when the resolved path is neither root itself nor located under root. Resolution: root is resolved with os.path.realpath; an absolute user_path has its leading separators removed so it is treated as relative to root; the candidate os.path.join(root, user_path) is resolved with os.path.realpath, which follows symlinks and collapses '..' segments, so a symlink inside root that points outside root is rejected while '..' segments that stay inside are accepted; the target itself does not need to exist. A user_path containing a NUL character raises ValueError (not SandboxEscape); a non-str root or user_path raises TypeError; an empty user_path resolves to root. is_inside returns True when path, after realpath, equals root or starts with root plus a separator. Example: with root /r and an existing file /r/a/b.txt, resolve_in_sandbox('/r', 'a/../a/b.txt') ends with '/a/b.txt', resolve_in_sandbox('/r', '/a/b.txt') gives the same path, and resolve_in_sandbox('/r', '../etc/passwd') raises SandboxEscape.

## Reference solution (src/solution.py)

```python
import os


class SandboxEscape(ValueError):
    """The requested path resolves outside the sandbox root."""


def is_inside(root: str, path: str) -> bool:
    root_real = os.path.realpath(root)
    path_real = os.path.realpath(path)
    return path_real == root_real or path_real.startswith(root_real.rstrip(os.sep) + os.sep)


def resolve_in_sandbox(root: str, user_path: str) -> str:
    if not isinstance(root, str) or not isinstance(user_path, str):
        raise TypeError("root and user_path must be str")
    if "\x00" in user_path or "\x00" in root:
        raise ValueError("path contains a NUL character")
    root_real = os.path.realpath(root)
    relative = user_path.lstrip("/").lstrip(os.sep)
    candidate = os.path.realpath(os.path.join(root_real, relative))
    if not is_inside(root_real, candidate):
        raise SandboxEscape(f"{user_path!r} resolves outside {root!r}")
    return candidate
```

## Full test suite (tests/test_solution.py)

```python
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


def test_nonexistent_target_inside_root_is_allowed(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "new/file.txt") == str(root.resolve() / "new" / "file.txt")


def test_escape_through_dotdot_raises_sandbox_escape(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "a/../../outside.txt")


def test_symlink_pointing_outside_is_rejected(tmp_path):
    root = make_root(tmp_path)
    os.symlink(tmp_path / "outside.txt", root / "link.txt")
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "link.txt")


def test_symlink_pointing_inside_is_accepted(tmp_path):
    root = make_root(tmp_path)
    os.symlink(root / "a" / "b.txt", root / "inner_link.txt")
    assert resolve_in_sandbox(str(root), "inner_link.txt") == str((root / "a" / "b.txt").resolve())


def test_nul_character_raises_plain_value_error(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(ValueError) as info:
        resolve_in_sandbox(str(root), "a\x00b")
    assert not isinstance(info.value, SandboxEscape)


def test_empty_path_and_dot_resolve_to_root(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "") == str(root.resolve())
    assert resolve_in_sandbox(str(root), ".") == str(root.resolve())


def test_sandbox_escape_is_a_value_error_and_prefix_trick_fails(tmp_path):
    root = make_root(tmp_path)
    (tmp_path / "r2").mkdir()
    assert issubclass(SandboxEscape, ValueError)
    with pytest.raises(SandboxEscape):
        resolve_in_sandbox(str(root), "../r2")


def test_is_inside_true_and_false_cases(tmp_path):
    root = make_root(tmp_path)
    assert is_inside(str(root), str(root)) is True
    assert is_inside(str(root), str(root / "a")) is True
    assert is_inside(str(root), str(tmp_path / "outside.txt")) is False
    assert is_inside(str(root), str(tmp_path / "r2")) is False


def test_non_str_arguments_raise_type_error(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(TypeError):
        resolve_in_sandbox(str(root), b"a")
    with pytest.raises(TypeError):
        resolve_in_sandbox(None, "a")


def test_multiple_leading_slashes_are_stripped(tmp_path):
    root = make_root(tmp_path)
    assert resolve_in_sandbox(str(root), "///a/b.txt") == str((root / "a" / "b.txt").resolve())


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
```

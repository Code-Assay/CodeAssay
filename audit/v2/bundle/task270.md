# task270: Guarded File Replace with Backup

## Description

replace_file(path: str, writer: Callable[[IO[str]], None], backups: int = 1, validate: Callable[[str], bool] | None = None) -> str | None replaces the text file at path so that the file on disk is at every moment either the old content or the complete new content. backups < 0 raises ValueError before anything is written or called. The function creates a temporary file in the same directory as path, opens it in text mode with UTF-8 encoding, calls writer with that handle, flushes it, and calls os.fsync on it. If writer raises, the temporary file is removed and the exception propagates with path untouched. When validate is given, the temporary file is read back as a string and passed to validate; when validate raises, the temporary file is removed and the exception propagates; when it returns a false value, the temporary file is removed and ValidationError, a subclass of ValueError defined in the module, is raised with path untouched. Then, only when backups > 0 and path exists, the backups are rotated: for i from backups - 1 down to 1, if path + '.bak' + str(i) exists it is moved with os.replace to path + '.bak' + str(i + 1), which drops the oldest backup, and then path is linked to path + '.bak1' with os.link after removing any file at that name, so path itself never disappears. Finally the temporary file is moved onto path with os.replace. If the rotation or the final move raises, the temporary file is removed and the exception propagates; path then still holds the old content. The return value is path + '.bak1' when path was moved to a backup in this call and None otherwise, so backups == 0 or a missing path returns None. After the call no temporary file remains in the directory in any outcome. Whether fsync was called cannot be observed from the file system. Example: with p holding 'v1', replace_file(p, lambda f: f.write('v2')) returns p + '.bak1', p now holds 'v2' and p + '.bak1' holds 'v1'; replace_file(p, lambda f: f.write('v3'), backups=2) returns p + '.bak1', and p, p + '.bak1' and p + '.bak2' hold 'v3', 'v2' and 'v1'.

## Reference solution (src/solution.py)

```python
import contextlib
import os
import tempfile
from typing import IO, Callable


class ValidationError(ValueError):
    pass


def replace_file(
    path: str,
    writer: Callable[[IO[str]], None],
    backups: int = 1,
    validate: Callable[[str], bool] | None = None,
) -> str | None:
    if backups < 0:
        raise ValueError("backups must not be negative")
    directory = os.path.dirname(os.path.abspath(path))
    fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            writer(fh)
            fh.flush()
            os.fsync(fh.fileno())
        if validate is not None:
            with open(temp, "r", encoding="utf-8") as fh:
                content = fh.read()
            if not validate(content):
                raise ValidationError(f"validation failed for {path}")
    except BaseException:
        try:
            os.remove(temp)
        except FileNotFoundError:
            pass
        raise
    newest = None
    try:
        if backups > 0 and os.path.exists(path):
            for i in range(backups - 1, 0, -1):
                older = f"{path}.bak{i}"
                if os.path.exists(older):
                    os.replace(older, f"{path}.bak{i + 1}")
            newest = f"{path}.bak1"
            # link rather than move, so path itself never disappears
            with contextlib.suppress(FileNotFoundError):
                os.remove(newest)
            os.link(path, newest)
        os.replace(temp, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp)
        raise
    return newest
```

## Full test suite (tests/test_solution.py)

```python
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


def test_new_file_returns_none_and_creates_content(tmp_path):
    p = str(tmp_path / "new.txt")
    assert replace_file(p, lambda f: f.write("hello\nworld\n")) is None
    assert read(p) == "hello\nworld\n"
    assert sorted(os.listdir(tmp_path)) == ["new.txt"]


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


def test_validation_failure_raises_and_keeps_original(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")
    with pytest.raises(ValidationError) as info:
        replace_file(p, lambda f: f.write("bad"), validate=lambda s: "good" in s)
    assert isinstance(info.value, ValueError)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_negative_backups_raises_before_writer_runs(tmp_path):
    p = str(tmp_path / "a.txt")
    calls = []
    with pytest.raises(ValueError):
        replace_file(p, lambda f: calls.append(1), backups=-1)
    assert calls == []
    assert os.listdir(tmp_path) == []


def test_zero_backups_keeps_none(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    assert replace_file(p, lambda f: f.write("new"), backups=0) is None
    assert read(p) == "new"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


def test_rotation_drops_oldest_beyond_limit(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "v1")
    for text in ["v2", "v3", "v4"]:
        assert replace_file(p, lambda f, t=text: f.write(t), backups=2) == p + ".bak1"
    assert read(p) == "v4"
    assert read(p + ".bak1") == "v3"
    assert read(p + ".bak2") == "v2"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1", "a.txt.bak2"]


def test_validator_receives_new_content_and_passes(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    seen = []

    def validate(s):
        seen.append(s)
        return True

    assert replace_file(p, lambda f: f.write("line1\nline2"), validate=validate) == p + ".bak1"
    assert seen == ["line1\nline2"]
    assert read(p) == "line1\nline2"
    assert read(p + ".bak1") == "old"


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


def test_empty_writer_produces_empty_file_and_validator_sees_empty_string(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "old")
    seen = []
    assert replace_file(p, lambda f: None, validate=lambda s: seen.append(s) or True) == p + ".bak1"
    assert seen == [""]
    assert read(p) == ""
    assert read(p + ".bak1") == "old"


def test_no_rotation_when_path_missing_even_with_old_backups(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p + ".bak1", "b1")
    assert replace_file(p, lambda f: f.write("fresh"), backups=3) is None
    assert read(p) == "fresh"
    assert read(p + ".bak1") == "b1"
    assert sorted(os.listdir(tmp_path)) == ["a.txt", "a.txt.bak1"]


def test_validator_exception_propagates_and_removes_temp(tmp_path):
    p = str(tmp_path / "a.txt")
    write(p, "keep")

    def validate(s):
        raise KeyError("nope")

    with pytest.raises(KeyError):
        replace_file(p, lambda f: f.write("x"), validate=validate)
    assert read(p) == "keep"
    assert sorted(os.listdir(tmp_path)) == ["a.txt"]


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


def test_path_is_present_at_every_moment_and_temp_is_removed_when_the_final_move_fails(tmp_path, monkeypatch):
    p = str(tmp_path / "data.txt")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("v1")
    real_replace = os.replace
    seen = []

    def watching_replace(src, dst):
        seen.append(os.path.exists(p))
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", watching_replace)
    assert replace_file(p, lambda f: f.write("v2"), backups=2) == p + ".bak1"
    assert seen and all(seen)
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == "v2"
    with open(p + ".bak1", encoding="utf-8") as fh:
        assert fh.read() == "v1"

    def failing_replace(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError):
        replace_file(p, lambda f: f.write("v3"), backups=1)
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == "v2"
    assert [n for n in os.listdir(tmp_path) if n.endswith(".tmp")] == []
```

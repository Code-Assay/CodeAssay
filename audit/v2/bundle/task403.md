# task403: Safe Temp Workspace

## Description

Implement class Workspace(root: str, keep: bool = False), a context manager. root must be an existing directory (FileNotFoundError otherwise). On enter it creates a new subdirectory of root named ws-<8 hex chars> chosen with secrets.token_hex(4), retrying on a collision, stores its absolute path in the attribute path, and returns self. write(rel: str, text: str) -> str creates parent directories as needed, writes text as UTF-8, and returns the absolute file path; read(rel: str) -> str returns the file content. Both refuse a rel that is absolute or that resolves outside the workspace (os.path.realpath after joining), raising ValueError, and raise RuntimeError when used outside the with block. listing() -> list[str] returns the relative paths of all files under the workspace with '/' separators, sorted. On exit the subdirectory and everything in it are removed, except when keep is True or when the block raised, in which case the directory is left in place and its path is appended to the class attribute Workspace.kept (a list shared by all instances). Exceptions from the block are never suppressed. Example: with Workspace(root) as ws: ws.write('a/b.txt', 'hi'); ws.read('a/b.txt') == 'hi'; ws.listing() == ['a/b.txt']; after the block ws.path no longer exists.

## Reference solution (src/solution.py)

```python
import os
import secrets
import shutil


class Workspace:
    kept: list = []

    def __init__(self, root: str, keep: bool = False):
        if not os.path.isdir(root):
            raise FileNotFoundError(root)
        self.root = os.path.abspath(root)
        self.keep = keep
        self.path = None
        self._active = False

    def __enter__(self):
        while True:
            candidate = os.path.join(self.root, f"ws-{secrets.token_hex(4)}")
            try:
                os.mkdir(candidate)
            except FileExistsError:
                continue
            break
        self.path = candidate
        self._active = True
        return self

    def __exit__(self, exc_type, exc, tb):
        self._active = False
        if self.keep or exc_type is not None:
            Workspace.kept.append(self.path)
        else:
            shutil.rmtree(self.path)
        return False

    def _resolve(self, rel: str) -> str:
        if not self._active:
            raise RuntimeError("workspace is not active")
        if os.path.isabs(rel):
            raise ValueError("path must be relative")
        full = os.path.realpath(os.path.join(self.path, rel))
        base = os.path.realpath(self.path)
        if full != base and not full.startswith(base + os.sep):
            raise ValueError("path escapes the workspace")
        return full

    def write(self, rel: str, text: str) -> str:
        full = self._resolve(rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)
        return full

    def read(self, rel: str) -> str:
        with open(self._resolve(rel), "r", encoding="utf-8") as fh:
            return fh.read()

    def listing(self) -> list:
        if not self._active:
            raise RuntimeError("workspace is not active")
        found = []
        for dirpath, _, filenames in os.walk(self.path):
            for name in filenames:
                rel = os.path.relpath(os.path.join(dirpath, name), self.path)
                found.append(rel.replace(os.sep, "/"))
        return sorted(found)
```

## Full test suite (tests/test_solution.py)

```python
import os
import re

import pytest

from src.solution import Workspace


def test_worked_example(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        full = ws.write("a/b.txt", "hi")
        assert full == os.path.join(ws.path, "a", "b.txt")
        assert ws.read("a/b.txt") == "hi"
        assert ws.listing() == ["a/b.txt"]
        path = ws.path
    assert not os.path.exists(path)


def test_directory_name_and_location(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        assert os.path.dirname(ws.path) == str(tmp_path)
        assert re.fullmatch(r"ws-[0-9a-f]{8}", os.path.basename(ws.path))
        assert os.path.isabs(ws.path)


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        Workspace(str(tmp_path / "nope"))


def test_keep_flag_retains_directory_and_records_it(tmp_path):
    before = list(Workspace.kept)
    with Workspace(str(tmp_path), keep=True) as ws:
        ws.write("x.txt", "1")
        path = ws.path
    assert os.path.isfile(os.path.join(path, "x.txt"))
    assert Workspace.kept == before + [path]


def test_exception_keeps_directory_and_propagates(tmp_path):
    before = list(Workspace.kept)
    with pytest.raises(KeyError):
        with Workspace(str(tmp_path)) as ws:
            ws.write("x.txt", "1")
            path = ws.path
            raise KeyError("boom")
    assert os.path.isdir(path)
    assert Workspace.kept == before + [path]


def test_escape_attempts_are_refused(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        for rel in ("../evil.txt", "a/../../evil.txt", "/tmp/evil.txt", os.path.abspath("x")):
            with pytest.raises(ValueError):
                ws.write(rel, "x")
            with pytest.raises(ValueError):
                ws.read(rel)
        assert ws.listing() == []
    assert not os.path.exists(os.path.join(str(tmp_path), "evil.txt"))


def test_inside_paths_with_dot_segments_are_allowed(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        ws.write("a/../b.txt", "ok")
        assert ws.read("./b.txt") == "ok"
        assert ws.listing() == ["b.txt"]


def test_use_outside_block_raises(tmp_path):
    ws = Workspace(str(tmp_path))
    with pytest.raises(RuntimeError):
        ws.write("a.txt", "x")
    with ws:
        ws.write("a.txt", "x")
    with pytest.raises(RuntimeError):
        ws.read("a.txt")
    with pytest.raises(RuntimeError):
        ws.listing()


def test_listing_is_sorted_and_recursive(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        for rel in ("z.txt", "a/y.txt", "a/b/x.txt", "m.txt"):
            ws.write(rel, rel)
        assert ws.listing() == ["a/b/x.txt", "a/y.txt", "m.txt", "z.txt"]
        assert ws.read("a/b/x.txt") == "a/b/x.txt"


def test_two_workspaces_do_not_share_a_directory(tmp_path):
    with Workspace(str(tmp_path)) as one, Workspace(str(tmp_path)) as two:
        assert one.path != two.path
        one.write("f.txt", "1")
        assert two.listing() == []


def test_collision_retries_until_a_free_name(tmp_path, monkeypatch):
    import secrets

    taken = "ws-00000000"
    os.mkdir(tmp_path / taken)
    values = iter(["00000000", "00000000", "0000abcd"])
    monkeypatch.setattr(secrets, "token_hex", lambda n: next(values))
    with Workspace(str(tmp_path)) as ws:
        assert os.path.basename(ws.path) == "ws-0000abcd"


def test_unicode_round_trip(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        ws.write("u.txt", "héllo ✓")
        assert ws.read("u.txt") == "héllo ✓"


def test_symlink_escape_and_sibling_prefix_are_refused(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "f.txt").write_text("secret", encoding="utf-8")
    with Workspace(str(tmp_path)) as ws:
        os.symlink(str(outside), os.path.join(ws.path, "link"))
        os.symlink(str(outside / "f.txt"), os.path.join(ws.path, "lf"))
        sibling = ws.path + "x"
        os.mkdir(sibling)
        for rel in ("link/f.txt", "link/new.txt", "lf", "../" + os.path.basename(sibling) + "/f.txt"):
            with pytest.raises(ValueError):
                ws.read(rel)
            with pytest.raises(ValueError):
                ws.write(rel, "x")
        assert (outside / "f.txt").read_text(encoding="utf-8") == "secret"
        assert os.listdir(sibling) == []
    assert sorted(os.listdir(outside)) == ["f.txt"]
```

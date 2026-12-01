# task401: File Deduplicator by Content Hash

## Description

Implement find_duplicates(root: str, min_size: int = 1) -> list[list[str]] and dedupe(root: str, action: str = 'report', min_size: int = 1) -> int. find_duplicates walks root recursively with os.walk without following symbolic links, skips symbolic links to files, and considers regular files whose size is at least min_size bytes. Files are grouped in three stages, each only within a group from the previous stage: by size; then by the sha256 of the first 4096 bytes; then by the sha256 of the whole content. Groups with two or more files are returned as lists of paths relative to root with '/' separators, each group sorted, and the groups sorted by their first path. Hidden directories and files are included. A nonexistent root raises FileNotFoundError; min_size must be an int >= 0 (bool excluded, ValueError). dedupe with action 'report' returns the number of bytes that would be reclaimed (the sum of the sizes of every duplicate beyond the first in each group) and changes nothing; with action 'hardlink' it replaces every duplicate beyond the first file of each group by a hard link to that first file (os.link after removing the duplicate) and returns the bytes reclaimed; any other action raises ValueError. Example: files a.txt and sub/b.txt both holding 'same' and c.txt holding 'other' give find_duplicates(root) == [['a.txt', 'sub/b.txt']] and dedupe(root) == 4.

## Reference solution (src/solution.py)

```python
import hashlib
import os
from collections import defaultdict


def _digest(path: str, limit=None) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        if limit is None:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        else:
            h.update(fh.read(limit))
    return h.hexdigest()


def _files(root: str, min_size: int) -> list:
    found = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            size = os.path.getsize(full)
            if size >= min_size:
                found.append((os.path.relpath(full, root).replace(os.sep, "/"), full, size))
    return found


def _group(items: list, key) -> list:
    buckets = defaultdict(list)
    for item in items:
        buckets[key(item)].append(item)
    return [group for group in buckets.values() if len(group) > 1]


def find_duplicates(root: str, min_size: int = 1) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
        raise ValueError("min_size must be a non-negative int")
    groups = []
    for by_size in _group(_files(root, min_size), lambda item: item[2]):
        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
            for by_full in _group(by_head, lambda item: _digest(item[1])):
                groups.append(sorted(item[0] for item in by_full))
    return sorted(groups, key=lambda g: g[0])


def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
    if action not in ("report", "hardlink"):
        raise ValueError(f"unknown action {action!r}")
    reclaimed = 0
    for group in find_duplicates(root, min_size):
        keep = os.path.join(root, *group[0].split("/"))
        for rel in group[1:]:
            path = os.path.join(root, *rel.split("/"))
            reclaimed += os.path.getsize(path)
            if action == "hardlink":
                os.remove(path)
                os.link(keep, path)
    return reclaimed
```

## Full test suite (tests/test_solution.py)

```python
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
```

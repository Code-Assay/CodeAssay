# task269: Directory Tree Renderer

## Description

render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str returns a text drawing of the directory at root in the style of the tree command, with lines joined by '\n' and no trailing newline. The first line is os.path.basename(os.path.normpath(root)). Under each directory the entries are listed directories first and then files, each group sorted by name.lower() with ties broken by the exact name. A symbolic link is never followed; it is grouped with the files and shown as its name, a space, '->', a space, and os.readlink of it, with no suffix. A directory is shown as its name followed by '/'. An entry whose name starts with '.' is omitted unless show_hidden is True. Every entry line is the ancestor prefix, then the branch, then the label. The branch is '├── ' (U+251C, U+2500, U+2500, space) for an entry that is not the last of its directory and '└── ' (U+2514, U+2500, U+2500, space) for the last one. The ancestor prefix has one four-character block per ancestor directory below the root, in order from the root down: '│   ' (U+2502 and three spaces) when that ancestor was not the last entry of its own directory, and four spaces when it was. max_depth None means unlimited; 0 shows only the root line; d shows entries at most d levels below the root, so 1 shows the root's direct children only; a negative value raises ValueError. A root that does not exist raises FileNotFoundError. count_entries(root: str, max_depth: int | None = None, show_hidden: bool = False) -> tuple[int, int] returns (directories, files) counted over exactly the entries render_tree would show, with symbolic links counted as files. Example: for a directory proj that holds README.md, src/main.py, an empty directory docs, and .git/config, render_tree(proj) returns 'proj\n├── docs/\n├── src/\n│   └── main.py\n└── README.md' and count_entries(proj) returns (2, 2).

## Reference solution (src/solution.py)

```python
import os

_TEE = "├── "
_END = "└── "
_BAR = "│   "
_GAP = "    "


def _children(path: str, show_hidden: bool) -> list:
    dirs, files = [], []
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.name.startswith(".") and not show_hidden:
                continue
            (dirs if entry.is_dir(follow_symlinks=False) else files).append(entry)
    key = lambda e: (e.name.lower(), e.name)
    return sorted(dirs, key=key) + sorted(files, key=key)


def _label(entry) -> str:
    if entry.is_symlink():
        return f"{entry.name} -> {os.readlink(entry.path)}"
    if entry.is_dir(follow_symlinks=False):
        return entry.name + "/"
    return entry.name


def _walk(path, depth, max_depth, show_hidden, prefix, lines, counts):
    if max_depth is not None and depth >= max_depth:
        return
    entries = _children(path, show_hidden)
    for index, entry in enumerate(entries):
        last = index == len(entries) - 1
        is_dir = entry.is_dir(follow_symlinks=False)
        counts[0 if is_dir else 1] += 1
        lines.append(prefix + (_END if last else _TEE) + _label(entry))
        if is_dir:
            _walk(entry.path, depth + 1, max_depth, show_hidden,
                  prefix + (_GAP if last else _BAR), lines, counts)


def _check(root, max_depth):
    if max_depth is not None and max_depth < 0:
        raise ValueError("max_depth must not be negative")
    if not os.path.exists(root):
        raise FileNotFoundError(root)


def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
    _check(root, max_depth)
    lines = [os.path.basename(os.path.normpath(root))]
    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
    return "\n".join(lines)


def count_entries(root: str, max_depth: int | None = None, show_hidden: bool = False) -> tuple[int, int]:
    _check(root, max_depth)
    counts = [0, 0]
    _walk(root, 0, max_depth, show_hidden, "", [], counts)
    return counts[0], counts[1]
```

## Full test suite (tests/test_solution.py)

```python
import os

import pytest

from src.solution import count_entries, render_tree


def make(root, *rels):
    for rel in rels:
        p = root / rel
        if rel.endswith("/"):
            p.mkdir(parents=True, exist_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x")


def test_example_from_description(tmp_path):
    proj = tmp_path / "proj"
    make(proj, "README.md", "src/main.py", "docs/", ".git/config")
    assert render_tree(str(proj)) == "proj\n├── docs/\n├── src/\n│   └── main.py\n└── README.md"
    assert count_entries(str(proj)) == (2, 2)


def test_flat_directory_sorted_case_insensitively(tmp_path):
    d = tmp_path / "flat"
    make(d, "b.txt", "A.txt", "c.txt")
    assert render_tree(str(d)) == "flat\n├── A.txt\n├── b.txt\n└── c.txt"
    assert count_entries(str(d)) == (0, 3)


def test_empty_directory_is_only_root_line(tmp_path):
    d = tmp_path / "empty"
    d.mkdir()
    assert render_tree(str(d)) == "empty"
    assert count_entries(str(d)) == (0, 0)


def test_negative_max_depth_raises(tmp_path):
    with pytest.raises(ValueError):
        render_tree(str(tmp_path), max_depth=-1)


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        render_tree(str(tmp_path / "nope"))
    with pytest.raises(FileNotFoundError):
        count_entries(str(tmp_path / "nope"))


def test_max_depth_zero_and_one(tmp_path):
    d = tmp_path / "r"
    make(d, "a/b/c.txt", "f.txt")
    assert render_tree(str(d), max_depth=0) == "r"
    assert count_entries(str(d), max_depth=0) == (0, 0)
    assert render_tree(str(d), max_depth=1) == "r\n├── a/\n└── f.txt"
    assert count_entries(str(d), max_depth=1) == (1, 1)


def test_continuation_bars_for_nested_directories(tmp_path):
    d = tmp_path / "top"
    make(d, "a/x/1.txt", "a/y.txt", "b/z.txt", "end.txt")
    expected = "\n".join([
        "top",
        "├── a/",
        "│   ├── x/",
        "│   │   └── 1.txt",
        "│   └── y.txt",
        "├── b/",
        "│   └── z.txt",
        "└── end.txt",
    ])
    assert render_tree(str(d)) == expected
    assert count_entries(str(d)) == (3, 4)


def test_hidden_entries_omitted_unless_requested(tmp_path):
    d = tmp_path / "h"
    make(d, ".hidden/secret.txt", ".env", "a.txt")
    assert render_tree(str(d)) == "h\n└── a.txt"
    assert count_entries(str(d)) == (0, 1)
    assert render_tree(str(d), show_hidden=True) == "h\n├── .hidden/\n│   └── secret.txt\n├── .env\n└── a.txt"
    assert count_entries(str(d), show_hidden=True) == (1, 3)


def test_symlink_shown_with_arrow_and_not_followed(tmp_path):
    target = tmp_path / "target"
    make(target, "inner.txt")
    d = tmp_path / "s"
    make(d, "z.txt")
    os.symlink(str(target), str(d / "link"))
    assert render_tree(str(d)) == f"s\n├── link -> {target}\n└── z.txt"
    assert count_entries(str(d)) == (0, 2)


def test_count_entries_nested(tmp_path):
    d = tmp_path / "n"
    make(d, "a/b/c/d.txt", "a/b/e.txt", "a/f.txt", "g/", "h.txt")
    assert count_entries(str(d)) == (4, 4)
    assert count_entries(str(d), max_depth=2) == (3, 2)


def test_max_depth_boundary_two_versus_three(tmp_path):
    d = tmp_path / "m"
    make(d, "a/b/c.txt")
    assert render_tree(str(d), max_depth=2) == "m\n└── a/\n    └── b/"
    assert render_tree(str(d), max_depth=3) == "m\n└── a/\n    └── b/\n        └── c.txt"
    assert render_tree(str(d), max_depth=None) == render_tree(str(d), max_depth=3)


def test_directories_before_files_and_count_rejects_negative_depth(tmp_path):
    d = tmp_path / "o"
    make(d, "zdir/", "afile.txt", "Bdir/", "cfile.txt")
    assert render_tree(str(d)) == "o\n├── Bdir/\n├── zdir/\n├── afile.txt\n└── cfile.txt"
    with pytest.raises(ValueError):
        count_entries(str(d), max_depth=-2)


def test_symlinked_directory_is_shown_as_link_and_not_followed(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "inner.txt").write_text("x")
    os.symlink(real, tmp_path / "alias")
    out = render_tree(str(tmp_path))
    assert "alias -> " in out
    assert out.count("inner.txt") == 1
    assert "alias/" not in out
```

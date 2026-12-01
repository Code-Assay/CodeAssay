# task266: Recursive Glob with Ignore Rules

## Description

find_files(root: str, patterns: list[str], ignore: list[str]) -> list[str] walks the directory tree at root and returns the sorted list of relative paths, using '/' as the separator on every platform, of every regular file whose relative path matches at least one pattern and is not excluded by an ignore rule. Patterns use fnmatch.fnmatchcase against the whole relative path, so '*' also matches '/' characters and 'src/*.py' matches 'src/t/d.py'. A pattern that starts with '**/' matches when the rest of the pattern matches the whole relative path or any suffix of it that starts right after a '/', so '**/t/*.txt' matches 'src/t/c.txt' and 't/*.txt' does not. Ignore rules are applied to files and directories while walking, and a directory that matches a rule is pruned, so nothing under it is returned. A rule that ends with '/' applies only to directories and the trailing '/' is removed before matching. A rule that starts with '/' is anchored: the leading '/' is removed and the rest is matched with fnmatchcase against the whole relative path. A rule that contains '/' elsewhere is also matched against the whole relative path. A rule without any '/' is matched against the basename only, at any depth. Symbolic links are neither followed nor listed. A file that matches several patterns appears once. A root that does not exist raises FileNotFoundError; an empty patterns list raises ValueError. Example: with the files a.py, build/x.py, src/b.py and src/t/c.txt under root, find_files(root, ['**/*.py'], ['build/']) returns ['a.py', 'src/b.py'].

## Reference solution (src/solution.py)

```python
import fnmatch
import os


def _match(pattern: str, rel: str) -> bool:
    if pattern.startswith("**/"):
        rest = pattern[3:]
        parts = rel.split("/")
        return any(fnmatch.fnmatchcase("/".join(parts[i:]), rest) for i in range(len(parts)))
    return fnmatch.fnmatchcase(rel, pattern)


def _ignored(rules: list[str], rel: str, name: str, is_dir: bool) -> bool:
    for rule in rules:
        if rule.endswith("/"):
            if not is_dir:
                continue
            rule = rule[:-1]
        if rule.startswith("/"):
            if fnmatch.fnmatchcase(rel, rule[1:]):
                return True
        elif "/" in rule:
            if fnmatch.fnmatchcase(rel, rule):
                return True
        elif fnmatch.fnmatchcase(name, rule):
            return True
    return False


def find_files(root: str, patterns: list[str], ignore: list[str]) -> list[str]:
    if not os.path.exists(root):
        raise FileNotFoundError(root)
    if not patterns:
        raise ValueError("patterns must not be empty")
    found = []
    stack = [""]
    while stack:
        rel_dir = stack.pop()
        with os.scandir(os.path.join(root, rel_dir) if rel_dir else root) as entries:
            for entry in entries:
                if entry.is_symlink():
                    continue
                rel = f"{rel_dir}/{entry.name}" if rel_dir else entry.name
                if entry.is_dir(follow_symlinks=False):
                    if not _ignored(ignore, rel, entry.name, True):
                        stack.append(rel)
                elif entry.is_file(follow_symlinks=False):
                    if _ignored(ignore, rel, entry.name, False):
                        continue
                    if any(_match(p, rel) for p in patterns):
                        found.append(rel)
    return sorted(found)
```

## Full test suite (tests/test_solution.py)

```python
import os

import pytest

from src.solution import find_files


def make(root, *rels):
    for rel in rels:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")


def test_example_from_description(tmp_path):
    make(tmp_path, "a.py", "build/x.py", "src/b.py", "src/t/c.txt")
    assert find_files(str(tmp_path), ["**/*.py"], ["build/"]) == ["a.py", "src/b.py"]


def test_plain_pattern_star_crosses_separators(tmp_path):
    make(tmp_path, "r.txt", "src/b.txt", "src/t/c.txt", "src/d.py")
    assert find_files(str(tmp_path), ["*.txt"], []) == ["r.txt", "src/b.txt", "src/t/c.txt"]
    assert find_files(str(tmp_path), ["src/*.txt"], []) == ["src/b.txt", "src/t/c.txt"]


def test_double_star_prefix_matches_any_depth_suffix(tmp_path):
    make(tmp_path, "t/z.txt", "src/t/c.txt", "src/u/c.txt", "src/tt/c.txt")
    assert find_files(str(tmp_path), ["**/t/*.txt"], []) == ["src/t/c.txt", "t/z.txt"]
    assert find_files(str(tmp_path), ["t/*.txt"], []) == ["t/z.txt"]


def test_empty_directory_gives_empty_list(tmp_path):
    assert find_files(str(tmp_path), ["*"], []) == []
    (tmp_path / "sub").mkdir()
    assert find_files(str(tmp_path), ["**/*"], []) == []


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        find_files(str(tmp_path / "nope"), ["*"], [])


def test_empty_patterns_raises(tmp_path):
    make(tmp_path, "a.py")
    with pytest.raises(ValueError):
        find_files(str(tmp_path), [], [])


def test_directory_rule_prunes_at_any_depth_and_basename_rule(tmp_path):
    make(tmp_path, "a.py", "build/x.py", "src/build/y.py", "src/build/deep/z.py", "src/k.pyc", "src/m.py")
    result = find_files(str(tmp_path), ["**/*"], ["build/", "*.pyc"])
    assert result == ["a.py", "src/m.py"]


def test_anchored_rule_applies_only_at_root(tmp_path):
    make(tmp_path, "build/x.py", "src/build/y.py", "notes.md", "src/notes.md")
    assert find_files(str(tmp_path), ["**/*"], ["/build"]) == ["notes.md", "src/build/y.py", "src/notes.md"]
    assert find_files(str(tmp_path), ["**/*"], ["/notes.md"]) == ["build/x.py", "src/build/y.py", "src/notes.md"]


def test_symlinks_are_skipped_and_not_followed(tmp_path):
    outside = tmp_path / "outside"
    make(outside, "o.py")
    root = tmp_path / "root"
    make(root, "a.py")
    os.symlink(str(outside), str(root / "link_dir"))
    os.symlink(str(outside / "o.py"), str(root / "link.py"))
    assert find_files(str(root), ["**/*.py"], []) == ["a.py"]


def test_multiple_patterns_no_duplicates_and_sorted(tmp_path):
    make(tmp_path, "z.py", "b/a.py", "a.txt", "m.py")
    assert find_files(str(tmp_path), ["*.py", "**/*.py", "a.*"], []) == ["a.txt", "b/a.py", "m.py", "z.py"]


def test_rule_with_inner_slash_matches_relative_path(tmp_path):
    make(tmp_path, "src/gen/a.py", "src/gen/b.txt", "other/gen/c.py", "src/h.py")
    assert find_files(str(tmp_path), ["**/*"], ["src/gen/*.py"]) == ["other/gen/c.py", "src/gen/b.txt", "src/h.py"]
    assert find_files(str(tmp_path), ["**/*"], ["src/gen"]) == ["other/gen/c.py", "src/h.py"]


def test_anchored_directory_rule_prunes_only_root_directory(tmp_path):
    make(tmp_path, "build/x.py", "src/build/y.py", "build.py")
    assert find_files(str(tmp_path), ["**/*"], ["/build/"]) == ["build.py", "src/build/y.py"]
    assert find_files(str(tmp_path), ["**/*"], ["/build"]) == ["build.py", "src/build/y.py"]


def test_directory_only_ignore_rule_does_not_hide_a_file_with_that_name(tmp_path):
    (tmp_path / "build").write_text("x")
    (tmp_path / "keep.py").write_text("x")
    assert find_files(str(tmp_path), ["*"], ["build/"]) == ["build", "keep.py"]
```

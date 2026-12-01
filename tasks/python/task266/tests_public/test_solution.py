import os

import pytest

from src.solution import find_files


def make(root, *rels):
    for rel in rels:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")


def test_plain_pattern_star_crosses_separators(tmp_path):
    make(tmp_path, "r.txt", "src/b.txt", "src/t/c.txt", "src/d.py")
    assert find_files(str(tmp_path), ["*.txt"], []) == ["r.txt", "src/b.txt", "src/t/c.txt"]
    assert find_files(str(tmp_path), ["src/*.txt"], []) == ["src/b.txt", "src/t/c.txt"]


def test_empty_directory_gives_empty_list(tmp_path):
    assert find_files(str(tmp_path), ["*"], []) == []
    (tmp_path / "sub").mkdir()
    assert find_files(str(tmp_path), ["**/*"], []) == []


def test_empty_patterns_raises(tmp_path):
    make(tmp_path, "a.py")
    with pytest.raises(ValueError):
        find_files(str(tmp_path), [], [])


def test_anchored_rule_applies_only_at_root(tmp_path):
    make(tmp_path, "build/x.py", "src/build/y.py", "notes.md", "src/notes.md")
    assert find_files(str(tmp_path), ["**/*"], ["/build"]) == ["notes.md", "src/build/y.py", "src/notes.md"]
    assert find_files(str(tmp_path), ["**/*"], ["/notes.md"]) == ["build/x.py", "src/build/y.py", "src/notes.md"]


def test_multiple_patterns_no_duplicates_and_sorted(tmp_path):
    make(tmp_path, "z.py", "b/a.py", "a.txt", "m.py")
    assert find_files(str(tmp_path), ["*.py", "**/*.py", "a.*"], []) == ["a.txt", "b/a.py", "m.py", "z.py"]


def test_anchored_directory_rule_prunes_only_root_directory(tmp_path):
    make(tmp_path, "build/x.py", "src/build/y.py", "build.py")
    assert find_files(str(tmp_path), ["**/*"], ["/build/"]) == ["build.py", "src/build/y.py"]
    assert find_files(str(tmp_path), ["**/*"], ["/build"]) == ["build.py", "src/build/y.py"]

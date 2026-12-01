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

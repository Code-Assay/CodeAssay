import pytest

from src.solution import find_files


def make(root, *rels):
    for rel in rels:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")


def test_rule05_file_is_returned_when_one_of_the_patterns_matches(tmp_path):
    """Rule 5: whose relative path matches at least one pattern"""
    make(tmp_path, "notes.md", "data.json", "readme.rst", "lib/util.py", "lib/conf.ini")
    assert find_files(str(tmp_path), ["*.md", "*.json"], []) == ["data.json", "notes.md"]
    assert find_files(str(tmp_path), ["lib/*.py", "readme.*", "nothing.*"], []) == ["lib/util.py", "readme.rst"]


def test_rule06_star_in_a_pattern_matches_across_directories(tmp_path):
    """Rule 6: Patterns use fnmatch.fnmatchcase against the whole relative path, so '*' also matches '/' characters and 'src/*.py' matches 'src/t/d.py'"""
    make(tmp_path, "src/t/d.py", "src/e.py", "lib/f.py", "g.py", "lib/u/v/h.md")
    assert find_files(str(tmp_path), ["src/*.py"], []) == ["src/e.py", "src/t/d.py"]
    assert find_files(str(tmp_path), ["*.md"], []) == ["lib/u/v/h.md"]


def test_rule14_rule_with_leading_slash_excludes_the_entry_at_the_root(tmp_path):
    """Rule 14: A rule that starts with '/' is anchored: the leading '/' is removed"""
    make(tmp_path, "dist/app.js", "lib/core.js", "todo.txt", "main.js")
    assert find_files(str(tmp_path), ["**/*"], ["/dist"]) == ["lib/core.js", "main.js", "todo.txt"]
    assert find_files(str(tmp_path), ["**/*"], ["/todo.txt"]) == ["dist/app.js", "lib/core.js", "main.js"]


def test_rule15_rule_with_leading_slash_is_matched_against_the_whole_path(tmp_path):
    """Rule 15: and the rest is matched with fnmatchcase against the whole relative path"""
    make(tmp_path, "dist/app.js", "pkg/dist/lib.js", "todo.txt", "pkg/todo.txt")
    assert "pkg/dist/lib.js" in find_files(str(tmp_path), ["**/*"], ["/dist"])
    assert "pkg/todo.txt" in find_files(str(tmp_path), ["**/*"], ["/todo.txt"])
    assert "pkg/dist/lib.js" not in find_files(str(tmp_path), ["**/*"], ["/pkg/dist"])


def test_rule20_file_matched_by_several_patterns_is_listed_once(tmp_path):
    """Rule 20: A file that matches several patterns appears once"""
    make(tmp_path, "docs/guide.md", "notes.md", "setup.cfg")
    patterns = ["docs/*.md", "**/guide.*", "notes.*", "docs/guide.md"]
    assert find_files(str(tmp_path), patterns, []) == ["docs/guide.md", "notes.md"]
    assert find_files(str(tmp_path), ["setup.cfg", "setup.*", "**/*.cfg"], []) == ["setup.cfg"]


def test_rule22_empty_patterns_list_raises_value_error(tmp_path):
    """Rule 22: an empty patterns list raises ValueError"""
    make(tmp_path, "pkg/mod.py", "pkg/data.bin")
    with pytest.raises(ValueError):
        find_files(str(tmp_path), [], ["*.bin"])
    with pytest.raises(ValueError):
        find_files(str(tmp_path / "pkg"), [], [])

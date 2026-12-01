import pytest

from src.solution import expand_braces, glob_expand


def test_worked_examples(tmp_path):
    assert expand_braces("img_{1..3}.{png,jpg}") == [
        "img_1.png", "img_1.jpg", "img_2.png", "img_2.jpg", "img_3.png", "img_3.jpg"]
    for rel in ("src/a.py", "src/b.txt", "docs/c.md"):
        p = tmp_path / rel
        p.parent.mkdir(exist_ok=True)
        p.write_text("x")
    assert glob_expand(str(tmp_path), "{src,docs}/*.{py,md}") == ["docs/c.md", "src/a.py"]


def test_no_braces_and_literal_group():
    assert expand_braces("plain.txt") == ["plain.txt"]
    assert expand_braces("{abc}") == ["{abc}"]
    assert expand_braces("") == [""]


def test_nested_groups():
    assert expand_braces("x{1,{2,3}}") == ["x1", "x2", "x3"]
    assert expand_braces("{a,b{c,d}}e") == ["ae", "bce", "bde"]


def test_multiple_groups_combine_left_to_right():
    assert expand_braces("{a,b}{1,2}") == ["a1", "a2", "b1", "b2"]
    assert expand_braces("{a,b}-{1,2}-{x,y}")[:3] == ["a-1-x", "a-1-y", "a-2-x"]
    assert len(expand_braces("{a,b}-{1,2}-{x,y}")) == 8


def test_numeric_ranges_including_descending_and_negative():
    assert expand_braces("{3..1}") == ["3", "2", "1"]
    assert expand_braces("{-1..1}") == ["-1", "0", "1"]
    assert expand_braces("{5..5}") == ["5"]
    assert expand_braces("{1..2}{a,b}") == ["1a", "1b", "2a", "2b"]


def test_empty_alternative_and_duplicates_kept():
    assert expand_braces("a{,b}") == ["a", "ab"]
    assert expand_braces("{x,x}") == ["x", "x"]


def test_unbalanced_and_wrong_type():
    for bad in ("a{b", "a}b", "{a,{b}", "{{a}"):
        with pytest.raises(ValueError):
            expand_braces(bad)
    with pytest.raises(TypeError):
        expand_braces(["a"])


def test_range_like_text_that_is_not_a_range():
    assert expand_braces("{a..b}") == ["{a..b}"]
    assert expand_braces("{1..2..3}") == ["{1..2..3}"]
    assert expand_braces("{abc}{1,2}") == ["{abc}1", "{abc}2"]


def test_glob_matches_directories_and_is_case_sensitive(tmp_path):
    (tmp_path / "Dir").mkdir()
    (tmp_path / "Dir" / "F.TXT").write_text("x")
    (tmp_path / "dir2").mkdir()
    assert glob_expand(str(tmp_path), "[Dd]ir*") == ["Dir", "Dir/F.TXT", "dir2"]
    assert glob_expand(str(tmp_path), "[Dd]ir[0-9]") == ["dir2"]
    assert glob_expand(str(tmp_path), "*/f.txt") == []
    assert glob_expand(str(tmp_path), "*/F.TXT") == ["Dir/F.TXT"]


def test_glob_distinct_results_and_missing_root(tmp_path):
    (tmp_path / "a.py").write_text("x")
    assert glob_expand(str(tmp_path), "{*.py,a.*}") == ["a.py"]
    assert glob_expand(str(tmp_path), "nothing") == []
    with pytest.raises(FileNotFoundError):
        glob_expand(str(tmp_path / "missing"), "*")


def test_glob_with_nested_directories(tmp_path):
    for rel in ("a/b/c.txt", "a/d.txt", "e.txt"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")
    assert glob_expand(str(tmp_path), "a/{b/c,d}.txt") == ["a/b/c.txt", "a/d.txt"]
    assert glob_expand(str(tmp_path), "*.txt") == ["a/b/c.txt", "a/d.txt", "e.txt"]
    assert glob_expand(str(tmp_path), "?.txt") == ["e.txt"]


def test_alternatives_after_a_nested_group_are_still_split():
    assert expand_braces("{a,{b,c},d}") == ["a", "b", "c", "d"]
    assert expand_braces("{a,{b,{c,d}},e}") == ["a", "b", "c", "d", "e"]


def test_literal_group_still_expands_nested_groups():
    assert expand_braces("{x{a,b}}") == ["{xa}", "{xb}"]
    assert expand_braces("{{a,b}}") == ["{a}", "{b}"]
    assert expand_braces("{x{1..2}}y") == ["{x1}y", "{x2}y"]


def test_range_grammar_is_ascii_digits_with_optional_minus():
    assert expand_braces("{01..03}") == ["1", "2", "3"]
    assert expand_braces("{-02..0}") == ["-2", "-1", "0"]
    assert expand_braces("{+1..3}") == ["{+1..3}"]
    assert expand_braces("{\u0661..\u0663}") == ["{\u0661..\u0663}"]

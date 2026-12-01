# task406: Path Glob Expander with Braces

## Description

Implement expand_braces(pattern: str) -> list[str] and glob_expand(root: str, pattern: str) -> list[str]. expand_braces expands shell style brace groups: '{a,b}' produces one result per alternative, groups may nest ('x{1,{2,3}}' gives ['x1', 'x2', 'x3']), several groups combine left to right ('{a,b}{1,2}' gives ['a1', 'a2', 'b1', 'b2']), and a numeric range '{m..n}' with integer m and n expands to every integer from m to n inclusive, counting down when m > n. A group with no comma and no range (like '{abc}') is kept literally, while any group nested inside it still expands, so expand_braces('{x{a,b}}') == ['{xa}', '{xb}']. In a range, m and n are an optional minus sign followed by ASCII digits; leading zeros are not preserved, so '{01..03}' gives ['1', '2', '3'], and a body like '{+1..3}' is not a range and is kept literally. An empty alternative is allowed ('a{,b}' gives ['a', 'ab']). Unbalanced braces raise ValueError. A non-str pattern raises TypeError. Results keep their generation order and duplicates. glob_expand returns the sorted list of distinct relative paths (with '/' separators) of files and directories under root, found with os.walk, whose whole relative path matches any expanded pattern with fnmatch.fnmatchcase (so '*' also matches '/'); a missing root raises FileNotFoundError. Example: expand_braces('img_{1..3}.{png,jpg}') == ['img_1.png', 'img_1.jpg', 'img_2.png', 'img_2.jpg', 'img_3.png', 'img_3.jpg'] and, with files src/a.py, src/b.txt and docs/c.md, glob_expand(root, '{src,docs}/*.{py,md}') == ['docs/c.md', 'src/a.py'].

## Reference solution (src/solution.py)

```python
import fnmatch
import os
import re

_RANGE = re.compile(r"(-?[0-9]+)\.\.(-?[0-9]+)")


def _find_group(pattern: str):
    """Return (start, end) of the first top-level brace group, or None."""
    depth = 0
    start = None
    for i, ch in enumerate(pattern):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth == 0:
                raise ValueError("unbalanced braces")
            depth -= 1
            if depth == 0:
                return start, i
    if depth != 0:
        raise ValueError("unbalanced braces")
    return None


def _split_alternatives(body: str) -> list:
    parts = []
    depth = 0
    current = []
    for ch in body:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return parts


def expand_braces(pattern: str) -> list:
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a str")
    group = _find_group(pattern)
    if group is None:
        return [pattern]
    start, end = group
    prefix, body, suffix = pattern[:start], pattern[start + 1:end], pattern[end + 1:]
    match = _RANGE.fullmatch(body)
    if match:
        lo, hi = int(match.group(1)), int(match.group(2))
        step = 1 if lo <= hi else -1
        alternatives = [str(n) for n in range(lo, hi + step, step)]
    else:
        alternatives = _split_alternatives(body)
        if len(alternatives) == 1:
            # no comma and no range: the braces are literal text, but groups
            # nested inside the body and groups in the suffix still expand
            tails = expand_braces(suffix)
            return [prefix + "{" + inner + "}" + tail for inner in expand_braces(body) for tail in tails]
    results = []
    tails = expand_braces(suffix)
    for alt in alternatives:
        for expanded in expand_braces(alt):
            results.extend(prefix + expanded + tail for tail in tails)
    return results


def glob_expand(root: str, pattern: str) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    patterns = expand_braces(pattern)
    found = set()
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            if any(fnmatch.fnmatchcase(rel, p) for p in patterns):
                found.add(rel)
    return sorted(found)
```

## Full test suite (tests/test_solution.py)

```python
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
```

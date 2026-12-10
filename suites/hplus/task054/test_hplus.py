import os

from src.solution import find_by_ext


def test_rule02_directory_with_the_extension_is_not_returned(tmp_path):
    """Rule 2: all regular files"""
    (tmp_path / "main.py").write_text("")
    folder = tmp_path / "plugins.py"
    folder.mkdir()
    (folder / "inner.py").write_text("")
    (folder / "empty.py").mkdir()
    result = find_by_ext(str(tmp_path), ".py")
    assert sorted(os.path.basename(p) for p in result) == ["inner.py", "main.py"]


def test_rule04_extension_without_a_leading_dot(tmp_path):
    '''Rule 4: The extension may be supplied with or without a leading dot: both ".py" and "py" match files ending in ".py"'''
    (tmp_path / "setup.cfg").write_text("")
    (tmp_path / "readme.md").write_text("")
    conf = tmp_path / "conf"
    conf.mkdir()
    (conf / "tox.cfg").write_text("")
    without_dot = find_by_ext(str(tmp_path), "cfg")
    assert sorted(os.path.basename(p) for p in without_dot) == ["setup.cfg", "tox.cfg"]
    assert without_dot == find_by_ext(str(tmp_path), ".cfg")


def test_rule05_extension_before_the_final_suffix_does_not_match(tmp_path):
    """Rule 5: Matching is on the final suffix only"""
    (tmp_path / "report.py").write_text("")
    (tmp_path / "report.py.bak").write_text("")
    (tmp_path / "data.py.txt").write_text("")
    result = find_by_ext(str(tmp_path), ".py")
    assert [os.path.basename(p) for p in result] == ["report.py"]
    result = find_by_ext(str(tmp_path), ".bak")
    assert [os.path.basename(p) for p in result] == ["report.py.bak"]


def test_rule06_relative_root_gives_absolute_paths(tmp_path, monkeypatch):
    """Rule 6: Every returned path is absolute"""
    deep = tmp_path / "data" / "deep"
    deep.mkdir(parents=True)
    (deep / "table.csv").write_text("")
    (tmp_path / "data" / "top.csv").write_text("")
    monkeypatch.chdir(tmp_path)
    for root in ("data", "."):
        result = find_by_ext(root, ".csv")
        assert len(result) == 2
        assert all(os.path.isabs(p) for p in result)


def test_rule07_parent_parts_of_the_root_are_resolved(tmp_path):
    """Rule 7: (resolved)"""
    (tmp_path / "one").mkdir()
    two = tmp_path / "two"
    two.mkdir()
    (two / "x.cfg").write_text("")
    root = str(tmp_path / "one" / ".." / "two")
    assert find_by_ext(root, ".cfg") == [str((two / "x.cfg").resolve())]


def test_rule09_order_is_the_order_of_the_path_strings(tmp_path):
    """Rule 9: string order"""
    first = tmp_path / "first"
    (first / "a").mkdir(parents=True)
    (first / "a" / "b.py").write_text("")
    (first / "a.py").write_text("")
    paths = [str((first / "a.py").resolve()), str((first / "a" / "b.py").resolve())]
    assert find_by_ext(str(first), ".py") == sorted(paths)
    second = tmp_path / "second"
    second.mkdir()
    (second / "alpha.py").write_text("")
    (second / "Zeta.py").write_text("")
    paths = [str((second / "alpha.py").resolve()), str((second / "Zeta.py").resolve())]
    assert find_by_ext(str(second), ".py") == sorted(paths)


def test_rule10_no_match_gives_an_empty_list(tmp_path):
    """Rule 10: If no files match, return an empty list"""
    assert find_by_ext(str(tmp_path), ".md") == []
    old = tmp_path / "docs" / "old"
    old.mkdir(parents=True)
    (old / "readme.rst").write_text("")
    (tmp_path / "notes.txt").write_text("")
    assert find_by_ext(str(tmp_path), ".md") == []

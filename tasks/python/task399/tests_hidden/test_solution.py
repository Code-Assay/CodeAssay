import pytest

from src.solution import merge_files, three_way_merge


def test_worked_examples():
    assert three_way_merge(["a", "b", "c"], ["a", "B", "c"], ["a", "b", "C"]) == (["a", "B", "C"], False)
    assert three_way_merge(["x"], ["y"], ["z"]) == (["<<<<<<< ours", "y", "=======", "z", ">>>>>>> theirs"], True)


def test_type_errors():
    with pytest.raises(TypeError):
        three_way_merge("abc", ["a"], ["a"])
    with pytest.raises(TypeError):
        three_way_merge(["a"], [1], ["a"])


def test_conflict_in_the_middle_keeps_context():
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "1", "c"], ["a", "2", "c"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "1", "=======", "2", ">>>>>>> theirs", "c"]


def test_delete_on_one_side_and_edit_on_other_conflicts():
    merged, conflict = three_way_merge(["a", "b"], ["a"], ["a", "B"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "=======", "B", ">>>>>>> theirs"]


def test_disjoint_edits_far_apart():
    base = ["1", "2", "3", "4", "5", "6"]
    ours = ["one", "2", "3", "4", "5", "6"]
    theirs = ["1", "2", "3", "4", "5", "six"]
    assert three_way_merge(base, ours, theirs) == (["one", "2", "3", "4", "5", "six"], False)


def test_merge_files_reports_conflict(tmp_path):
    for name, text in (("base", "a\n"), ("ours", "b\n"), ("theirs", "c\n")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    out = str(tmp_path / "out")
    assert merge_files(str(tmp_path / "base"), str(tmp_path / "ours"), str(tmp_path / "theirs"), out) is True
    assert open(out, encoding="utf-8").read().startswith("<<<<<<< ours\nb\n=======\nc\n>>>>>>> theirs")


def test_insertion_next_to_a_replacement_is_not_duplicated():
    merged, conflict = three_way_merge(["a", "b"], ["a", "B"], ["a", "x", "b"])
    assert conflict is False
    assert merged == ["a", "x", "B"]
    merged, conflict = three_way_merge(["a", "b"], ["a", "x", "b"], ["a", "x", "b"])
    assert (merged, conflict) == (["a", "x", "b"], False)

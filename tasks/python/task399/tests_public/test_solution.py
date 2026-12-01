import pytest

from src.solution import merge_files, three_way_merge


def test_no_changes_and_one_sided_changes():
    base = ["a", "b", "c"]
    assert three_way_merge(base, base, base) == (base, False)
    assert three_way_merge(base, ["a", "c"], base) == (["a", "c"], False)
    assert three_way_merge(base, base, ["a", "b", "c", "d"]) == (["a", "b", "c", "d"], False)


def test_identical_changes_on_both_sides_are_taken_once():
    assert three_way_merge(["a", "b"], ["a", "X"], ["a", "X"]) == (["a", "X"], False)
    assert three_way_merge(["a"], ["a", "n"], ["a", "n"]) == (["a", "n"], False)


def test_empty_inputs():
    assert three_way_merge([], [], []) == ([], False)
    assert three_way_merge([], ["n"], []) == (["n"], False)
    assert three_way_merge(["a"], [], []) == ([], False)


def test_merge_files_round_trip(tmp_path):
    paths = {}
    for name, lines in (("base", ["a", "b"]), ("ours", ["a", "b", "c"]), ("theirs", ["A", "b"])):
        p = tmp_path / name
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        paths[name] = str(p)
    out = str(tmp_path / "out")
    assert merge_files(paths["base"], paths["ours"], paths["theirs"], out) is False
    assert open(out, encoding="utf-8").read() == "A\nb\nc\n"


def test_both_append_different_lines_conflict():
    merged, conflict = three_way_merge(["a"], ["a", "x"], ["a", "y"])
    assert conflict is True
    assert merged[0] == "a" and "<<<<<<< ours" in merged and "x" in merged and "y" in merged


def test_one_side_region_spans_the_other_sides_boundary():
    # ours replaces b and c together; theirs edits c only
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "X"], ["a", "b", "C"])
    assert conflict is True
    assert merged == ["a", "X", "<<<<<<< ours", "=======", "C", ">>>>>>> theirs"]


def test_replacement_spanning_segments_is_emitted_on_the_first_segment_only():
    merged, conflict = three_way_merge(["a", "b", "c", "d"], ["a", "X", "d"], ["a", "b", "C", "d"])
    assert conflict is True
    assert merged == ["a", "X", "<<<<<<< ours", "=======", "C", ">>>>>>> theirs", "d"]
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "X", "Y"], ["a", "B", "c"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "X", "Y", "=======", "B", ">>>>>>> theirs"]

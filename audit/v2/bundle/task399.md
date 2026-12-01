# task399: Line-Based Three-Way Merge

## Description

Implement three_way_merge(base: list[str], ours: list[str], theirs: list[str]) -> tuple[list[str], bool] and merge_files(base_path: str, ours_path: str, theirs_path: str, out_path: str) -> bool. three_way_merge aligns ours and theirs against base with difflib.SequenceMatcher(None, base, side, autojunk=False).get_opcodes() for each side, and walks base from top to bottom: a region of base changed by neither side is copied; a region changed by only one side takes that side's replacement; a region changed by both sides with identical replacement text is taken once; any other region changed by both sides is a conflict and is emitted as the line '<<<<<<< ours', the ours replacement lines, '=======', the theirs replacement lines, and '>>>>>>> theirs'. To align the two sides, base is first split into the smallest set of segments such that every opcode boundary of both sides falls on a segment boundary, and each segment is then classified per side as unchanged or as changed with the replacement lines that side maps onto it. When one side's changed region covers several segments, its replacement lines are attached to the first of those segments and the later segments carry an empty replacement, so three_way_merge(['a', 'b', 'c'], ['a', 'X'], ['a', 'b', 'C']) gives ['a', 'X', '<<<<<<< ours', '=======', 'C', '>>>>>>> theirs'] with a conflict. The boolean result is True when at least one conflict was emitted. Inputs must be lists of str (TypeError otherwise). merge_files reads the three files as UTF-8, splits on newlines with splitlines(), writes the merged lines to out_path with one newline after each line, and returns the conflict flag. Example: three_way_merge(['a', 'b', 'c'], ['a', 'B', 'c'], ['a', 'b', 'C']) == (['a', 'B', 'C'], False) and three_way_merge(['x'], ['y'], ['z']) == (['<<<<<<< ours', 'y', '=======', 'z', '>>>>>>> theirs'], True).

## Reference solution (src/solution.py)

```python
import difflib


def _check(lines) -> None:
    if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
        raise TypeError("inputs must be lists of str")


def _changes(base: list, side: list) -> dict:
    """Map (base_start, base_end) of each changed region to the side's replacement lines."""
    matcher = difflib.SequenceMatcher(None, base, side, autojunk=False)
    return {(i1, i2): side[j1:j2] for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"}


def _segments(n: int, *change_maps) -> list:
    cuts = {0, n}
    for changes in change_maps:
        for i1, i2 in changes:
            cuts.update((i1, i2))
    points = sorted(cuts)
    return list(zip(points, points[1:]))


def _lookup(changes: dict, seg: tuple, base: list):
    """Return (changed, replacement) for a segment under one side's opcodes."""
    if seg[0] == seg[1]:
        # a zero-width segment stands for a pure insertion at that point
        return (True, changes[seg]) if seg in changes else (False, [])
    for (i1, i2), replacement in changes.items():
        if i1 < i2 and i1 <= seg[0] and seg[1] <= i2:
            # a changed region covering this segment: emit its replacement once,
            # on the first sub-segment, and nothing on the later ones
            return True, replacement if seg[0] == i1 else []
    return False, base[seg[0]:seg[1]]


def three_way_merge(base: list, ours: list, theirs: list) -> tuple:
    _check(base)
    _check(ours)
    _check(theirs)
    ours_changes = _changes(base, ours)
    theirs_changes = _changes(base, theirs)
    inserts = [key for key in list(ours_changes) + list(theirs_changes) if key[0] == key[1]]
    segments = _segments(len(base), ours_changes, theirs_changes)
    # pure insertions have zero width; represent them as zero-width segments
    for point in sorted({key[0] for key in inserts}):
        segments.append((point, point))
    segments.sort(key=lambda s: (s[0], s[1]))
    merged = []
    conflict = False
    for seg in segments:
        o_changed, o_lines = _lookup(ours_changes, seg, base)
        t_changed, t_lines = _lookup(theirs_changes, seg, base)
        if not o_changed and not t_changed:
            merged.extend(base[seg[0]:seg[1]])
        elif o_changed and not t_changed:
            merged.extend(o_lines)
        elif t_changed and not o_changed:
            merged.extend(t_lines)
        elif o_lines == t_lines:
            merged.extend(o_lines)
        else:
            conflict = True
            merged.extend(["<<<<<<< ours", *o_lines, "=======", *t_lines, ">>>>>>> theirs"])
    return merged, conflict


def merge_files(base_path: str, ours_path: str, theirs_path: str, out_path: str) -> bool:
    def read(path):
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read().splitlines()

    merged, conflict = three_way_merge(read(base_path), read(ours_path), read(theirs_path))
    with open(out_path, "w", encoding="utf-8") as fh:
        for line in merged:
            fh.write(line + "\n")
    return conflict
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import merge_files, three_way_merge


def test_worked_examples():
    assert three_way_merge(["a", "b", "c"], ["a", "B", "c"], ["a", "b", "C"]) == (["a", "B", "C"], False)
    assert three_way_merge(["x"], ["y"], ["z"]) == (["<<<<<<< ours", "y", "=======", "z", ">>>>>>> theirs"], True)


def test_no_changes_and_one_sided_changes():
    base = ["a", "b", "c"]
    assert three_way_merge(base, base, base) == (base, False)
    assert three_way_merge(base, ["a", "c"], base) == (["a", "c"], False)
    assert three_way_merge(base, base, ["a", "b", "c", "d"]) == (["a", "b", "c", "d"], False)


def test_type_errors():
    with pytest.raises(TypeError):
        three_way_merge("abc", ["a"], ["a"])
    with pytest.raises(TypeError):
        three_way_merge(["a"], [1], ["a"])


def test_identical_changes_on_both_sides_are_taken_once():
    assert three_way_merge(["a", "b"], ["a", "X"], ["a", "X"]) == (["a", "X"], False)
    assert three_way_merge(["a"], ["a", "n"], ["a", "n"]) == (["a", "n"], False)


def test_conflict_in_the_middle_keeps_context():
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "1", "c"], ["a", "2", "c"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "1", "=======", "2", ">>>>>>> theirs", "c"]


def test_empty_inputs():
    assert three_way_merge([], [], []) == ([], False)
    assert three_way_merge([], ["n"], []) == (["n"], False)
    assert three_way_merge(["a"], [], []) == ([], False)


def test_delete_on_one_side_and_edit_on_other_conflicts():
    merged, conflict = three_way_merge(["a", "b"], ["a"], ["a", "B"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "=======", "B", ">>>>>>> theirs"]


def test_merge_files_round_trip(tmp_path):
    paths = {}
    for name, lines in (("base", ["a", "b"]), ("ours", ["a", "b", "c"]), ("theirs", ["A", "b"])):
        p = tmp_path / name
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        paths[name] = str(p)
    out = str(tmp_path / "out")
    assert merge_files(paths["base"], paths["ours"], paths["theirs"], out) is False
    assert open(out, encoding="utf-8").read() == "A\nb\nc\n"


def test_disjoint_edits_far_apart():
    base = ["1", "2", "3", "4", "5", "6"]
    ours = ["one", "2", "3", "4", "5", "6"]
    theirs = ["1", "2", "3", "4", "5", "six"]
    assert three_way_merge(base, ours, theirs) == (["one", "2", "3", "4", "5", "six"], False)


def test_both_append_different_lines_conflict():
    merged, conflict = three_way_merge(["a"], ["a", "x"], ["a", "y"])
    assert conflict is True
    assert merged[0] == "a" and "<<<<<<< ours" in merged and "x" in merged and "y" in merged


def test_merge_files_reports_conflict(tmp_path):
    for name, text in (("base", "a\n"), ("ours", "b\n"), ("theirs", "c\n")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    out = str(tmp_path / "out")
    assert merge_files(str(tmp_path / "base"), str(tmp_path / "ours"), str(tmp_path / "theirs"), out) is True
    assert open(out, encoding="utf-8").read().startswith("<<<<<<< ours\nb\n=======\nc\n>>>>>>> theirs")


def test_one_side_region_spans_the_other_sides_boundary():
    # ours replaces b and c together; theirs edits c only
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "X"], ["a", "b", "C"])
    assert conflict is True
    assert merged == ["a", "X", "<<<<<<< ours", "=======", "C", ">>>>>>> theirs"]


def test_insertion_next_to_a_replacement_is_not_duplicated():
    merged, conflict = three_way_merge(["a", "b"], ["a", "B"], ["a", "x", "b"])
    assert conflict is False
    assert merged == ["a", "x", "B"]
    merged, conflict = three_way_merge(["a", "b"], ["a", "x", "b"], ["a", "x", "b"])
    assert (merged, conflict) == (["a", "x", "b"], False)


def test_replacement_spanning_segments_is_emitted_on_the_first_segment_only():
    merged, conflict = three_way_merge(["a", "b", "c", "d"], ["a", "X", "d"], ["a", "b", "C", "d"])
    assert conflict is True
    assert merged == ["a", "X", "<<<<<<< ours", "=======", "C", ">>>>>>> theirs", "d"]
    merged, conflict = three_way_merge(["a", "b", "c"], ["a", "X", "Y"], ["a", "B", "c"])
    assert conflict is True
    assert merged == ["a", "<<<<<<< ours", "X", "Y", "=======", "B", ">>>>>>> theirs"]
```

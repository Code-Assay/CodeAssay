import json
import os

import pytest

from src.solution import JsonLogWriter


def test_rule01_max_lines_below_one_raises_value_error(tmp_path):
    """Rule 1: max_lines must be an int >= 1 [...] ValueError otherwise"""
    p = str(tmp_path / "m.log")
    with pytest.raises(ValueError):
        JsonLogWriter(p, max_lines=0, backups=0)
    with pytest.raises(ValueError):
        JsonLogWriter(p, max_lines=-3, backups=2)


def test_rule02_negative_backups_raises_value_error(tmp_path):
    """Rule 2: and backups an int >= 0 [...] ValueError otherwise"""
    p = str(tmp_path / "b.log")
    with pytest.raises(ValueError):
        JsonLogWriter(p, max_lines=5, backups=-1)
    with pytest.raises(ValueError):
        JsonLogWriter(p, max_lines=1, backups=-4)


def test_rule03_parameter_that_is_not_an_int_raises_value_error(tmp_path):
    """Rule 3: must be an int [...] and backups an int [...] ValueError otherwise"""
    p = str(tmp_path / "i.log")
    for max_lines, backups in ((3.0, 1), ("3", 1), (3, 2.5), (3, "1"), (3, None)):
        with pytest.raises(ValueError):
            JsonLogWriter(p, max_lines=max_lines, backups=backups)


def test_rule04_bool_parameter_raises_value_error(tmp_path):
    """Rule 4: (bool excluded; ValueError otherwise)"""
    p = str(tmp_path / "t.log")
    for max_lines, backups in ((True, 2), (3, True), (3, False)):
        with pytest.raises(ValueError):
            JsonLogWriter(p, max_lines=max_lines, backups=backups)


def test_rule05_write_returns_none(tmp_path):
    """Rule 5: write(record: dict, now: int) -> None"""
    w = JsonLogWriter(str(tmp_path / "w.log"), max_lines=2, backups=2)
    assert w.write({"a": 1}, now=10) is None
    assert w.write({"a": 2}, now=11) is None


def test_rule07_line_holds_the_fields_of_the_record(tmp_path):
    """Rule 7: holding json.dumps of a copy of the record"""
    p = str(tmp_path / "c.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    w.write({"user": "ann", "n": 3, "tags": ["x", "y"]}, now=12)
    with open(p, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    assert rows == [{"user": "ann", "n": 3, "tags": ["x", "y"], "ts": 12}]


def test_rule09_keys_are_written_in_sorted_order(tmp_path):
    """Rule 9: using sort_keys=True"""
    p = str(tmp_path / "s.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    w.write({"zeta": 1, "alpha": {"y": 1, "x": 2}, "mid": 3}, now=5)
    with open(p, encoding="utf-8") as fh:
        pairs = json.loads(fh.readline(), object_pairs_hook=list)
    assert pairs == [("alpha", [("x", 2), ("y", 1)]), ("mid", 3), ("ts", 5), ("zeta", 1)]


def test_rule13_circular_reference_raises_type_error(tmp_path):
    """Rule 13: (including one that holds a circular reference)"""
    w = JsonLogWriter(str(tmp_path / "r.log"), max_lines=5, backups=1)
    loop = []
    loop.append(loop)
    with pytest.raises(TypeError):
        w.write({"items": loop}, now=1)
    inner = {"name": "n"}
    inner["parent"] = {"child": inner}
    with pytest.raises(TypeError):
        w.write({"node": inner}, now=2)


def test_rule16_last_backup_is_removed_at_rotation(tmp_path):
    """Rule 16: path.<backups> is removed if present"""
    p = str(tmp_path / "o.log")
    with open(p + ".2", "w", encoding="utf-8") as fh:
        fh.write('{"ts": 0}\n')
    w = JsonLogWriter(p, max_lines=1, backups=2)
    w.write({}, now=1)
    assert not os.path.exists(p + ".2")


def test_rule19_zero_backups_deletes_the_full_file(tmp_path):
    """Rule 19: With backups == 0 the full file is simply deleted at rotation"""
    p = str(tmp_path / "z.log")
    w = JsonLogWriter(p, max_lines=3, backups=0)
    for t in (4, 5, 6):
        w.write({"n": t}, now=t)
    assert not os.path.exists(p)
    assert not os.path.exists(p + ".1")


def test_rule21_read_all_returns_a_list(tmp_path):
    """Rule 21: read_all() -> list[dict] [...] so the list is oldest first"""
    w = JsonLogWriter(str(tmp_path / "l.log"), max_lines=5, backups=2)
    assert isinstance(w.read_all(), list)
    w.write({"a": 1}, now=3)
    assert isinstance(w.read_all(), list)

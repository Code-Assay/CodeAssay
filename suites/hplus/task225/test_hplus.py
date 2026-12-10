import json

import pytest

from src.solution import LogStore


def lines_of(path):
    with open(path, encoding="utf-8") as fh:
        return [line for line in fh.read().split("\n") if line]


def text_of(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def test_rule03_delete_record_holds_op_del_and_the_key(tmp_path):
    '''Rule 3: a delete record is {"op": "del", "key": <key>}'''
    p = str(tmp_path / "d.log")
    s = LogStore(p)
    s.set("north", 5)
    s.set("south", [1])
    s.delete("north")
    assert json.loads(lines_of(p)[-1]) == {"op": "del", "key": "north"}
    s.delete("south")
    assert json.loads(lines_of(p)[-1]) == {"op": "del", "key": "south"}


def test_rule09_line_that_is_not_an_object_raises_value_error(tmp_path):
    """Rule 9: whose parsed value is not an object [...] raises ValueError during construction"""
    for number, text in enumerate(("[1, 2]", "7", '"set"')):
        p = tmp_path / f"bad{number}.log"
        p.write_text(text + "\n", encoding="utf-8")
        with pytest.raises(ValueError):
            LogStore(str(p))


def test_rule11_record_without_key_field_raises_value_error(tmp_path):
    """Rule 11: or that lacks the key field [...] raises ValueError during construction"""
    p = tmp_path / "nokey_set.log"
    p.write_text(json.dumps({"op": "set", "value": 4}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        LogStore(str(p))
    q = tmp_path / "nokey_del.log"
    q.write_text(
        json.dumps({"op": "set", "key": "m", "value": 1}) + "\n" + json.dumps({"op": "del"}) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        LogStore(str(q))


def test_rule12_set_record_without_value_field_raises_value_error(tmp_path):
    """Rule 12: or (for a set record) the value field, raises ValueError during construction"""
    p = tmp_path / "novalue.log"
    p.write_text(json.dumps({"op": "set", "key": "only"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        LogStore(str(p))
    q = tmp_path / "novalue_later.log"
    q.write_text(
        json.dumps({"op": "set", "key": "m", "value": [1]}) + "\n"
        + json.dumps({"op": "del", "key": "m"}) + "\n"
        + json.dumps({"key": "m", "op": "set"}) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        LogStore(str(q))


def test_rule13_message_holds_the_number_of_a_bad_line_that_is_not_the_first(tmp_path):
    """Rule 13: the message contains the [...] line number of the bad line"""
    good = [json.dumps({"op": "set", "key": "k%d" % i, "value": i}) for i in range(6)]
    p = tmp_path / "bad_json.log"
    p.write_text("\n".join(good[:3] + ["garbage"]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "4" in str(info.value)
    q = tmp_path / "bad_op.log"
    q.write_text("\n".join(good + [json.dumps({"op": "put", "key": "a", "value": 1})]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(q))
    assert "7" in str(info.value)


def test_rule15_set_returns_none(tmp_path):
    """Rule 15: set(key: str, value) -> None"""
    s = LogStore(str(tmp_path / "r.log"))
    assert s.set("a", 1) is None
    assert s.set("a", {"x": [1]}) is None


def test_rule21_mutating_the_result_of_get_changes_nothing(tmp_path):
    """Rule 21: a fresh JSON copy [...] (mutating it changes nothing in the store)"""
    s = LogStore(str(tmp_path / "c.log"))
    s.set("rows", [[1, 2], [3]])
    got = s.get("rows")
    got[0].append(9)
    got.append("x")
    assert s.get("rows") == [[1, 2], [3]]
    s.set("cfg", {"tags": ["a"]})
    s.get("cfg")["tags"].append("b")
    assert s.get("cfg") == {"tags": ["a"]}


def test_rule26_delete_returns_false_for_a_key_that_is_not_live(tmp_path):
    """Rule 26: and returns False [...] when the key was not live"""
    s = LogStore(str(tmp_path / "f.log"))
    assert s.delete("never") is False
    s.set("k", 1)
    s.delete("k")
    assert s.delete("k") is False


def test_rule27_delete_of_a_key_that_is_not_live_writes_nothing(tmp_path):
    """Rule 27: without writing anything"""
    p = str(tmp_path / "w.log")
    s = LogStore(p)
    s.set("k", 1)
    s.set("m", 2)
    before = text_of(p)
    s.delete("zzz")
    assert text_of(p) == before
    s.delete("k")
    after_delete = text_of(p)
    s.delete("k")
    assert text_of(p) == after_delete


def test_rule30_keys_are_sorted_ascending(tmp_path):
    """Rule 30: sorted ascending"""
    s = LogStore(str(tmp_path / "k.log"))
    for key in ("pear", "apple", "fig", "banana"):
        s.set(key, 0)
    assert list(s.keys()) == ["apple", "banana", "fig", "pear"]
    s.delete("fig")
    s.set("cherry", 1)
    assert list(s.keys()) == ["apple", "banana", "cherry", "pear"]


def test_rule32_compact_writes_the_records_in_sorted_key_order(tmp_path):
    """Rule 32: in sorted key order"""
    p = str(tmp_path / "o.log")
    s = LogStore(p)
    s.set("m", 1)
    s.set("c", 2)
    s.set("x", 3)
    s.set("a", 4)
    s.compact()
    assert [json.loads(line)["key"] for line in lines_of(p)] == ["a", "c", "m", "x"]

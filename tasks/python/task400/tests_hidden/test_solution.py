import json

import pytest

from src.solution import explain, load_layered


def write(tmp_path, name, data):
    p = tmp_path / name
    p.write_text(json.dumps(data) if not isinstance(data, str) else data, encoding="utf-8")
    return str(p)


def test_worked_example(tmp_path):
    base = write(tmp_path, "base.json", {"db": {"host": "a", "port": 1}})
    override = write(tmp_path, "override.json", {"db": {"host": "b"}})
    env = {"APP_DB__PORT": "5", "APP_DEBUG": "yes"}
    assert load_layered([base, override], env) == {"db": {"host": "b", "port": 5}, "debug": "yes"}
    assert explain([base, override], env, "db.host") == "file:" + override
    assert explain([base, override], env, "db.port") == "env:APP_DB__PORT"


def test_invalid_json_and_non_object_raise_with_path(tmp_path):
    bad = write(tmp_path, "bad.json", "{not json")
    with pytest.raises(ValueError) as info:
        load_layered([bad], {})
    assert bad in str(info.value)
    arr = write(tmp_path, "arr.json", [1, 2])
    with pytest.raises(ValueError) as info:
        load_layered([arr], {})
    assert arr in str(info.value)


def test_deep_merge_replaces_non_dict_values(tmp_path):
    a = write(tmp_path, "a.json", {"x": {"y": 1, "list": [1]}, "z": {"k": 1}})
    b = write(tmp_path, "b.json", {"x": {"list": [2, 3]}, "z": 5})
    assert load_layered([a, b], {}) == {"x": {"y": 1, "list": [2, 3]}, "z": 5}
    assert explain([a, b], {}, "x.y") == "file:" + a
    assert explain([a, b], {}, "z") == "file:" + b


def test_env_values_parse_as_json_when_possible():
    env = {"APP_N": "3", "APP_F": "2.5", "APP_B": "true", "APP_L": "[1, 2]", "APP_S": "plain", "OTHER": "x"}
    assert load_layered([], env) == {"n": 3, "f": 2.5, "b": True, "l": [1, 2], "s": "plain"}


def test_env_applied_in_sorted_name_order():
    env = {"APP_K": "last", "APP_A": "first"}
    config = load_layered([], env)
    assert list(config) == ["a", "k"]


def test_file_values_are_copied_not_aliased(tmp_path):
    f = write(tmp_path, "f.json", {"nested": {"k": [1]}})
    first = load_layered([f], {})
    first["nested"]["k"].append(2)
    assert load_layered([f], {}) == {"nested": {"k": [1]}}


def test_env_object_value_sets_origin_of_nested_keys():
    env = {"APP_DB": '{"host": "x", "opts": {"ssl": true}}'}
    assert load_layered([], env) == {"db": {"host": "x", "opts": {"ssl": True}}}
    assert explain([], env, "db.host") == "env:APP_DB"
    assert explain([], env, "db.opts.ssl") == "env:APP_DB"


def test_explain_reports_the_file_that_replaced_a_whole_subtree(tmp_path):
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"x": {"y": 1}}), encoding="utf-8")
    b = tmp_path / "b.json"
    b.write_text(json.dumps({"x": 5}), encoding="utf-8")
    assert load_layered([str(a), str(b)], {}) == {"x": 5}
    assert explain([str(a), str(b)], {}, "x") == "file:" + str(b)
    assert explain([str(a), str(b)], {}, "x.y") == "unset"

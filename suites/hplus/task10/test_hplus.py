import json

import pytest
import yaml

from src.solution import yaml_to_json


def test_rule03_python_apply_tag_raises_yaml_error(tmp_path):
    """Rule 3: Load with PyYAML's safe loader (yaml.safe_load), NOT yaml.load. Unsafe [...] tags such as `!!python/object/apply:...` must raise a yaml.YAMLError rather than be constructed or executed"""
    p = tmp_path / "apply.yaml"
    p.write_text("!!python/object/apply:builtins.abs [-3]\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml_to_json(str(p))
    q = tmp_path / "nested.yaml"
    q.write_text('safe: 1\nrisky: !!python/object/apply:builtins.len ["abc"]\n', encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml_to_json(str(q))


def test_rule04_custom_tag_raises_yaml_error(tmp_path):
    """Rule 4: custom tags [...] must raise a yaml.YAMLError rather than be constructed"""
    p = tmp_path / "mapping.yaml"
    p.write_text("item: !widget {size: 3}\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml_to_json(str(p))
    q = tmp_path / "scalar.yaml"
    q.write_text("!celsius 21\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml_to_json(str(q))
    r = tmp_path / "tuple.yaml"
    r.write_text("!!python/tuple [1, 2]\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml_to_json(str(r))


def test_rule05_keys_come_out_sorted(tmp_path):
    """Rule 5: The JSON must have keys sorted (sort_keys=True)"""
    p = tmp_path / "flat.yaml"
    p.write_text("b: 1\na: 2\n", encoding="utf-8")
    assert json.loads(yaml_to_json(str(p)), object_pairs_hook=list) == [("a", 2), ("b", 1)]
    q = tmp_path / "nested.yaml"
    q.write_text("z:\n  y: 1\n  x: 2\nm: 0\n", encoding="utf-8")
    assert json.loads(yaml_to_json(str(q)), object_pairs_hook=list) == [("m", 0), ("z", [("x", 2), ("y", 1)])]


def test_rule10_datetime_becomes_a_json_string(tmp_path):
    """Rule 10: Values with no native JSON representation (e.g. YAML [...] datetimes) are serialized as their string form"""
    p = tmp_path / "when.yaml"
    p.write_text("t: 2020-01-01 12:30:45\n", encoding="utf-8")
    value = json.loads(yaml_to_json(str(p)))["t"]
    assert isinstance(value, str)
    assert value.startswith("2020-01-01")
    assert "12:30:45" in value


def test_rule11_empty_file_gives_null(tmp_path):
    '''Rule 11: An empty YAML file (parses to None) produces the JSON string "null"'''
    p = tmp_path / "nothing.yaml"
    p.write_text("", encoding="utf-8")
    assert yaml_to_json(str(p)) == "null"

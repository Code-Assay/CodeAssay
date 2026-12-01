import json

import pytest

from src.solution import explain, load_layered


def write(tmp_path, name, data):
    p = tmp_path / name
    p.write_text(json.dumps(data) if not isinstance(data, str) else data, encoding="utf-8")
    return str(p)


def test_single_file_no_env():
    assert load_layered([], {}) == {}


def test_missing_files_are_skipped(tmp_path):
    present = write(tmp_path, "p.json", {"a": 1})
    assert load_layered([str(tmp_path / "missing.json"), present], {}) == {"a": 1}
    assert explain([str(tmp_path / "missing.json"), present], {}, "a") == "file:" + present


def test_env_prefix_type_error_and_unset():
    with pytest.raises(TypeError):
        load_layered([], {}, env_prefix=None)
    assert explain([], {}, "nothing.here") == "unset"


def test_env_creates_and_replaces_intermediate_levels(tmp_path):
    f = write(tmp_path, "f.json", {"a": 1})
    env = {"APP_A__B__C": "9"}
    assert load_layered([f], env) == {"a": {"b": {"c": 9}}}
    assert explain([f], env, "a.b.c") == "env:APP_A__B__C"


def test_custom_prefix_and_lowercasing():
    env = {"SVC_Host__Name": "h", "APP_IGNORED": "1"}
    assert load_layered([], env, env_prefix="SVC_") == {"host": {"name": "h"}}


def test_explain_for_nested_file_values(tmp_path):
    f = write(tmp_path, "f.json", {"a": {"b": {"c": 1}}})
    assert explain([f], {}, "a.b.c") == "file:" + f
    assert explain([f], {}, "a.b") == "file:" + f


def test_replacing_a_subtree_forgets_descendant_origins(tmp_path):
    a = write(tmp_path, "a.json", {"x": {"y": {"z": 1}}})
    b = write(tmp_path, "b.json", {"x": 5})
    assert load_layered([a, b], {}) == {"x": 5}
    assert explain([a, b], {}, "x.y") == "unset"
    assert explain([a, b], {}, "x.y.z") == "unset"
    assert explain([a], {"APP_X": "5"}, "x.y") == "unset"

import json
import os

import pytest
from src.solution import KVStore


def test_rule02_keys_returns_a_list_of_str(tmp_path):
    """Rule 2: keys()->list[str]"""
    kv = KVStore(str(tmp_path / "kv.json"))
    assert isinstance(kv.keys(), list)
    kv.set("alpha", 1)
    kv.set("beta", 2)
    result = kv.keys()
    assert isinstance(result, list)
    assert all(isinstance(k, str) for k in result)


def test_rule04_file_holds_json(tmp_path):
    """Rule 4: to JSON file"""
    path = tmp_path / "data.json"
    kv = KVStore(str(path))
    kv.set("color", "green")
    kv.set("sizes", [3, 5])
    json.loads(path.read_bytes())


def test_rule05_key_with_slash_raises_value_error(tmp_path):
    '''Rule 5: Raises ValueError if key contains "/"'''
    kv = KVStore(str(tmp_path / "kv.json"))
    for key in ("a/b", "/", "users/42/name"):
        with pytest.raises(ValueError):
            kv.set(key, 1)


def test_rule06_worked_example(tmp_path):
    '''Rule 6: Example: kv=KVStore("store.json"); kv.set("x", 1); kv.get("x") -> 1'''
    old = os.getcwd()
    os.chdir(tmp_path)
    try:
        kv = KVStore("store.json")
        kv.set("x", 1)
        assert kv.get("x") == 1
    finally:
        os.chdir(old)

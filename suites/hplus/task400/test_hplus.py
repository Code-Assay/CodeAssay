import json

import pytest

from src.solution import explain, load_layered


def _write(tmp_path, name, data):
    path = tmp_path / name
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_rule01_load_layered_returns_a_dict(tmp_path):
    """Rule 1: load_layered(paths: list[str], env: dict[str, str], env_prefix: str = 'APP_') -> dict"""
    assert isinstance(load_layered([], {}), dict)
    settings = _write(tmp_path, "settings.json", {"mode": "fast"})
    assert isinstance(load_layered([settings], {"APP_LEVEL": "3"}), dict)


def test_rule03_missing_paths_are_skipped(tmp_path):
    """Rule 3: a path that does not exist is skipped"""
    first = _write(tmp_path, "first.json", {"name": "svc", "port": 80})
    last = _write(tmp_path, "last.json", {"port": 81})
    gone = str(tmp_path / "gone.json")
    gone_in_missing_folder = str(tmp_path / "no_folder" / "gone.json")
    paths = [gone, first, gone_in_missing_folder, last]
    assert load_layered(paths, {}) == {"name": "svc", "port": 81}
    assert load_layered([gone, gone_in_missing_folder], {"APP_X": "1"}) == {"x": 1}


def test_rule13_env_creates_missing_intermediate_levels():
    """Rule 13: intermediate levels are created as dicts"""
    assert load_layered([], {"APP_CACHE__REDIS__PORT": "6379"}) == {"cache": {"redis": {"port": 6379}}}
    env = {"APP_LOG__LEVEL": "warn", "APP_LOG__FILE__NAME": "out"}
    assert load_layered([], env) == {"log": {"level": "warn", "file": {"name": "out"}}}


def test_rule14_env_replaces_non_dict_intermediate_value(tmp_path):
    """Rule 14: (a non-dict intermediate value is replaced by a dict)"""
    conf = _write(tmp_path, "conf.json", {"server": "localhost", "keep": True})
    assert load_layered([conf], {"APP_SERVER__HOST": "h1"}) == {"server": {"host": "h1"}, "keep": True}
    assert load_layered([], {"APP_Q": "[1, 2]", "APP_Q__R": "x"}) == {"q": {"r": "x"}}


def test_rule24_non_str_env_prefix_raises_type_error():
    """Rule 24: Non-str env_prefix raises TypeError"""
    with pytest.raises(TypeError):
        load_layered([], {}, env_prefix=5)
    with pytest.raises(TypeError):
        load_layered([], {"APP_A": "1"}, env_prefix=b"APP_")
    with pytest.raises(TypeError):
        explain([], {}, "a", env_prefix=None)


def test_rule25_worked_example(tmp_path, monkeypatch):
    """Rule 25: Example: with base.json {'db': {'host': 'a', 'port': 1}}, override.json {'db': {'host': 'b'}}, and env {'APP_DB__PORT': '5', 'APP_DEBUG': 'yes'}, load_layered gives {'db': {'host': 'b', 'port': 5}, 'debug': 'yes'} and explain(..., 'db.host') == 'file:override.json' while explain(..., 'db.port') == 'env:APP_DB__PORT'"""
    monkeypatch.chdir(tmp_path)
    _write(tmp_path, "base.json", {"db": {"host": "a", "port": 1}})
    _write(tmp_path, "override.json", {"db": {"host": "b"}})
    paths = ["base.json", "override.json"]
    env = {"APP_DB__PORT": "5", "APP_DEBUG": "yes"}
    assert load_layered(paths, env) == {"db": {"host": "b", "port": 5}, "debug": "yes"}
    assert explain(paths, env, "db.host") == "file:override.json"
    assert explain(paths, env, "db.port") == "env:APP_DB__PORT"

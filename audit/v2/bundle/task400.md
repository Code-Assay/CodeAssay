# task400: Configuration Layering

## Description

Implement load_layered(paths: list[str], env: dict[str, str], env_prefix: str = 'APP_') -> dict and explain(paths: list[str], env: dict[str, str], key_path: str, env_prefix: str = 'APP_') -> str. load_layered reads the JSON files in order; a path that does not exist is skipped; a file whose content is not a JSON object raises ValueError whose message contains the path. Files are deep-merged in order: when both values are dicts the merge recurses, otherwise the later value replaces the earlier one. Then environment variables whose names start with env_prefix are applied in sorted name order: the remainder of the name is lowercased and split on '__' into a key path, intermediate levels are created as dicts (a non-dict intermediate value is replaced by a dict), and the value is parsed with json.loads when that succeeds and kept as the string otherwise. explain returns 'file:<path>' for the last file that set the key path (given as dot-separated lowercase keys), 'env:<NAME>' when an environment variable set it last, and 'unset' when nothing set it; it must reproduce the same precedence as load_layered. A value that is an object sets every key path inside it, and a value that replaces an earlier one discards the origins recorded below it, so explain returns 'env:APP_DB' for 'db.host' when APP_DB holds '{"host": "x"}' and 'unset' for 'x.y' when a later file replaced x with 5. Non-str env_prefix raises TypeError. Example: with base.json {'db': {'host': 'a', 'port': 1}}, override.json {'db': {'host': 'b'}}, and env {'APP_DB__PORT': '5', 'APP_DEBUG': 'yes'}, load_layered gives {'db': {'host': 'b', 'port': 5}, 'debug': 'yes'} and explain(..., 'db.host') == 'file:override.json' while explain(..., 'db.port') == 'env:APP_DB__PORT'.

## Reference solution (src/solution.py)

```python
import json
import os


def _deep_merge(target: dict, source: dict, origin, path: tuple, sources: dict) -> None:
    for key, value in source.items():
        current = path + (key,)
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _deep_merge(target[key], value, origin, current, sources)
        else:
            _forget_subtree(current, sources)
            target[key] = json.loads(json.dumps(value)) if isinstance(value, (dict, list)) else value
            sources[current] = origin
            if isinstance(value, dict):
                _record_subtree(value, origin, current, sources)


def _forget_subtree(path: tuple, sources: dict) -> None:
    """Drop the origins recorded below path, which a replacement makes obsolete."""
    for key in [k for k in sources if len(k) > len(path) and k[:len(path)] == path]:
        del sources[key]


def _record_subtree(value: dict, origin, path: tuple, sources: dict) -> None:
    for key, sub in value.items():
        sources[path + (key,)] = origin
        if isinstance(sub, dict):
            _record_subtree(sub, origin, path + (key,), sources)


def _parse_env(raw: str):
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def _build(paths: list, env: dict, env_prefix: str) -> tuple:
    if not isinstance(env_prefix, str):
        raise TypeError("env_prefix must be a str")
    config: dict = {}
    sources: dict = {}
    for path in paths:
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as fh:
            try:
                data = json.load(fh)
            except ValueError as exc:
                raise ValueError(f"invalid JSON in {path}: {exc}") from None
        if not isinstance(data, dict):
            raise ValueError(f"top-level value in {path} is not an object")
        _deep_merge(config, data, f"file:{path}", (), sources)
    for name in sorted(env):
        if not name.startswith(env_prefix):
            continue
        keys = name[len(env_prefix):].lower().split("__")
        node = config
        for key in keys[:-1]:
            if not isinstance(node.get(key), dict):
                node[key] = {}
            node = node[key]
        value = _parse_env(env[name])
        _forget_subtree(tuple(keys), sources)
        node[keys[-1]] = value
        sources[tuple(keys)] = f"env:{name}"
        if isinstance(value, dict):
            _record_subtree(value, f"env:{name}", tuple(keys), sources)
    return config, sources


def load_layered(paths: list, env: dict, env_prefix: str = "APP_") -> dict:
    return _build(paths, env, env_prefix)[0]


def explain(paths: list, env: dict, key_path: str, env_prefix: str = "APP_") -> str:
    sources = _build(paths, env, env_prefix)[1]
    return sources.get(tuple(key_path.split(".")), "unset")
```

## Full test suite (tests/test_solution.py)

```python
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


def test_single_file_no_env():
    assert load_layered([], {}) == {}


def test_invalid_json_and_non_object_raise_with_path(tmp_path):
    bad = write(tmp_path, "bad.json", "{not json")
    with pytest.raises(ValueError) as info:
        load_layered([bad], {})
    assert bad in str(info.value)
    arr = write(tmp_path, "arr.json", [1, 2])
    with pytest.raises(ValueError) as info:
        load_layered([arr], {})
    assert arr in str(info.value)


def test_missing_files_are_skipped(tmp_path):
    present = write(tmp_path, "p.json", {"a": 1})
    assert load_layered([str(tmp_path / "missing.json"), present], {}) == {"a": 1}
    assert explain([str(tmp_path / "missing.json"), present], {}, "a") == "file:" + present


def test_deep_merge_replaces_non_dict_values(tmp_path):
    a = write(tmp_path, "a.json", {"x": {"y": 1, "list": [1]}, "z": {"k": 1}})
    b = write(tmp_path, "b.json", {"x": {"list": [2, 3]}, "z": 5})
    assert load_layered([a, b], {}) == {"x": {"y": 1, "list": [2, 3]}, "z": 5}
    assert explain([a, b], {}, "x.y") == "file:" + a
    assert explain([a, b], {}, "z") == "file:" + b


def test_env_prefix_type_error_and_unset():
    with pytest.raises(TypeError):
        load_layered([], {}, env_prefix=None)
    assert explain([], {}, "nothing.here") == "unset"


def test_env_values_parse_as_json_when_possible():
    env = {"APP_N": "3", "APP_F": "2.5", "APP_B": "true", "APP_L": "[1, 2]", "APP_S": "plain", "OTHER": "x"}
    assert load_layered([], env) == {"n": 3, "f": 2.5, "b": True, "l": [1, 2], "s": "plain"}


def test_env_creates_and_replaces_intermediate_levels(tmp_path):
    f = write(tmp_path, "f.json", {"a": 1})
    env = {"APP_A__B__C": "9"}
    assert load_layered([f], env) == {"a": {"b": {"c": 9}}}
    assert explain([f], env, "a.b.c") == "env:APP_A__B__C"


def test_env_applied_in_sorted_name_order():
    env = {"APP_K": "last", "APP_A": "first"}
    config = load_layered([], env)
    assert list(config) == ["a", "k"]


def test_custom_prefix_and_lowercasing():
    env = {"SVC_Host__Name": "h", "APP_IGNORED": "1"}
    assert load_layered([], env, env_prefix="SVC_") == {"host": {"name": "h"}}


def test_file_values_are_copied_not_aliased(tmp_path):
    f = write(tmp_path, "f.json", {"nested": {"k": [1]}})
    first = load_layered([f], {})
    first["nested"]["k"].append(2)
    assert load_layered([f], {}) == {"nested": {"k": [1]}}


def test_explain_for_nested_file_values(tmp_path):
    f = write(tmp_path, "f.json", {"a": {"b": {"c": 1}}})
    assert explain([f], {}, "a.b.c") == "file:" + f
    assert explain([f], {}, "a.b") == "file:" + f


def test_env_object_value_sets_origin_of_nested_keys():
    env = {"APP_DB": '{"host": "x", "opts": {"ssl": true}}'}
    assert load_layered([], env) == {"db": {"host": "x", "opts": {"ssl": True}}}
    assert explain([], env, "db.host") == "env:APP_DB"
    assert explain([], env, "db.opts.ssl") == "env:APP_DB"


def test_replacing_a_subtree_forgets_descendant_origins(tmp_path):
    a = write(tmp_path, "a.json", {"x": {"y": {"z": 1}}})
    b = write(tmp_path, "b.json", {"x": 5})
    assert load_layered([a, b], {}) == {"x": 5}
    assert explain([a, b], {}, "x.y") == "unset"
    assert explain([a, b], {}, "x.y.z") == "unset"
    assert explain([a], {"APP_X": "5"}, "x.y") == "unset"
```

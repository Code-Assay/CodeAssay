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

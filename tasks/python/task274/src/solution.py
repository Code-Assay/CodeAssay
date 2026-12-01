import json
import os

SKIP_DIRS = {".git", "__pycache__"}


def snapshot(root: str) -> dict:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    result = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            st = os.stat(full)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            result[rel] = (st.st_size, st.st_mtime_ns)
    return result


def diff_snapshots(old: dict, new: dict) -> dict:
    added = sorted(p for p in new if p not in old)
    removed = sorted(p for p in old if p not in new)
    modified = sorted(p for p in new if p in old and tuple(new[p]) != tuple(old[p]))
    return {"added": added, "removed": removed, "modified": modified}


def save_snapshot(snap: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({k: list(v) for k, v in snap.items()}, fh, sort_keys=True)


def load_snapshot(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except ValueError:
            raise ValueError("snapshot file is not valid JSON") from None
    if not isinstance(data, dict):
        raise ValueError("snapshot must be a JSON object")
    result = {}
    for key, value in data.items():
        if (not isinstance(value, list) or len(value) != 2
                or any(isinstance(v, bool) or not isinstance(v, int) for v in value)):
            raise ValueError(f"bad entry for {key!r}")
        result[key] = (value[0], value[1])
    return result

import hashlib
import os
from collections import defaultdict


def _digest(path: str, limit=None) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        if limit is None:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        else:
            h.update(fh.read(limit))
    return h.hexdigest()


def _files(root: str, min_size: int) -> list:
    found = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            size = os.path.getsize(full)
            if size >= min_size:
                found.append((os.path.relpath(full, root).replace(os.sep, "/"), full, size))
    return found


def _group(items: list, key) -> list:
    buckets = defaultdict(list)
    for item in items:
        buckets[key(item)].append(item)
    return [group for group in buckets.values() if len(group) > 1]


def find_duplicates(root: str, min_size: int = 1) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
        raise ValueError("min_size must be a non-negative int")
    groups = []
    for by_size in _group(_files(root, min_size), lambda item: item[2]):
        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
            for by_full in _group(by_head, lambda item: _digest(item[1])):
                groups.append(sorted(item[0] for item in by_full))
    return sorted(groups, key=lambda g: g[0])


def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
    if action not in ("report", "hardlink"):
        raise ValueError(f"unknown action {action!r}")
    reclaimed = 0
    for group in find_duplicates(root, min_size):
        keep = os.path.join(root, *group[0].split("/"))
        for rel in group[1:]:
            path = os.path.join(root, *rel.split("/"))
            reclaimed += os.path.getsize(path)
            if action == "hardlink":
                os.remove(path)
                os.link(keep, path)
    return reclaimed

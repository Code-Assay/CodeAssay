import os
import re
import shutil

_RETIRED = re.compile(r"\.old\.(\d+)$")


def _retired_versions(target: str) -> list:
    parent, base = os.path.split(os.path.abspath(target))
    prefix = base + ".old."
    found = []
    for name in os.listdir(parent) if os.path.isdir(parent) else []:
        if name.startswith(prefix) and name[len(prefix):].isdigit():
            found.append((int(name[len(prefix):]), os.path.join(parent, name)))
    return sorted(found)


def publish_directory(staging: str, target: str, keep: int = 2):
    if not os.path.isdir(staging):
        raise FileNotFoundError(staging)
    if isinstance(keep, bool) or not isinstance(keep, int) or keep < 0:
        raise ValueError("keep must be a non-negative int")
    retired = None
    versions = _retired_versions(target)
    if os.path.isdir(target):
        next_n = versions[-1][0] + 1 if versions else 1
        retired = f"{os.path.abspath(target)}.old.{next_n}"
        os.rename(target, retired)
        versions.append((next_n, retired))
    os.rename(staging, target)
    for _, path in versions[:max(0, len(versions) - keep)]:
        shutil.rmtree(path)
    return retired


def rollback(target: str):
    versions = _retired_versions(target)
    if not versions:
        return None
    _, newest = versions[-1]
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.rename(newest, target)
    return newest

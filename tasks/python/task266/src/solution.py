import fnmatch
import os


def _match(pattern: str, rel: str) -> bool:
    if pattern.startswith("**/"):
        rest = pattern[3:]
        parts = rel.split("/")
        return any(fnmatch.fnmatchcase("/".join(parts[i:]), rest) for i in range(len(parts)))
    return fnmatch.fnmatchcase(rel, pattern)


def _ignored(rules: list[str], rel: str, name: str, is_dir: bool) -> bool:
    for rule in rules:
        if rule.endswith("/"):
            if not is_dir:
                continue
            rule = rule[:-1]
        if rule.startswith("/"):
            if fnmatch.fnmatchcase(rel, rule[1:]):
                return True
        elif "/" in rule:
            if fnmatch.fnmatchcase(rel, rule):
                return True
        elif fnmatch.fnmatchcase(name, rule):
            return True
    return False


def find_files(root: str, patterns: list[str], ignore: list[str]) -> list[str]:
    if not os.path.exists(root):
        raise FileNotFoundError(root)
    if not patterns:
        raise ValueError("patterns must not be empty")
    found = []
    stack = [""]
    while stack:
        rel_dir = stack.pop()
        with os.scandir(os.path.join(root, rel_dir) if rel_dir else root) as entries:
            for entry in entries:
                if entry.is_symlink():
                    continue
                rel = f"{rel_dir}/{entry.name}" if rel_dir else entry.name
                if entry.is_dir(follow_symlinks=False):
                    if not _ignored(ignore, rel, entry.name, True):
                        stack.append(rel)
                elif entry.is_file(follow_symlinks=False):
                    if _ignored(ignore, rel, entry.name, False):
                        continue
                    if any(_match(p, rel) for p in patterns):
                        found.append(rel)
    return sorted(found)

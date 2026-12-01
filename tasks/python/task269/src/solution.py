import os

_TEE = "├── "
_END = "└── "
_BAR = "│   "
_GAP = "    "


def _children(path: str, show_hidden: bool) -> list:
    dirs, files = [], []
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.name.startswith(".") and not show_hidden:
                continue
            (dirs if entry.is_dir(follow_symlinks=False) else files).append(entry)
    key = lambda e: (e.name.lower(), e.name)
    return sorted(dirs, key=key) + sorted(files, key=key)


def _label(entry) -> str:
    if entry.is_symlink():
        return f"{entry.name} -> {os.readlink(entry.path)}"
    if entry.is_dir(follow_symlinks=False):
        return entry.name + "/"
    return entry.name


def _walk(path, depth, max_depth, show_hidden, prefix, lines, counts):
    if max_depth is not None and depth >= max_depth:
        return
    entries = _children(path, show_hidden)
    for index, entry in enumerate(entries):
        last = index == len(entries) - 1
        is_dir = entry.is_dir(follow_symlinks=False)
        counts[0 if is_dir else 1] += 1
        lines.append(prefix + (_END if last else _TEE) + _label(entry))
        if is_dir:
            _walk(entry.path, depth + 1, max_depth, show_hidden,
                  prefix + (_GAP if last else _BAR), lines, counts)


def _check(root, max_depth):
    if max_depth is not None and max_depth < 0:
        raise ValueError("max_depth must not be negative")
    if not os.path.exists(root):
        raise FileNotFoundError(root)


def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
    _check(root, max_depth)
    lines = [os.path.basename(os.path.normpath(root))]
    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
    return "\n".join(lines)


def count_entries(root: str, max_depth: int | None = None, show_hidden: bool = False) -> tuple[int, int]:
    _check(root, max_depth)
    counts = [0, 0]
    _walk(root, 0, max_depth, show_hidden, "", [], counts)
    return counts[0], counts[1]

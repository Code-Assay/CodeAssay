import difflib


def _check(lines) -> None:
    if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
        raise TypeError("inputs must be lists of str")


def _changes(base: list, side: list) -> dict:
    """Map (base_start, base_end) of each changed region to the side's replacement lines."""
    matcher = difflib.SequenceMatcher(None, base, side, autojunk=False)
    return {(i1, i2): side[j1:j2] for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"}


def _segments(n: int, *change_maps) -> list:
    cuts = {0, n}
    for changes in change_maps:
        for i1, i2 in changes:
            cuts.update((i1, i2))
    points = sorted(cuts)
    return list(zip(points, points[1:]))


def _lookup(changes: dict, seg: tuple, base: list):
    """Return (changed, replacement) for a segment under one side's opcodes."""
    if seg[0] == seg[1]:
        # a zero-width segment stands for a pure insertion at that point
        return (True, changes[seg]) if seg in changes else (False, [])
    for (i1, i2), replacement in changes.items():
        if i1 < i2 and i1 <= seg[0] and seg[1] <= i2:
            # a changed region covering this segment: emit its replacement once,
            # on the first sub-segment, and nothing on the later ones
            return True, replacement if seg[0] == i1 else []
    return False, base[seg[0]:seg[1]]


def three_way_merge(base: list, ours: list, theirs: list) -> tuple:
    _check(base)
    _check(ours)
    _check(theirs)
    ours_changes = _changes(base, ours)
    theirs_changes = _changes(base, theirs)
    inserts = [key for key in list(ours_changes) + list(theirs_changes) if key[0] == key[1]]
    segments = _segments(len(base), ours_changes, theirs_changes)
    # pure insertions have zero width; represent them as zero-width segments
    for point in sorted({key[0] for key in inserts}):
        segments.append((point, point))
    segments.sort(key=lambda s: (s[0], s[1]))
    merged = []
    conflict = False
    for seg in segments:
        o_changed, o_lines = _lookup(ours_changes, seg, base)
        t_changed, t_lines = _lookup(theirs_changes, seg, base)
        if not o_changed and not t_changed:
            merged.extend(base[seg[0]:seg[1]])
        elif o_changed and not t_changed:
            merged.extend(o_lines)
        elif t_changed and not o_changed:
            merged.extend(t_lines)
        elif o_lines == t_lines:
            merged.extend(o_lines)
        else:
            conflict = True
            merged.extend(["<<<<<<< ours", *o_lines, "=======", *t_lines, ">>>>>>> theirs"])
    return merged, conflict


def merge_files(base_path: str, ours_path: str, theirs_path: str, out_path: str) -> bool:
    def read(path):
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read().splitlines()

    merged, conflict = three_way_merge(read(base_path), read(ours_path), read(theirs_path))
    with open(out_path, "w", encoding="utf-8") as fh:
        for line in merged:
            fh.write(line + "\n")
    return conflict

import fnmatch
import os
import re

_RANGE = re.compile(r"(-?[0-9]+)\.\.(-?[0-9]+)")


def _find_group(pattern: str):
    """Return (start, end) of the first top-level brace group, or None."""
    depth = 0
    start = None
    for i, ch in enumerate(pattern):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth == 0:
                raise ValueError("unbalanced braces")
            depth -= 1
            if depth == 0:
                return start, i
    if depth != 0:
        raise ValueError("unbalanced braces")
    return None


def _split_alternatives(body: str) -> list:
    parts = []
    depth = 0
    current = []
    for ch in body:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return parts


def expand_braces(pattern: str) -> list:
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a str")
    group = _find_group(pattern)
    if group is None:
        return [pattern]
    start, end = group
    prefix, body, suffix = pattern[:start], pattern[start + 1:end], pattern[end + 1:]
    match = _RANGE.fullmatch(body)
    if match:
        lo, hi = int(match.group(1)), int(match.group(2))
        step = 1 if lo <= hi else -1
        alternatives = [str(n) for n in range(lo, hi + step, step)]
    else:
        alternatives = _split_alternatives(body)
        if len(alternatives) == 1:
            # no comma and no range: the braces are literal text, but groups
            # nested inside the body and groups in the suffix still expand
            tails = expand_braces(suffix)
            return [prefix + "{" + inner + "}" + tail for inner in expand_braces(body) for tail in tails]
    results = []
    tails = expand_braces(suffix)
    for alt in alternatives:
        for expanded in expand_braces(alt):
            results.extend(prefix + expanded + tail for tail in tails)
    return results


def glob_expand(root: str, pattern: str) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    patterns = expand_braces(pattern)
    found = set()
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            if any(fnmatch.fnmatchcase(rel, p) for p in patterns):
                found.add(rel)
    return sorted(found)

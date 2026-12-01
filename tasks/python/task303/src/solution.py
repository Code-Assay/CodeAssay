def _check(lines) -> None:
    if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
        raise TypeError("inputs must be lists of str")


def line_diff(old: list, new: list) -> list:
    _check(old)
    _check(new)
    n, m = len(old), len(new)
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if old[i] == new[j]:
                table[i][j] = table[i + 1][j + 1] + 1
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    out = []
    i = j = 0
    while i < n and j < m:
        if old[i] == new[j]:
            out.append("  " + old[i])
            i += 1
            j += 1
        elif table[i + 1][j] >= table[i][j + 1]:
            out.append("- " + old[i])
            i += 1
        else:
            out.append("+ " + new[j])
            j += 1
    out.extend("- " + line for line in old[i:])
    out.extend("+ " + line for line in new[j:])
    return out


def diff_stats(old: list, new: list) -> tuple:
    diff = line_diff(old, new)
    return (sum(1 for d in diff if d.startswith("  ")),
            sum(1 for d in diff if d.startswith("- ")),
            sum(1 for d in diff if d.startswith("+ ")))


def apply_diff(old: list, diff: list) -> list:
    _check(old)
    _check(diff)
    result = []
    i = 0
    for entry in diff:
        if not isinstance(entry, str) or len(entry) < 2:
            raise ValueError("malformed diff entry")
        prefix, line = entry[:2], entry[2:]
        if prefix in ("  ", "- "):
            if i >= len(old) or old[i] != line:
                raise ValueError(f"diff does not match old at line {i}")
            i += 1
            if prefix == "  ":
                result.append(line)
        elif prefix == "+ ":
            result.append(line)
        else:
            raise ValueError(f"unknown prefix {prefix!r}")
    if i != len(old):
        raise ValueError("old lines remain unconsumed")
    return result

def _strip(line: str) -> str:
    if line.endswith("\r\n"):
        return line[:-2]
    if line.endswith("\n"):
        return line[:-1]
    return line


def collapse_repeats(lines, threshold: int = 2, key=None) -> list:
    if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 2:
        raise ValueError("threshold must be an int >= 2")
    stripped = []
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines must be str")
        stripped.append(_strip(line))
    out: list = []
    i = 0
    n = len(stripped)
    while i < n:
        j = i + 1
        current = key(stripped[i]) if key else stripped[i]
        while j < n and (key(stripped[j]) if key else stripped[j]) == current:
            j += 1
        run = j - i
        if run >= threshold:
            out.append(stripped[i])
            out.append(f"last message repeated {run - 1} times")
        else:
            out.extend(stripped[i:j])
        i = j
    return out


def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
    with open(src, "r", encoding="utf-8") as fh:
        lines = fh.readlines()
    out = collapse_repeats(lines, threshold, key)
    with open(dst, "w", encoding="utf-8") as fh:
        for line in out:
            fh.write(line + "\n")
    return len(lines) - len(out)

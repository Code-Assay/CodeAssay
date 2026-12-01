def _check(words, width) -> None:
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width must be an int >= 1")
    for word in words:
        if not isinstance(word, str):
            raise TypeError("words must be str")
        if not word or any(ch.isspace() for ch in word):
            raise ValueError(f"invalid word: {word!r}")
        if len(word) > width:
            raise ValueError(f"word longer than width: {word!r}")


def _pad_line(line_words: list, width: int) -> str:
    if len(line_words) == 1:
        return line_words[0].ljust(width)
    gaps = len(line_words) - 1
    spaces = width - sum(len(w) for w in line_words)
    base, extra = divmod(spaces, gaps)
    parts = []
    for i, word in enumerate(line_words[:-1]):
        parts.append(word + " " * (base + (1 if i < extra else 0)))
    parts.append(line_words[-1])
    return "".join(parts)


def justify(words: list, width: int) -> list:
    _check(words, width)
    lines = []
    current: list = []
    current_len = 0
    for word in words:
        needed = current_len + len(word) + (len(current) if current else 0)
        if current and needed > width:
            lines.append(_pad_line(current, width))
            current, current_len = [], 0
        current.append(word)
        current_len += len(word)
    if current:
        lines.append(" ".join(current).ljust(width))
    return lines


def unjustify(lines: list) -> list:
    words = []
    for line in lines:
        words.extend(line.split())
    return words

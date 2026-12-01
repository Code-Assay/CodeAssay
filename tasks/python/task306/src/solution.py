DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})


def _is_acronym(word: str) -> bool:
    letters = [ch for ch in word if ch.isalpha()]
    return len(letters) >= 2 and all(ch.isupper() for ch in letters)


def _capitalize(word: str) -> str:
    chars = list(word.lower())
    for i, ch in enumerate(chars):
        if ch.isalpha():
            chars[i] = ch.upper()
            break
    return "".join(chars)


def _transform(part: str, small_words, force_cap: bool) -> str:
    if _is_acronym(part):
        return part
    if not force_cap and part.lower() in small_words:
        return part.lower()
    return _capitalize(part)


def title_case(text: str, small_words=DEFAULT_SMALL) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words = text.split()
    if not words:
        return ""
    out = []
    for index, word in enumerate(words):
        first = index == 0
        last = index == len(words) - 1
        after_colon = index > 0 and words[index - 1].endswith(":")
        parts = word.split("-")
        rendered = []
        for p_index, part in enumerate(parts):
            force = (first and p_index == 0) or (last and p_index == len(parts) - 1) or (after_colon and p_index == 0)
            rendered.append(_transform(part, small_words, force) if part else part)
        out.append("-".join(rendered))
    return " ".join(out)

DEFAULT_ABBREVIATIONS = frozenset({"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e"})
_TERMINALS = ".!?"
_CLOSERS = "\"')]"
_OPENERS = "\"'(["


def _token_before(text: str, index: int) -> str:
    start = index
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    return text[start:index].lstrip(_OPENERS)


def _is_boundary(text: str, index: int, abbreviations) -> int | None:
    """Return the index just past the sentence end starting at a terminal, or None."""
    end = index
    while end < len(text) and text[end] in _TERMINALS:
        end += 1
    if text[index] == "." and end - index == 1:
        token = _token_before(text, index).lower()
        if token in abbreviations:
            return None
        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
            return None
        raw = _token_before(text, index)
        if len(raw) == 1 and raw.isupper():
            return None
    while end < len(text) and text[end] in _CLOSERS:
        end += 1
    if end >= len(text):
        return end
    if not text[end].isspace():
        return None
    after = end
    while after < len(text) and text[after].isspace():
        after += 1
    if after >= len(text) or text[after].isupper() or text[after].isdigit() or text[after] in _OPENERS:
        return end
    return None


def split_sentences(text: str, abbreviations=DEFAULT_ABBREVIATIONS) -> list:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    sentences = []
    start = 0
    i = 0
    while i < len(text):
        if text[i] in _TERMINALS:
            end = _is_boundary(text, i, abbreviations)
            if end is not None:
                sentences.append(text[start:end])
                start = end
                i = end
                continue
        i += 1
    sentences.append(text[start:])
    cleaned = [" ".join(s.split()) for s in sentences]
    return [s for s in cleaned if s]

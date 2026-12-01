def _parse_tag(text: str) -> tuple[bool, str]:
    text = text.strip()
    weak = False
    if text.startswith("W/"):
        weak = True
        text = text[2:]
    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
        raise ValueError(f"malformed entity tag: {text!r}")
    return weak, text[1:-1]


def _split_tags(header: str) -> list[str]:
    parts, buf, quoted = [], [], False
    for ch in header:
        if ch == '"':
            quoted = not quoted
        if ch == "," and not quoted:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def parse_etags(header: str) -> list[tuple[bool, str]]:
    if not isinstance(header, str) or not header.strip():
        raise ValueError("empty header")
    if header.strip() == "*":
        return [(False, "*")]
    tags = []
    for part in _split_tags(header):
        if part.strip() == "*":
            raise ValueError("'*' cannot be mixed with entity tags")
        tags.append(_parse_tag(part))
    return tags


def matches(header: str, current_etag: str | None, strong: bool) -> bool:
    tags = parse_etags(header)
    if current_etag is None:
        return False
    if header.strip() == "*":
        return True
    cur_weak, cur_opaque = _parse_tag(current_etag)
    for weak, opaque in tags:
        if opaque != cur_opaque:
            continue
        if strong and (weak or cur_weak):
            continue
        return True
    return False


def should_send_304(if_none_match: str | None, current_etag: str) -> bool:
    if if_none_match is None:
        return False
    return matches(if_none_match, current_etag, strong=False)

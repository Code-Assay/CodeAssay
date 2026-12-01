def _split(text: str, sep: str) -> list[str]:
    """Split on sep outside double quotes and outside angle brackets."""
    parts, buf, quoted, angle = [], [], False, False
    for ch in text:
        if ch == '"' and not angle:
            quoted = not quoted
        elif ch == "<" and not quoted:
            angle = True
        elif ch == ">" and not quoted:
            angle = False
        if ch == sep and not quoted and not angle:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if quoted:
        raise ValueError("unbalanced double quote")
    parts.append("".join(buf))
    return parts


def _parse_one(link: str) -> dict:
    link = link.strip()
    if not link.startswith("<") or ">" not in link:
        raise ValueError(f"link must be in angle brackets: {link!r}")
    close = link.index(">")
    result: dict = {"url": link[1:close]}
    rest = link[close + 1:].strip()
    if rest and not rest.startswith(";"):
        raise ValueError("text after the closing bracket must start with a semicolon")
    for param in _split(rest, ";")[1:]:
        param = param.strip()
        if not param:
            continue
        name, sep, value = param.partition("=")
        name = name.strip().lower()
        if not name:
            raise ValueError("parameter with empty name")
        if name in result:
            continue
        if not sep:
            result[name] = True
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        result[name] = value.split() if name == "rel" else value
    return result


def parse_link(header: str) -> list[dict]:
    if not isinstance(header, str):
        raise TypeError("header must be a str")
    if not header.strip():
        return []
    return [_parse_one(part) for part in _split(header, ",")]


def find_rel(header: str, rel: str) -> str | None:
    wanted = rel.lower()
    for link in parse_link(header):
        rels = link.get("rel")
        if isinstance(rels, list) and any(r.lower() == wanted for r in rels):
            return link["url"]
    return None

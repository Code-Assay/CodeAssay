import re

_INT = re.compile(r"^[+-]?\d+(?:_\d+)*$")
_FLOAT = re.compile(r"^[+-]?(?:\d+(?:_\d+)*)(?:\.\d+(?:_\d+)*)?(?:[eE][+-]?\d+)?$")
_KEY = re.compile(r"^[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$")


class TomlError(ValueError):
    """A parse error with the line number in the message."""


def _strip_comment(line: str) -> str:
    quote = None
    escaped = False
    for i, ch in enumerate(line):
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            return line[:i]
    return line


def _scalar(raw: str, n: int):
    raw = raw.strip()
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
            raise TomlError(f"line {n}: unterminated string")
        body = raw[1:-1]
        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
    if raw.startswith("'"):
        if len(raw) < 2 or not raw.endswith("'"):
            raise TomlError(f"line {n}: unterminated string")
        return raw[1:-1]
    if raw in ("true", "false"):
        return raw == "true"
    if _INT.match(raw):
        return int(raw.replace("_", ""))
    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
        return float(raw.replace("_", ""))
    raise TomlError(f"line {n}: unrecognized value {raw!r}")


def _split_items(body: str, n: int) -> list:
    """Split an array body on commas that are outside strings."""
    items, current, quote, escaped = [], [], None, False
    for ch in body:
        if quote:
            current.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            current.append(ch)
        elif ch == ",":
            items.append("".join(current))
            current = []
        else:
            current.append(ch)
    if quote:
        raise TomlError(f"line {n}: unterminated string")
    items.append("".join(current))
    return [s.strip() for s in items]


def _closes_array(raw: str) -> bool:
    """True when a ']' appears outside every string in raw."""
    quote, escaped = None, False
    for ch in raw:
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "]":
            return True
    return False


def _array(raw: str, n: int) -> list:
    items = _split_items(raw.strip()[1:-1], n)
    if items and items[-1] == "":
        items.pop()
    values = [_scalar(item, n) for item in items if item != ""]
    kinds = {type(v) for v in values}
    if len(kinds) > 1:
        raise TomlError(f"line {n}: mixed types in array")
    return values


def _assign(table: dict, dotted: str, value, n: int) -> None:
    parts = dotted.split(".")
    for part in parts[:-1]:
        table = table.setdefault(part, {})
        if not isinstance(table, dict):
            raise TomlError(f"line {n}: key {part!r} is not a table")
    if parts[-1] in table:
        raise TomlError(f"line {n}: duplicate key {parts[-1]!r}")
    table[parts[-1]] = value


def parse_toml(text: str) -> dict:
    root: dict = {}
    current = root
    seen_tables: set = set()
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        n = i + 1
        line = _strip_comment(lines[i]).strip()
        if not line:
            i += 1
            continue
        if line.startswith("["):
            name = line[1:-1].strip() if line.endswith("]") else None
            if not name or not _KEY.match(name):
                raise TomlError(f"line {n}: bad table header")
            if name in seen_tables:
                raise TomlError(f"line {n}: table {name!r} defined twice")
            seen_tables.add(name)
            current = root
            for part in name.split("."):
                current = current.setdefault(part, {})
            i += 1
            continue
        key, sep, raw = line.partition("=")
        key = key.strip()
        if not sep or not _KEY.match(key):
            raise TomlError(f"line {n}: expected 'key = value'")
        raw = raw.strip()
        if raw.startswith("["):
            start = n
            while not _closes_array(raw):
                i += 1
                if i >= len(lines):
                    raise TomlError(f"line {start}: unterminated array")
                raw += " " + _strip_comment(lines[i]).strip()
            value = _array(raw, start)
        else:
            value = _scalar(raw, n)
        _assign(current, key, value, n)
        i += 1
    return root

import re

_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_RESERVED = set(":/?#[]@!$&'()*+,;=")
_NAME = re.compile(r"^[A-Za-z0-9_]+$")
_TRIPLET = re.compile(r"%[0-9A-Fa-f]{2}")


def _encode(value, keep_reserved: bool) -> str:
    text = str(value)
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if keep_reserved and ch == "%" and _TRIPLET.match(text, i):
            out.append(text[i:i + 3].upper())
            i += 3
            continue
        if ch in _UNRESERVED or (keep_reserved and ch in _RESERVED):
            out.append(ch)
        else:
            out.append("".join(f"%{b:02X}" for b in ch.encode("utf-8")))
        i += 1
    return "".join(out)


def _value(value, keep_reserved: bool) -> str:
    if isinstance(value, (list, tuple)):
        return ",".join(_encode(v, keep_reserved) for v in value)
    return _encode(value, keep_reserved)


def _expression(body: str, variables: dict) -> str:
    if body == "":
        raise ValueError("empty expression")
    op = ""
    if body[0] in "+?":
        op, body = body[0], body[1:]
    elif not body[0].isalnum() and body[0] != "_":
        raise ValueError(f"unsupported operator: {body[0]!r}")
    names = body.split(",")
    for name in names:
        if not _NAME.fullmatch(name):
            raise ValueError(f"invalid variable name: {name!r}")
    present = [(n, variables[n]) for n in names if variables.get(n) is not None]
    if op == "?":
        if not present:
            return ""
        return "?" + "&".join(f"{n}={_value(v, False)}" for n, v in present)
    return ",".join(_value(v, op == "+") for _, v in present)


def expand(template: str, variables: dict) -> str:
    if not isinstance(template, str):
        raise TypeError("template must be a str")
    out = []
    i = 0
    while i < len(template):
        ch = template[i]
        if ch == "{":
            close = template.find("}", i)
            if close < 0:
                raise ValueError("unbalanced '{'")
            out.append(_expression(template[i + 1:close], variables))
            i = close + 1
        elif ch == "}":
            raise ValueError("unbalanced '}'")
        else:
            out.append(ch)
            i += 1
    return "".join(out)

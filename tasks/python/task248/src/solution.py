_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_SUB_DELIMS = set("!$&'()*+,;=")
_KEEP = {
    "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
    "form": _UNRESERVED - {"~"},
}
_HEX = "0123456789abcdefABCDEF"


def encode_component(text: str, kind: str) -> str:
    if kind not in _KEEP:
        raise ValueError(f"unknown kind: {kind!r}")
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    keep = _KEEP[kind]
    out = []
    for ch in text:
        if ch in keep:
            out.append(ch)
        elif kind == "form" and ch == " ":
            out.append("+")
        else:
            out.extend(f"%{b:02X}" for b in ch.encode("utf-8"))
    return "".join(out)


def decode_component(text: str, kind: str) -> str:
    if kind not in _KEEP:
        raise ValueError(f"unknown kind: {kind!r}")
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    raw = bytearray()
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "%":
            pair = text[i + 1:i + 3]
            if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
                raise ValueError(f"bad percent escape at {i}")
            raw.append(int(pair, 16))
            i += 3
        elif ch == "+" and kind == "form":
            raw.append(0x20)
            i += 1
        else:
            raw.extend(ch.encode("utf-8"))
            i += 1
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("decoded bytes are not valid UTF-8") from None

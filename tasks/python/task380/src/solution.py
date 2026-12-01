import re

_METHOD = re.compile(r"[A-Z]+")
_VERSIONS = ("HTTP/1.0", "HTTP/1.1")


def parse_request_line(line: bytes) -> dict:
    if not isinstance(line, bytes):
        raise TypeError("request line must be bytes")
    if not line.endswith(b"\r\n"):
        raise ValueError("request line must end with CRLF")
    try:
        text = bytes(line[:-2]).decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError("request line must be ASCII") from exc
    parts = text.split(" ")
    if len(parts) != 3:
        raise ValueError("request line must have exactly three parts")
    method, target, version = parts
    if not _METHOD.fullmatch(method):
        raise ValueError(f"invalid method: {method!r}")
    if target == "" or any(ch.isspace() for ch in target):
        raise ValueError(f"invalid request target: {target!r}")
    if version not in _VERSIONS:
        raise ValueError(f"unsupported version: {version!r}")
    return {"method": method, "target": target, "version": version}


def split_target(target: str) -> dict:
    if target == "*":
        return {"asterisk": True}
    if target.startswith("/"):
        rest, _, fragment = target.partition("#")
        path, _, query = rest.partition("?")
        return {"path": path, "query": query, "fragment": fragment}
    if target.startswith("http://") or target.startswith("https://"):
        return {"absolute": target}
    host, sep, port = target.partition(":")
    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
        raise ValueError(f"invalid request target: {target!r}")
    number = int(port)
    if number > 65535:
        raise ValueError(f"port out of range: {port!r}")
    return {"host": host, "port": number}
